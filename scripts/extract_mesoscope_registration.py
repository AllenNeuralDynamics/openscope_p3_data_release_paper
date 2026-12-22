"""Extract the mesoscope cross-session registration intermediate.

Reduces the OpenScope mesoscope registration pipeline outputs (Rodriguez lab,
``openscope-ophys-qc`` + ``calcium_imaging_toolbox``) into one compact HDF5
file that ``openscope_p3_publication.mesoscope_registration_figure`` renders
offline:

* ``footprints/<plane>``: the reference-day average projection of mouse 846289
  for each imaging plane (uint8, display-scaled) and the outline polygons of
  the manually reviewed, accepted ROI footprints.
* ``tracked_cells/<area>/<roi>``: 40 x 40 px crops of two accepted cells per
  plane, followed across every shared retained session, with the matched
  footprint mask and the calibrated match probability per session.
* ``alignment/animal_plane``: masked normalized cross-correlation (NCC) of each
  rigidly aligned retained session against its plane reference, averaged per
  animal and plane, with the no-alignment and mismatched-plane references, for
  all 10 mice.

This is the expensive stage: it reads structural projections and footprints
from the public OpenScope S3 zarr stores and the pipeline's registration
manifests. Run it on the analysis cluster; the figure build never needs it.

Example::

    python scripts/extract_mesoscope_registration.py \
        --lab-repo /blue/yuqingli/nicholas.rodriguez/openscope-ophys-qc \
        --central-src /blue/yuqingli/nicholas.rodriguez/ground_truth_for_agents/src
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "figure_sources" / "data" / "mesoscope-registration"
OUTPUT_PATH = DATA_DIR / "mesoscope-registration.h5"
PROVENANCE_PATH = DATA_DIR / "mesoscope-registration.provenance.json"

FOOTPRINT_SUBJECT = "846289"
CELLS_PER_PLANE = 2
CROP_HALF_PX = 20


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--lab-repo",
        type=Path,
        required=True,
        help="checkout of Dedalus9/openscope-ophys-qc with the registration runs",
    )
    parser.add_argument(
        "--central-src",
        type=Path,
        required=True,
        help="directory containing the toolboxes/ package",
    )
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    parser.add_argument("--n-io-workers", type=int, default=6)
    return parser.parse_args(argv)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_commit(path: Path) -> str:
    try:
        return subprocess.check_output(
            ["git", "-C", str(path), "rev-parse", "HEAD"], text=True
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def mask_outlines(mask: np.ndarray) -> list[np.ndarray]:
    """Closed outline polygons (x, y) of a boolean mask at the 0.5 iso-level."""
    import contourpy

    generator = contourpy.contour_generator(z=mask.astype(float), line_type="Separate")
    return [np.asarray(line, dtype=np.float32) for line in generator.lines(0.5)]


def write_ragged(group: h5py.Group, name: str, polygons: list[np.ndarray]) -> None:
    """Store a list of (n_i, 2) arrays as one vertex array plus offsets."""
    counts = np.asarray([len(p) for p in polygons], dtype=np.int64)
    vertices = np.concatenate(polygons, axis=0) if polygons else np.zeros((0, 2), dtype=np.float32)
    group.create_dataset(
        f"{name}_vertices", data=vertices.astype(np.float32), compression="gzip", compression_opts=6
    )
    group.create_dataset(f"{name}_offsets", data=np.concatenate([[0], np.cumsum(counts)]))


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    for path in (args.lab_repo, args.central_src):
        if str(path) not in sys.path:
            sys.path.insert(0, str(path))

    import s3fs
    from scripts.rf_mapping_pipeline.generate_registration_cell_examples_multi import (
        subject_sources,
        to_display,
    )
    from scripts.rf_mapping_pipeline.generate_rf_stability_publication_figures import SUBJECTS
    from scripts.rf_mapping_pipeline.make_koopman_depth_profiles import plane_depths
    from toolboxes.calcium_imaging_toolbox.actions.numerical.registration.rigid import (
        preprocess_projection,
        warp_footprints,
        warp_image,
    )
    from toolboxes.calcium_imaging_toolbox.constraints.schema import RigidTransform
    from toolboxes.calcium_imaging_toolbox.interfaces.adaptors.openscope_planar_zarr import (
        load_session_structural_data,
    )

    fs = s3fs.S3FileSystem(anon=True)
    inputs: list[Path] = []
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.output.exists():
        args.output.unlink()
    store = h5py.File(args.output, "w")

    # ------------------------------------------------------------------ 846289
    sources = []
    for source in subject_sources(FOOTPRINT_SUBJECT):
        pilot = json.loads((source["pilot"] / "manifest.json").read_text())
        frozen = json.loads((source["manifest"] / "manifest.json").read_text())
        inputs += [
            source["pilot"] / "manifest.json",
            source["manifest"] / "manifest.json",
            source["pilot"] / "registration_transforms.csv",
        ]
        excluded = set(frozen.get("excluded_sessions", []))
        planes = [
            p
            for p in pilot["planes"]
            if (source["manifest"] / f"accepted_tracks_{p.lower().replace('_', '')}.csv").exists()
        ]
        inputs += [
            source["manifest"] / f"accepted_tracks_{p.lower().replace('_', '')}.csv" for p in planes
        ]
        sources.append(
            {
                **source,
                "reference": pilot["reference_session"],
                "retained": [s for s in pilot["sessions"] if s not in excluded],
                "excluded": sorted(excluded),
                "planes": planes,
                "transforms": pd.read_csv(source["pilot"] / "registration_transforms.csv"),
            }
        )
    reference_session = sources[0]["reference"]
    if any(s["reference"] != reference_session for s in sources):
        raise ValueError("sources disagree on the reference session")
    retained = [s for s in sources[0]["retained"] if all(s in src["retained"] for src in sources)]
    moving_sessions = [s for s in retained if s != reference_session]
    ordered = [reference_session] + moving_sessions
    print(f"{FOOTPRINT_SUBJECT}: {len(ordered)} shared sessions", flush=True)

    foot_group = store.create_group("footprints")
    cell_group = store.create_group("tracked_cells")
    pixel_size_um = None
    cell_records = []
    for source in sources:
        for plane in source["planes"]:
            tag = plane.lower().replace("_", "")
            accepted = pd.read_csv(source["manifest"] / f"accepted_tracks_{tag}.csv")

            def load(item: str, plane: str = plane) -> object:
                return load_session_structural_data(
                    fs, item, plane, soma_only=item == reference_session
                )

            with ThreadPoolExecutor(max_workers=args.n_io_workers) as pool:
                loaded = dict(zip(ordered, pool.map(load, ordered), strict=True))
            reference = loaded[reference_session]
            pixel_size_um = float(reference.pixel_size_um)
            ref_index = {int(r): i for i, r in enumerate(reference.roi_ids)}
            ref_gray = to_display(reference.projection)

            # panel A: reference projection + accepted outlines
            roi_ids = [r for r in sorted(accepted["reference_roi_id"].unique()) if r in ref_index]
            polygons, polygon_roi = [], []
            for roi in roi_ids:
                for poly in mask_outlines(reference.footprints[ref_index[roi]] > 0):
                    polygons.append(poly)
                    polygon_roi.append(roi)
            plane_group = foot_group.create_group(plane)
            plane_group.create_dataset(
                "reference_image",
                data=np.round(ref_gray * 255).astype(np.uint8),
                compression="gzip",
                compression_opts=6,
            )
            write_ragged(plane_group, "outline", polygons)
            plane_group.create_dataset(
                "outline_roi_id", data=np.asarray(polygon_roi, dtype=np.int32)
            )
            plane_group.attrs.update(
                {
                    "area": plane.split("_")[0],
                    "n_accepted": len(roi_ids),
                    "reference_session": reference_session,
                    "pixel_size_um": pixel_size_um,
                }
            )
            print(f"  {plane}: {len(roi_ids)} accepted cells, {len(polygons)} outlines", flush=True)

            # panel B: tracked-cell crops (same selection rule as the lab figure)
            moving = accepted.loc[accepted["session_id"].isin(moving_sessions)]
            complete = moving.groupby("reference_roi_id")["session_id"].nunique()
            complete = complete[complete.eq(len(moving_sessions))].index
            if not len(complete):
                print(f"  {plane}: no cells span all shared sessions", flush=True)
                continue
            min_p = (
                moving.loc[moving["reference_roi_id"].isin(complete)]
                .groupby("reference_roi_id")["p_same"]
                .min()
                .sort_values(ascending=False)
            )
            picks = [int(min_p.index[0])]
            if CELLS_PER_PLANE > 1 and len(min_p) > 1:
                step = max(len(min_p) // CELLS_PER_PLANE, 1)
                picks += [int(r) for r in min_p.index[step::step][: CELLS_PER_PLANE - 1]]
            picks = list(dict.fromkeys(picks))[:CELLS_PER_PLANE]

            plane_tf = source["transforms"]
            plane_tf = plane_tf.loc[plane_tf["plane"].eq(plane)].set_index("session_id")
            pair_lookup = moving.set_index(["reference_roi_id", "session_id"])
            gray, warped = {}, {}
            for s in moving_sessions:
                row = plane_tf.loc[s]
                transform = RigidTransform(
                    float(row["angle_deg"]), float(row["shift_y_px"]), float(row["shift_x_px"])
                )
                aligned = warp_image(
                    preprocess_projection(loaded[s].projection),
                    transform.angle_deg,
                    (transform.shift_y_px, transform.shift_x_px),
                    order=1,
                )
                gray[s] = np.clip((aligned + 2.0) / 6.0, 0.0, 1.0)
                mov_index = {int(m): i for i, m in enumerate(loaded[s].roi_ids)}
                needed = [
                    mov_index[int(pair_lookup.loc[(roi, s), "moving_roi_id"])] for roi in picks
                ]
                warped[s] = dict(
                    zip(
                        picks, warp_footprints(loaded[s].footprints[needed], transform), strict=True
                    )
                )

            half = CROP_HALF_PX
            for roi in picks:
                footprint = reference.footprints[ref_index[roi]]
                ys, xs = np.nonzero(footprint > 0)
                y0 = int(np.clip(int(ys.mean()) - half, 0, ref_gray.shape[0] - 2 * half))
                x0 = int(np.clip(int(xs.mean()) - half, 0, ref_gray.shape[1] - 2 * half))

                def crop(
                    img: np.ndarray, y0: int = y0, x0: int = x0, half: int = half
                ) -> np.ndarray:
                    return img[y0 : y0 + 2 * half, x0 : x0 + 2 * half]

                images = [crop(ref_gray)] + [crop(gray[s]) for s in moving_sessions]
                masks = [crop(footprint > 0)] + [crop(warped[s][roi] > 0) for s in moving_sessions]
                p_same = [np.nan] + [
                    float(pair_lookup.loc[(roi, s), "p_same"]) for s in moving_sessions
                ]
                roi_group = cell_group.require_group(plane.split("_")[0]).create_group(
                    f"roi{roi:04d}"
                )
                roi_group.create_dataset(
                    "crops",
                    data=np.round(np.stack(images) * 255).astype(np.uint8),
                    compression="gzip",
                    compression_opts=6,
                )
                roi_group.create_dataset(
                    "masks",
                    data=np.stack(masks).astype(np.uint8),
                    compression="gzip",
                    compression_opts=6,
                )
                roi_group.create_dataset("p_same", data=np.asarray(p_same, dtype=np.float32))
                roi_group.attrs.update(
                    {
                        "plane": plane,
                        "roi_id": int(roi),
                        "min_p_same": float(min_p.loc[roi]),
                        "crop_origin_yx": [y0, x0],
                    }
                )
                cell_records.append(
                    {"plane": plane, "roi_id": int(roi), "min_p_same": float(min_p.loc[roi])}
                )
            print(f"  {plane}: tracked cells {picks}", flush=True)
            del loaded, gray, warped

    store.attrs["footprint_subject"] = FOOTPRINT_SUBJECT
    store.attrs["sessions"] = [s.encode() for s in ordered]
    store.attrs["session_dates"] = [s.split("_")[2].encode() for s in ordered]
    store.attrs["pixel_size_um"] = pixel_size_um
    store.attrs["crop_half_px"] = CROP_HALF_PX

    # --------------------------------------------------------- alignment NCC
    inventory_csv = (
        args.lab_repo / "documentation/experiment_documentation/openscope_rf_session_inventory.csv"
    )
    inputs.append(inventory_csv)
    inventory = pd.read_csv(inventory_csv)
    rows, null_rows, exclusions = [], [], {}
    for subject in SUBJECTS:
        depths = plane_depths(inventory, subject)
        for source in subject_sources(subject):
            pilot = json.loads((source["pilot"] / "manifest.json").read_text())
            frozen = json.loads((source["manifest"] / "manifest.json").read_text())
            excluded = set(frozen.get("excluded_sessions", []))
            exclusions.setdefault(subject, sorted(excluded))
            transforms_csv = source["pilot"] / "registration_transforms.csv"
            inputs += [
                source["pilot"] / "manifest.json",
                source["manifest"] / "manifest.json",
                transforms_csv,
            ]
            transforms = pd.read_csv(transforms_csv)
            keep = transforms.loc[
                transforms["plane"].isin(pilot["planes"])
                & ~transforms["session_id"].isin(excluded)
                & transforms["session_id"].ne(pilot["reference_session"])
            ]
            for record in keep.itertuples():
                if record.plane in depths:
                    rows.append(
                        {
                            "animal": subject,
                            "plane": record.plane,
                            "area": record.plane.split("_")[0],
                            "session_id": record.session_id,
                            "depth_um": depths[record.plane],
                            "rigid_ncc": float(record.rigid_ncc),
                            "identity_ncc": float(record.identity_ncc),
                        }
                    )
            fov_csv = source["pilot"] / "fov_correspondence_ncc.csv"
            if fov_csv.exists():
                inputs.append(fov_csv)
                fov = pd.read_csv(fov_csv)
                fov = fov.loc[
                    fov["moving_plane"].isin(pilot["planes"])
                    & ~fov["session_id"].isin(excluded)
                    & fov["session_id"].ne(pilot["reference_session"])
                    & fov["moving_plane"].ne(fov["reference_plane"])
                ]
                grouped = fov.groupby(["session_id", "moving_plane"])["rigid_ncc"].median()
                for (session_id, plane), value in grouped.items():
                    if plane in depths:
                        null_rows.append(
                            {
                                "animal": subject,
                                "plane": plane,
                                "session_id": session_id,
                                "mismatched_ncc": float(value),
                            }
                        )
    ncc = pd.DataFrame(rows)
    null_ncc = pd.DataFrame(null_rows)
    summary = (
        ncc.groupby(["animal", "area", "plane"])
        .agg(
            depth_um=("depth_um", "first"),
            ncc_aligned=("rigid_ncc", "mean"),
            ncc_unaligned=("identity_ncc", "mean"),
            n_sessions=("session_id", "nunique"),
        )
        .reset_index()
    )
    null_summary = (
        null_ncc.groupby(["animal", "plane"])["mismatched_ncc"]
        .mean()
        .rename("ncc_mismatched_plane")
        .reset_index()
    )
    summary = summary.merge(null_summary, on=["animal", "plane"], how="left")
    align = store.create_group("alignment")
    table = align.create_group("animal_plane")
    for column in summary.columns:
        values = summary[column].to_numpy()
        if values.dtype == object:
            values = values.astype("S")
        table.create_dataset(column, data=values)
    align.attrs.update(
        {
            "n_animals": int(ncc["animal"].nunique()),
            "n_session_plane_values": int(len(ncc)),
            "n_mismatched_values": int(len(null_ncc)),
        }
    )
    print(
        f"alignment: {len(summary)} animal-plane rows from {len(ncc)} session-plane values",
        flush=True,
    )

    store.attrs["created"] = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
    store.attrs["lab_repo_commit"] = git_commit(args.lab_repo)
    store.attrs["toolbox_commit"] = git_commit(args.central_src)
    store.close()

    unique_inputs = sorted({p.resolve() for p in inputs if p.exists()})
    provenance = {
        "description": (
            "Mesoscope cross-session registration intermediate: reference-day "
            "projections and accepted ROI outlines for mouse 846289, tracked-cell "
            "crops across sessions, and per-animal-plane alignment NCC for 10 mice."
        ),
        "generator": "scripts/extract_mesoscope_registration.py",
        "retrieved": dt.date.today().isoformat(),
        "pipeline": {
            "repository": "https://github.com/Dedalus9/openscope-ophys-qc",
            "commit": git_commit(args.lab_repo),
            "code": [
                "scripts/rf_mapping_pipeline/generate_registration_cell_examples_multi.py",
                "scripts/rf_mapping_pipeline/generate_accepted_cells_overlays_multi.py",
                "scripts/rf_mapping_pipeline/generate_registration_ncc_by_depth.py",
            ],
            "toolbox": {
                "package": "toolboxes.calcium_imaging_toolbox",
                "commit": git_commit(args.central_src),
            },
            "structural_images": "public OpenScope mesoscope processed zarr stores (anonymous S3)",
        },
        "parameters": {
            "footprint_subject": FOOTPRINT_SUBJECT,
            "reference_session": reference_session,
            "shared_sessions": ordered,
            "cells_per_plane": CELLS_PER_PLANE,
            "cell_selection": (
                "accepted cells present in every shared retained session, "
                "ranked by minimum calibrated match probability; first and "
                "evenly spaced picks"
            ),
            "crop_half_px": CROP_HALF_PX,
            "display_scaling": "(preprocess_projection + 2) / 6, clipped to [0, 1]",
            "alignment_metric": "masked NCC of rigidly aligned session vs plane reference",
            "mismatched_plane_reference": "median rigid NCC against every wrong reference plane",
            "animals": list(SUBJECTS),
        },
        "exclusions": {"excluded_sessions_by_animal": exclusions},
        "results": {
            "inputs": [
                {
                    "path": str(p.relative_to(args.lab_repo))
                    if args.lab_repo.resolve() in p.parents
                    else str(p),
                    "bytes": p.stat().st_size,
                    "sha256": sha256(p),
                }
                for p in unique_inputs
            ]
        },
        "tracked_cells": cell_records,
        "output": {
            "path": str(args.output.relative_to(REPO_ROOT))
            if REPO_ROOT in args.output.parents
            else str(args.output),
            "bytes": args.output.stat().st_size,
            "sha256": sha256(args.output),
        },
    }
    provenance_path = args.output.with_name(args.output.name.replace(".h5", ".provenance.json"))
    provenance_path.write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {args.output} ({args.output.stat().st_size / 1e6:.2f} MB) and {provenance_path}")


if __name__ == "__main__":
    main()
