"""Extract the mesoscope receptive-field stability intermediate.

Reduces the Rodriguez-lab OpenScope mesoscope RF-stability pipeline outputs
(``openscope-ophys-qc`` + ``rf_analysis_toolbox``) into one compact HDF5 file
that ``openscope_p3_publication.mesoscope_rf_stability_figure`` renders
offline:

* ``displacement/pairs``: for every animal, plane and session pair, the
  summed cross-validated squared RF-center displacement, the summed within-day
  noise reference and the number of cells passing the permissive reliability
  gate on both days. Animal means per day bin and their animal-bootstrap
  confidence intervals are recomputed from this table by the renderer.
* ``examples/roiNNNN``: three VISl_5 cells of mouse 843000 followed across
  eight sessions: repeat-averaged response per stimulus position and day, the
  daily local-Gabor RF map, its rectified center, the within-day reliability,
  and the mean +/- SEM response to presentations within 15 deg of the center.

The gate, estimator and selection rules are those of the lab figures
``displacement_crossvalidated_only_by_days_apart__gate_permissive.png`` and
``drift_raster_traces__gabor_window__VISl_5__roi{0024,0104,0134}.png``.

Example::

    python scripts/extract_mesoscope_rf_stability.py \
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
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "figure_sources" / "data" / "mesoscope-rf-stability"
OUTPUT_PATH = DATA_DIR / "mesoscope-rf-stability.h5"

VARIANT = "gabor_window"
DAY_BIN_EDGES = (0, 3, 6, 9, 15, 40)
EXAMPLE_ANIMAL = "843000"
EXAMPLE_PLANE = "VISl_5"
EXAMPLE_ROIS = (24, 104, 134)
N_PARTITIONS = 6

# lab run directories (relative to --lab-repo) behind the candidate figures
DISPLACEMENT_INPUT_ROOT = "experimental_outputs/numerical_outputs/cka_cross_session_k6shadow_gabor"
HALF_RUN = "rf_field_temporal_halves__20261025__run_001"
CELLS_RUN = "rf_field_gabor_window__20261109__run_001"
EXAMPLE_FIELD_RUN = (
    "experimental_outputs/numerical_outputs/cka_cross_session/843000/"
    "rf_field_gabor_window_partitions__20261109__run_001"
)
EXAMPLE_CACHE_DIR = (
    "experimental_outputs/figures/stimulus_sorted_rasters/843000/"
    "stimulus_sorted_rasters__20261102__run_001/cache"
)
EXAMPLE_MANIFEST_ROOT = (
    "experimental_outputs/numerical_outputs/rf_quadratic_koopman/843000/"
    "frozen_cell_manifest__20261019__run_001"
)
EXAMPLE_SIDECAR_DIR = (
    "experimental_outputs/numerical_outputs/stimulus_sorted_rasters/843000/"
    "gabor_center_traces__20261124__run_001"
)
INVENTORY_CSV = "documentation/experiment_documentation/openscope_rf_session_inventory.csv"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--lab-repo", type=Path, required=True)
    parser.add_argument("--central-src", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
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


def centered_corr_columns(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    a = a - a.mean(axis=0, keepdims=True)
    b = b - b.mean(axis=0, keepdims=True)
    num = (a * b).sum(axis=0)
    den = np.sqrt((a**2).sum(axis=0) * (b**2).sum(axis=0))
    with np.errstate(invalid="ignore", divide="ignore"):
        return num / den


def write_table(group: h5py.Group, frame: pd.DataFrame) -> None:
    for column in frame.columns:
        values = frame[column].to_numpy()
        if values.dtype == object:
            values = values.astype("S")
        group.create_dataset(column, data=values, compression="gzip", compression_opts=6)


def extract_displacement(lab_repo: Path, store: h5py.File, inputs: list[Path]) -> dict:
    from scripts.rf_mapping_pipeline.generate_displacement_bias_corrected_figures import (
        rectified_centers,
    )
    from scripts.rf_mapping_pipeline.generate_rf_stability_publication_figures import SUBJECTS

    input_root = lab_repo / DISPLACEMENT_INPUT_ROOT
    null_values, cv_rows = [], []
    for animal in SUBJECTS:
        half_path = input_root / animal / HALF_RUN / "rf_field_half_maps.npz"
        inputs.append(half_path)
        halves = np.load(half_path)
        plane_sessions: dict[str, list[str]] = {}
        for key in halves.files:
            v, plane, tag, half = key.split("__")
            if v == VARIANT and half == "A":
                plane_sessions.setdefault(plane, []).append(tag)
        for plane, tags in plane_sessions.items():
            tags = sorted(tags)
            centers, noise, floor2 = {}, {}, {}
            for tag in tags:
                map_a = np.asarray(halves[f"{VARIANT}__{plane}__{tag}__A"], float)
                map_b = np.asarray(halves[f"{VARIANT}__{plane}__{tag}__B"], float)
                c_a, c_b = rectified_centers(map_a), rectified_centers(map_b)
                centers[tag] = (c_a, c_b)
                floor2[tag] = ((c_a - c_b) ** 2).sum(axis=1)
                noise[tag] = (map_a - map_b) / 2.0
            for i, s in enumerate(tags):
                for t in tags[i + 1 :]:
                    null_values.append(centered_corr_columns(noise[s], noise[t]))
                    ca_s, cb_s = centers[s]
                    ca_t, cb_t = centers[t]
                    d2_cv = ((ca_t - ca_s) * (cb_t - cb_s)).sum(axis=1)
                    pair_floor2 = (floor2[s] + floor2[t]) / 2.0
                    days = abs((pd.Timestamp(t) - pd.Timestamp(s)).days)
                    for c in range(len(d2_cv)):
                        cv_rows.append(
                            {
                                "animal": animal,
                                "plane": plane,
                                "cell_index": c,
                                "session_s": s,
                                "session_t": t,
                                "days_apart": days,
                                "d2_cv": float(d2_cv[c]),
                                "floor2": float(pair_floor2[c]),
                            }
                        )
        print(f"[displacement] {animal}", flush=True)
    null = np.concatenate(null_values)
    null = null[np.isfinite(null)]
    p75 = float(np.percentile(null, 75))
    cv = pd.DataFrame(cv_rows)

    cell_frames = []
    for animal in SUBJECTS:
        cells_csv = input_root / animal / CELLS_RUN / "rf_field_cells.csv"
        inputs.append(cells_csv)
        cell_frames.append(pd.read_csv(cells_csv, dtype={"animal": str}))
    cells = pd.concat(cell_frames, ignore_index=True)
    cells_v = cells.loc[cells["variant"].eq(VARIANT)].copy()
    cells_v["cell_index"] = cells_v.groupby(["animal", "plane", "session"]).cumcount()
    rel = cells_v.set_index(["animal", "plane", "session", "cell_index"])["split_half_map_r"]
    r_s = rel.reindex(
        pd.MultiIndex.from_frame(cv[["animal", "plane", "session_s", "cell_index"]])
    ).to_numpy()
    r_t = rel.reindex(
        pd.MultiIndex.from_frame(cv[["animal", "plane", "session_t", "cell_index"]])
    ).to_numpy()
    finite = cv.loc[np.isfinite(cv["d2_cv"]) & np.isfinite(r_s) & np.isfinite(r_t)].copy()
    mask = (r_s[finite.index] > p75) & (r_t[finite.index] > p75)
    gated = finite.loc[mask].copy()
    retained_fraction = float(mask.mean())
    print(f"permissive gate r > {p75:.3f}: {retained_fraction:.1%} of pairs retained", flush=True)

    pairs = (
        gated.groupby(["animal", "plane", "session_s", "session_t", "days_apart"])
        .agg(d2_cv_sum=("d2_cv", "sum"), floor2_sum=("floor2", "sum"), n_cells=("d2_cv", "size"))
        .reset_index()
    )
    pairs["area"] = pairs["plane"].str.split("_").str[0]
    group = store.create_group("displacement")
    write_table(group.create_group("pairs"), pairs)
    group.attrs.update(
        {
            "variant": VARIANT,
            "gate": "permissive",
            "gate_statistic": "odd/even split-half map correlation",
            "gate_threshold": p75,
            "gate_null_percentile": 75,
            "retained_fraction": retained_fraction,
            "n_finite_pairs": int(len(finite)),
            "n_gated_pairs": int(len(gated)),
            "day_bin_edges": list(DAY_BIN_EDGES),
            "estimator": "cross-validated squared displacement",
            "animals": [a.encode() for a in SUBJECTS],
        }
    )
    return {
        "gate_threshold": p75,
        "retained_fraction": retained_fraction,
        "n_finite_pairs": int(len(finite)),
        "n_gated_pairs": int(len(gated)),
        "n_pair_rows": int(len(pairs)),
    }


def extract_examples(lab_repo: Path, store: h5py.File, inputs: list[Path]) -> dict:
    from toolboxes.rf_analysis_toolbox.interfaces.adaptors.openscope_session_rasters import (
        day_roi_column,
        load_day_inputs,
        load_half_maps,
        plane_tracks,
        subject_sessions,
    )
    from toolboxes.rf_analysis_toolbox.source_specific.numerical.rf_center_traces import (
        TRACE_T_GRID,
    )
    from toolboxes.rf_analysis_toolbox.source_specific.numerical.stimulus_sorted_rasters import (
        day_field,
        load_day_cache,
    )
    from toolboxes.rf_analysis_toolbox.source_specific.options.numerical.rf_center_trace_summaries import (  # noqa: E501
        compute_plane_trace_summaries,
    )
    from toolboxes.rf_analysis_toolbox.source_specific.options.visual.rf_center_trace_figures import (  # noqa: E501
        _unique_positions,
    )
    from toolboxes.rf_analysis_toolbox.source_specific.visual.stimulus_sorted_rasters import (
        day_row_position_means,
    )

    field_maps = lab_repo / EXAMPLE_FIELD_RUN / "rf_field_partition_maps.npz"
    inventory_csv = lab_repo / INVENTORY_CSV
    manifest_root = lab_repo / EXAMPLE_MANIFEST_ROOT
    sidecar_dir = lab_repo / EXAMPLE_SIDECAR_DIR
    cache_dir = lab_repo / EXAMPLE_CACHE_DIR
    inputs += [field_maps, inventory_csv, manifest_root / "manifest.json"]

    halves = load_half_maps(field_maps)
    sessions, reference = subject_sessions(EXAMPLE_ANIMAL, inventory_csv, [manifest_root])
    tracks = plane_tracks(EXAMPLE_ANIMAL, EXAMPLE_PLANE, reference, [manifest_root])
    if tracks is None:
        raise ValueError(f"no registered tracks for {EXAMPLE_PLANE}")
    product = compute_plane_trace_summaries(
        plane=EXAMPLE_PLANE,
        rois=list(EXAMPLE_ROIS),
        halves=halves,
        tracks=tracks,
        sessions=sessions,
        load_day_inputs_fn=load_day_inputs,
        day_roi_column_fn=day_roi_column,
        inventory_csv=inventory_csv,
        sidecar_dir=sidecar_dir,
        n_partitions=N_PARTITIONS,
        variant=VARIANT,
        signal_mode="observed",
    )
    dates = product["dates"]
    caches = {d: load_day_cache(cache_dir, EXAMPLE_PLANE, d) for d in dates}
    inputs += [cache_dir / f"{EXAMPLE_PLANE}__{d}.npz" for d in dates]
    uniq = _unique_positions(caches[dates[0]])

    group = store.create_group("examples")
    group.create_dataset("positions_deg", data=uniq.astype(np.float32))
    group.create_dataset("t_grid_s", data=np.asarray(TRACE_T_GRID, dtype=np.float32))
    group.attrs.update(
        {
            "animal": EXAMPLE_ANIMAL,
            "plane": EXAMPLE_PLANE,
            "dates": [d.encode() for d in dates],
            "variant": VARIANT,
            "n_partitions": N_PARTITIONS,
            "rf_near_radius_deg": 15.0,
            "signal": "observed dF/F, standardized",
            "center_definition": "rectified centroid of the mean partition map",
        }
    )
    records = []
    for roi in EXAMPLE_ROIS:
        cell = product["cells"][roi]
        day_rows = []
        for d in dates:
            cache_ids = caches[d]["ref_roi_ids"].astype(int)
            matches = np.flatnonzero(cache_ids == roi)
            if len(matches) != 1:
                raise ValueError(f"{EXAMPLE_PLANE} {d}: expected one cache entry for ROI {roi}")
            day_rows.append(day_row_position_means(caches[d], int(matches[0]), uniq))
        fields = np.stack(
            [
                day_field(halves, EXAMPLE_PLANE, d, n_partitions=N_PARTITIONS, variant=VARIANT)[
                    :, cell
                ]
                for d in dates
            ]
        )
        rel = np.asarray([product["rel"][d][cell] for d in dates], dtype=np.float32)
        centers = np.stack([product["cen"][d][cell] for d in dates]).astype(np.float32)
        traces = product["traces"][roi]
        obs_mean = np.stack([traces[d]["obs"][0] for d in dates]).astype(np.float32)
        obs_sem = np.stack([traces[d]["obs"][1] for d in dates]).astype(np.float32)
        n_trials = np.asarray([traces[d]["n"] for d in dates], dtype=np.int32)
        sidecar = Path(product["sidecars"][roi])
        inputs.append(sidecar)
        roi_group = group.create_group(f"roi{roi:04d}")
        roi_group.create_dataset("position_means", data=np.vstack(day_rows).astype(np.float32))
        roi_group.create_dataset("rf_map", data=fields.astype(np.float32))
        roi_group.create_dataset("center_deg", data=centers)
        roi_group.create_dataset("reliability", data=rel)
        roi_group.create_dataset("trace_mean", data=obs_mean)
        roi_group.create_dataset("trace_sem", data=obs_sem)
        roi_group.create_dataset("n_trials", data=n_trials)
        roi_group.attrs.update({"roi_id": int(roi), "cell_index": int(cell)})
        records.append(
            {
                "roi_id": int(roi),
                "centers_deg": centers.round(2).tolist(),
                "reliability": rel.round(3).tolist(),
                "n_trials": n_trials.tolist(),
            }
        )
        print(f"[examples] roi {roi}: centers {centers.round(1).tolist()}", flush=True)
    return {"dates": dates, "rois": records}


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    for path in (args.lab_repo, args.central_src):
        if str(path) not in sys.path:
            sys.path.insert(0, str(path))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.output.exists():
        args.output.unlink()
    inputs: list[Path] = []
    with h5py.File(args.output, "w") as store:
        displacement = extract_displacement(args.lab_repo, store, inputs)
        examples = extract_examples(args.lab_repo, store, inputs)
        store.attrs["created"] = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
        store.attrs["lab_repo_commit"] = git_commit(args.lab_repo)
        store.attrs["toolbox_commit"] = git_commit(args.central_src)

    lab_root = args.lab_repo.resolve()
    unique_inputs = sorted({p.resolve() for p in inputs if p.exists()})
    provenance = {
        "description": (
            "Mesoscope receptive-field stability intermediate: gated cross-validated "
            "RF-center displacement per animal, plane and session pair for 10 mice, "
            "and three example VISl_5 cells of mouse 843000 across eight sessions."
        ),
        "generator": "scripts/extract_mesoscope_rf_stability.py",
        "retrieved": dt.date.today().isoformat(),
        "pipeline": {
            "repository": "https://github.com/Dedalus9/openscope-ophys-qc",
            "commit": git_commit(args.lab_repo),
            "code": [
                "scripts/rf_mapping_pipeline/generate_gated_displacement_days_apart_by_area.py",
                "scripts/rf_mapping_pipeline/generate_displacement_bias_corrected_figures.py",
            ],
            "toolbox": {
                "package": "toolboxes.rf_analysis_toolbox",
                "run_script": "run_scripts/drift_raster_trace_catalog.py",
                "commit": git_commit(args.central_src),
            },
            "methods": "https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing/discussions/195",
        },
        "parameters": {
            "rf_variant": VARIANT,
            "n_partitions": N_PARTITIONS,
            "displacement_runs": {
                "input_root": DISPLACEMENT_INPUT_ROOT,
                "half_run": HALF_RUN,
                "cells_run": CELLS_RUN,
            },
            "day_bin_edges": list(DAY_BIN_EDGES),
            "gate": {
                "name": "permissive",
                "statistic": "odd/even split-half map correlation on both days",
                "null": "correlation of half-difference maps across days, 75th percentile",
                **{k: displacement[k] for k in ("gate_threshold", "retained_fraction")},
            },
            "examples": {
                "animal": EXAMPLE_ANIMAL,
                "plane": EXAMPLE_PLANE,
                "rois": list(EXAMPLE_ROIS),
                "dates": examples["dates"],
                "rf_near_radius_deg": 15.0,
                "signal": "observed dF/F",
            },
        },
        "results": {
            "gate_threshold": displacement["gate_threshold"],
            "retained_fraction": displacement["retained_fraction"],
            "n_finite_pairs": displacement["n_finite_pairs"],
            "n_gated_pairs": displacement["n_gated_pairs"],
            "examples": examples["rois"],
            "inputs": [
                {
                    "path": str(p.relative_to(lab_root)) if lab_root in p.parents else str(p),
                    "bytes": p.stat().st_size,
                    "sha256": sha256(p),
                }
                for p in unique_inputs
            ],
        },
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
