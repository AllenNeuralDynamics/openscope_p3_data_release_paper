"""Mesoscope cross-session cell registration.

Draws the static registration figure from the committed intermediate
``figure_sources/data/mesoscope-registration/mesoscope-registration.h5``,
written by ``scripts/extract_mesoscope_registration.py`` from the Rodriguez
lab registration pipeline (structural alignment, footprint matching and manual
review happen there; this module only draws the reduced results).

* A: reference-day average projections of mouse 846289 for each imaging plane
  with the outlines of the manually reviewed, accepted ROI footprints.
* B: two accepted cells per plane followed across the eight shared sessions
  (rows: cells; columns: sessions), matched footprint outlined, with the
  calibrated match probability per session.
* C: alignment quality by imaging depth across 10 mice: masked normalized
  cross-correlation of each rigidly aligned session against its plane
  reference, with the no-alignment and mismatched-plane references.
"""

from __future__ import annotations

import hashlib
import io
import json
import re
from pathlib import Path

import h5py
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.gridspec import GridSpec, GridSpecFromSubplotSpec
from matplotlib.lines import Line2D

from .figure_typography import normalize_figure_svg
from .image_encoding import canonical_svg_images
from .slap2_figure5 import stable_svg_ids

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "figure_sources" / "data" / "mesoscope-registration"
DATA_PATH = DATA_DIR / "mesoscope-registration.h5"
PROVENANCE_PATH = DATA_DIR / "mesoscope-registration.provenance.json"
OUTPUT_PATH = REPO_ROOT / "images" / "figures" / "generated" / "mesoscope-registration.svg"

AREAS = ("VISp", "VISl")
AREA_COLORS = {"VISp": "#2166ac", "VISl": "#b2182b"}
OUTLINE_COLOR = "#ffd92f"
METRICS = (
    ("ncc_aligned", "#4477AA", "o-", "rigid alignment"),
    ("ncc_unaligned", "#CCBB44", "^-", "no alignment"),
    ("ncc_mismatched_plane", "0.4", "s--", "mismatched-plane reference"),
)
ANIMAL_MARKERS = ("o", "s", "^", "D", "v", "P", "X", "<", ">", "*")
BOOTSTRAP_SAMPLES = 10000
BOOTSTRAP_SEED = 20261207

TICK = 9.0
LABEL = 10.0
TITLE = 11.0
LETTER = 18.0
FIG_W = 15.0
FIG_H = 12.6

RC_PARAMS = {
    "font.family": "DejaVu Sans",
    "font.size": LABEL,
    "axes.linewidth": 0.45,
    "xtick.labelsize": TICK,
    "ytick.labelsize": TICK,
    "xtick.major.width": 0.45,
    "ytick.major.width": 0.45,
    "xtick.major.size": 2.5,
    "ytick.major.size": 2.5,
    "legend.frameon": False,
    "svg.fonttype": "none",
    "svg.hashsalt": "openscope-p3-mesoscope-registration",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _decode(value):
    if isinstance(value, bytes):
        return value.decode("utf-8")
    if isinstance(value, np.ndarray) and value.dtype.kind in "SO":
        return np.asarray([_decode(v) for v in value])
    return value


def _table(group: h5py.Group) -> pd.DataFrame:
    return pd.DataFrame({name: _decode(ds[:]) for name, ds in group.items()})


def _ragged(group: h5py.Group, name: str) -> list[np.ndarray]:
    vertices = group[f"{name}_vertices"][:]
    offsets = group[f"{name}_offsets"][:]
    return [vertices[a:b] for a, b in zip(offsets[:-1], offsets[1:], strict=True)]


def plane_sort_key(plane: str) -> tuple[int, int]:
    area, index = plane.split("_")
    return (AREAS.index(area), int(index))


def load_registration(path: Path = DATA_PATH, provenance: Path = PROVENANCE_PATH) -> dict:
    """The committed intermediate, after checking it against its provenance checksum."""
    expected = json.loads(provenance.read_text(encoding="utf-8"))["output"]["sha256"]
    if sha256(path) != expected:
        raise ValueError(f"{path.name} does not match the SHA-256 in {provenance.name}")
    data: dict = {"footprints": {}, "tracked_cells": {}}
    with h5py.File(path, "r") as hf:
        data["attrs"] = {key: _decode(value) for key, value in hf.attrs.items()}
        for plane in sorted(hf["footprints"], key=plane_sort_key):
            group = hf["footprints"][plane]
            data["footprints"][plane] = {
                "image": group["reference_image"][:],
                "outlines": _ragged(group, "outline"),
                "attrs": {key: _decode(value) for key, value in group.attrs.items()},
            }
        for area in AREAS:
            cells = []
            for name in hf["tracked_cells"][area]:
                group = hf["tracked_cells"][area][name]
                cells.append(
                    {
                        "crops": group["crops"][:],
                        "masks": group["masks"][:],
                        "p_same": group["p_same"][:],
                        "attrs": {key: _decode(value) for key, value in group.attrs.items()},
                    }
                )
            cells.sort(
                key=lambda cell: (
                    plane_sort_key(cell["attrs"]["plane"]),
                    -cell["attrs"]["min_p_same"],
                )
            )
            data["tracked_cells"][area] = cells
        data["alignment"] = _table(hf["alignment/animal_plane"])
        data["alignment_attrs"] = dict(hf["alignment"].attrs)
    return data


def animal_bootstrap(values: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    """Percentile 95% interval of the mean, resampling animals."""
    if len(values) < 2:
        return (np.nan, np.nan)
    draws = values[rng.integers(0, len(values), (BOOTSTRAP_SAMPLES, len(values)))].mean(axis=1)
    return (float(np.quantile(draws, 0.025)), float(np.quantile(draws, 0.975)))


def depth_summary(
    alignment: pd.DataFrame, area: str, column: str, rng: np.random.Generator
) -> pd.DataFrame:
    """Across-animal mean and bootstrap interval per plane, ordered by depth."""
    sub = alignment.loc[alignment["area"].eq(area)]
    rows = []
    for plane, frame in sub.groupby("plane"):
        values = frame[column].dropna().to_numpy(dtype=float)
        if not len(values):
            continue
        low, high = animal_bootstrap(values, rng)
        rows.append(
            {
                "plane": plane,
                "depth_um": float(frame["depth_um"].median()),
                "mean": float(values.mean()),
                "low": low,
                "high": high,
                "n_animals": int(frame["animal"].nunique()),
            }
        )
    return pd.DataFrame(rows).sort_values("depth_um").reset_index(drop=True)


def _panel_letter(fig: plt.Figure, x: float, y: float, letter: str) -> None:
    text = fig.text(x, y, letter, fontsize=LETTER, fontweight="bold", ha="left", va="top")
    text.set_gid(f"panel-label-{letter}")


def _draw_footprints(fig: plt.Figure, spec, data: dict) -> None:
    planes = list(data["footprints"])
    grid = GridSpecFromSubplotSpec(1, len(planes), subplot_spec=spec, wspace=0.04)
    pixel_size = float(data["attrs"]["pixel_size_um"])
    for index, plane in enumerate(planes):
        entry = data["footprints"][plane]
        ax = fig.add_subplot(grid[0, index])
        ax.set_gid(f"footprints-{plane}")
        ax.imshow(entry["image"], cmap="gray", vmin=0, vmax=255, interpolation="nearest")
        for polygon in entry["outlines"]:
            ax.plot(polygon[:, 0], polygon[:, 1], color=OUTLINE_COLOR, lw=0.45)
        area = entry["attrs"]["area"]
        ax.set_title(
            f"{plane}\n{int(entry['attrs']['n_accepted'])} accepted cells",
            fontsize=TICK,
            color=AREA_COLORS[area],
            pad=2,
        )
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor(AREA_COLORS[area])
            spine.set_linewidth(0.8)
        if index == 0:
            height, width = entry["image"].shape
            bar = 100.0 / pixel_size
            ax.plot([0.05 * width, 0.05 * width + bar], [0.94 * height] * 2, color="white", lw=1.6)
            ax.text(
                0.05 * width + bar / 2,
                0.91 * height,
                "100 µm",
                color="white",
                ha="center",
                va="bottom",
                fontsize=TICK - 1,
            )


def _draw_tracked_cells(fig: plt.Figure, spec, data: dict) -> None:
    dates = [str(d) for d in data["attrs"]["session_dates"]]
    n_sessions = len(dates)
    outer = GridSpecFromSubplotSpec(1, 2, subplot_spec=spec, wspace=0.12)
    for column, area in enumerate(AREAS):
        cells = data["tracked_cells"][area]
        grid = GridSpecFromSubplotSpec(
            len(cells), n_sessions, subplot_spec=outer[0, column], wspace=0.04, hspace=0.06
        )
        for row, cell in enumerate(cells):
            for session in range(n_sessions):
                ax = fig.add_subplot(grid[row, session])
                ax.imshow(
                    cell["crops"][session], cmap="gray", vmin=0, vmax=255, interpolation="nearest"
                )
                ax.contour(
                    cell["masks"][session] > 0, levels=[0.5], colors=[OUTLINE_COLOR], linewidths=0.6
                )
                ax.set_xticks([])
                ax.set_yticks([])
                for spine in ax.spines.values():
                    spine.set_linewidth(0.3)
                    spine.set_edgecolor("0.6")
                if session > 0:
                    ax.text(
                        0.97,
                        0.04,
                        f"{cell['p_same'][session]:.2f}",
                        color="white",
                        fontsize=TICK - 2.5,
                        ha="right",
                        va="bottom",
                        transform=ax.transAxes,
                    )
                if row == 0:
                    label = "reference\n" + dates[0] if session == 0 else dates[session]
                    ax.set_title(label, fontsize=TICK - 2, pad=2)
                if session == 0:
                    attrs = cell["attrs"]
                    ax.set_ylabel(
                        f"{attrs['plane']}\nROI {int(attrs['roi_id'])}",
                        fontsize=TICK - 2,
                        color=AREA_COLORS[area],
                        rotation=0,
                        ha="right",
                        va="center",
                        labelpad=4,
                    )
        if cells:
            title_ax = fig.add_subplot(outer[0, column], frameon=False)
            title_ax.set_xticks([])
            title_ax.set_yticks([])
            title_ax.set_title(area, fontsize=TITLE, color=AREA_COLORS[area], pad=22)


def _draw_alignment(fig: plt.Figure, spec, data: dict) -> list[plt.Axes]:
    alignment = data["alignment"]
    animals = sorted(alignment["animal"].unique())
    markers = dict(zip(animals, ANIMAL_MARKERS, strict=False))
    offsets = dict(zip(animals, np.linspace(-9, 9, len(animals)), strict=True))
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    grid = GridSpecFromSubplotSpec(1, 2, subplot_spec=spec, wspace=0.08)
    axes = []
    for column, area in enumerate(AREAS):
        ax = fig.add_subplot(grid[0, column], sharey=axes[0] if axes else None)
        ax.set_gid(f"alignment-{area}")
        sub = alignment.loc[alignment["area"].eq(area)]
        for metric, color, style, label in METRICS:
            for animal in animals:
                frame = sub.loc[sub["animal"].eq(animal)]
                if frame.empty:
                    continue
                ax.scatter(
                    frame["depth_um"] + offsets[animal],
                    frame[metric],
                    s=22,
                    color=color,
                    alpha=0.5,
                    marker=markers[animal],
                    linewidths=0,
                )
            summary = depth_summary(alignment, area, metric, rng)
            ax.plot(
                summary["depth_um"],
                summary["mean"],
                style,
                color=color,
                lw=1.8,
                ms=5.5,
                label=label if column == 0 else None,
                zorder=4,
            )
            ax.fill_between(
                summary["depth_um"],
                summary["low"],
                summary["high"],
                color=color,
                alpha=0.15,
                lw=0,
                zorder=1,
            )
        for _, row in depth_summary(alignment, area, METRICS[0][0], rng).iterrows():
            ax.annotate(
                f"{row['plane']}\nn = {row['n_animals']}",
                (row["depth_um"], 1.0),
                xycoords=("data", "axes fraction"),
                textcoords="offset points",
                xytext=(0, 3),
                ha="center",
                va="bottom",
                fontsize=TICK - 1.5,
            )
        ax.set_xlabel("imaging depth (µm)", fontsize=LABEL)
        ax.set_title(area, fontsize=TITLE, color=AREA_COLORS[area], pad=26)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="0.9", lw=0.6)
        ax.spines[["top", "right"]].set_visible(False)
        if column:
            ax.tick_params(labelleft=False)
        axes.append(ax)
    axes[0].set_ylabel("masked NCC vs reference projection", fontsize=LABEL)
    handles, labels = axes[0].get_legend_handles_labels()
    bottom = min(ax.get_position().y0 for ax in axes)
    legend = fig.legend(
        handles,
        labels,
        fontsize=TICK,
        loc="upper left",
        ncols=3,
        bbox_to_anchor=(axes[0].get_position().x0, bottom - 0.045),
        title="line = across-animal mean; band = animal-bootstrap 95% CI",
        title_fontsize=TICK - 1,
        alignment="left",
    )
    legend.set_gid("alignment-metric-legend")
    animal_handles = [
        Line2D([], [], marker=markers[a], color="0.35", ls="", ms=5, label=a) for a in animals
    ]
    animal_legend = fig.legend(
        handles=animal_handles,
        fontsize=TICK - 1,
        ncols=5,
        loc="upper left",
        title="animal (marker)",
        title_fontsize=TICK - 1,
        bbox_to_anchor=(axes[1].get_position().x0, bottom - 0.045),
        alignment="left",
    )
    animal_legend.set_gid("alignment-animal-legend")
    return axes


def build_figure(data: dict) -> plt.Figure:
    fig = plt.figure(figsize=(FIG_W, FIG_H))
    n_cells = max(len(cells) for cells in data["tracked_cells"].values())
    outer = GridSpec(
        3,
        1,
        figure=fig,
        height_ratios=[200, 55 * n_cells, 400],
        left=0.06,
        right=0.99,
        top=0.95,
        bottom=0.11,
        hspace=0.42,
    )
    _draw_footprints(fig, outer[0], data)
    _draw_tracked_cells(fig, outer[1], data)
    _draw_alignment(fig, outer[2], data)
    rows = [outer[i].get_position(fig).y1 for i in range(3)]
    for letter, y in zip("ABC", rows, strict=True):
        _panel_letter(fig, 0.01, min(y + 0.035, 0.995), letter)
    return fig


def _normalize_path_signed_zero(svg: str) -> str:
    """Replace signed zero (-0) in SVG path data so marker paths match across libm builds."""
    return re.sub(
        r' d="([^"]+)"',
        lambda m: ' d="' + re.sub(r"(?<=[ ,])-0(?=[ ,]|$)", "0", m.group(1)) + '"',
        svg,
    )


def write_mesoscope_registration_svg(
    output: Path = OUTPUT_PATH, data_path: Path = DATA_PATH
) -> Path:
    """Render the static registration figure from the committed intermediate."""
    data = load_registration(data_path)
    with mpl.rc_context(RC_PARAMS):
        fig = build_figure(data)
        buffer = io.StringIO()
        fig.savefig(buffer, format="svg", dpi=200, metadata={"Date": None, "Creator": None})
        plt.close(fig)
    svg = canonical_svg_images(buffer.getvalue())
    svg = normalize_figure_svg(svg)
    svg = stable_svg_ids(svg, "mesoscope-reg")
    svg = _normalize_path_signed_zero(svg)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(svg, encoding="utf-8", newline="\n")
    return output
