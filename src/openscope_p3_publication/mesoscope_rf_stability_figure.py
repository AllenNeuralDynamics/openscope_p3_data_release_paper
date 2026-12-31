"""Mesoscope receptive-field stability across sessions.

Draws the static receptive-field stability figure from the committed
intermediate ``figure_sources/data/mesoscope-rf-stability/mesoscope-rf-stability.h5``,
written by ``scripts/extract_mesoscope_rf_stability.py`` from the Rodriguez lab
RF-stability pipeline. The RF estimates, the reliability gate and the
cross-validated displacement estimator live there; this module only
aggregates the committed per-pair table and draws.

* A: cross-validated squared displacement of the RF center between session
  pairs against days apart, VISp and VISl, with the within-day noise
  reference; animal means per day bin, across-animal mean and
  animal-bootstrap 95% CI.
* B: three VISl cells of one mouse across eight sessions: repeat-averaged
  response per stimulus position and day (raster), the daily RF map with its
  center, and the response to presentations near the RF center.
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
DATA_DIR = REPO_ROOT / "figure_sources" / "data" / "mesoscope-rf-stability"
DATA_PATH = DATA_DIR / "mesoscope-rf-stability.h5"
PROVENANCE_PATH = DATA_DIR / "mesoscope-rf-stability.provenance.json"
OUTPUT_PATH = REPO_ROOT / "images" / "figures" / "generated" / "mesoscope-rf-stability.svg"

AREAS = ("VISp", "VISl")
AREA_COLORS = {"VISp": "#2166ac", "VISl": "#b2182b"}
CV_COLOR, FLOOR_COLOR = "#4477AA", "0.45"
ANIMAL_MARKERS = ("o", "s", "^", "D", "v", "P", "X", "<", ">", "*")
BOOTSTRAP_SAMPLES = 10000
BOOTSTRAP_SEED = 20261207
STIM_SPAN_S = (0.0, 0.267)
TRACE_COLOR = "tab:green"
RASTER_CMAP = "viridis"
FIELD_CMAP = "Reds"

TICK = 9.0
LABEL = 10.0
TITLE = 11.0
LETTER = 18.0
FIG_W = 15.0
FIG_H = 17.0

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
    "svg.hashsalt": "openscope-p3-mesoscope-rf-stability",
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


def load_rf_stability(path: Path = DATA_PATH, provenance: Path = PROVENANCE_PATH) -> dict:
    """The committed intermediate, after checking it against its provenance checksum."""
    expected = json.loads(provenance.read_text(encoding="utf-8"))["output"]["sha256"]
    if sha256(path) != expected:
        raise ValueError(f"{path.name} does not match the SHA-256 in {provenance.name}")
    data: dict = {}
    with h5py.File(path, "r") as hf:
        data["attrs"] = {key: _decode(value) for key, value in hf.attrs.items()}
        data["pairs"] = _table(hf["displacement/pairs"])
        data["displacement_attrs"] = {
            key: _decode(value) for key, value in hf["displacement"].attrs.items()
        }
        examples = hf["examples"]
        data["example_attrs"] = {key: _decode(value) for key, value in examples.attrs.items()}
        data["positions_deg"] = examples["positions_deg"][:]
        data["t_grid_s"] = examples["t_grid_s"][:]
        data["examples"] = []
        for name in sorted(key for key in examples if key.startswith("roi")):
            group = examples[name]
            data["examples"].append(
                {
                    "attrs": {key: _decode(value) for key, value in group.attrs.items()},
                    **{key: group[key][:] for key in group},
                }
            )
    return data


def animal_bootstrap(values: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    """Percentile 95% interval of the mean, resampling animals."""
    if len(values) < 2:
        return (np.nan, np.nan)
    draws = values[rng.integers(0, len(values), (BOOTSTRAP_SAMPLES, len(values)))].mean(axis=1)
    return (float(np.quantile(draws, 0.025)), float(np.quantile(draws, 0.975)))


def animal_bin_means(pairs: pd.DataFrame, edges: list[int]) -> pd.DataFrame:
    """Mean displacement and noise reference per animal, area and day bin.

    Means are over gated cell pairs, pooled across planes and session pairs,
    exactly as the pipeline computes them from its per-cell table.
    """
    frame = pairs.copy()
    frame["day_bin"] = pd.cut(frame["days_apart"], bins=np.asarray(edges, float), right=True)
    grouped = (
        frame.groupby(["area", "animal", "day_bin"], observed=True)
        .agg(
            d2_cv_sum=("d2_cv_sum", "sum"),
            floor2_sum=("floor2_sum", "sum"),
            n_cells=("n_cells", "sum"),
            days_median=("days_apart", "median"),
        )
        .reset_index()
    )
    grouped["d2_cv"] = grouped["d2_cv_sum"] / grouped["n_cells"]
    grouped["floor2"] = grouped["floor2_sum"] / grouped["n_cells"]
    return grouped


def bin_summary(
    per_animal: pd.DataFrame, column: str, rng: np.random.Generator, bin_center: pd.Series
) -> pd.DataFrame:
    rows = []
    for day_bin, frame in per_animal.groupby("day_bin", observed=True):
        values = frame[column].dropna().to_numpy(dtype=float)
        if not len(values):
            continue
        low, high = animal_bootstrap(values, rng)
        rows.append(
            {
                "day_bin": day_bin,
                "x": float(bin_center.loc[day_bin]),
                "mean": float(values.mean()),
                "low": low,
                "high": high,
                "n_animals": int(frame["animal"].nunique()),
            }
        )
    return pd.DataFrame(rows).sort_values("x").reset_index(drop=True)


def _panel_letter(fig: plt.Figure, x: float, y: float, letter: str) -> None:
    text = fig.text(x, y, letter, fontsize=LETTER, fontweight="bold", ha="left", va="top")
    text.set_gid(f"panel-label-{letter}")


def _draw_displacement(fig: plt.Figure, spec, data: dict) -> list[plt.Axes]:
    pairs = data["pairs"]
    edges = [int(e) for e in data["displacement_attrs"]["day_bin_edges"]]
    per_animal = animal_bin_means(pairs, edges)
    animals = sorted(pairs["animal"].unique())
    markers = dict(zip(animals, ANIMAL_MARKERS, strict=False))
    offsets = dict(zip(animals, np.linspace(-0.7, 0.7, len(animals)), strict=True))
    all_pairs = pairs.assign(
        day_bin=pd.cut(pairs["days_apart"], bins=np.asarray(edges, float), right=True)
    )
    bin_center = all_pairs.groupby("day_bin", observed=True)["days_apart"].median()
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    grid = GridSpecFromSubplotSpec(1, 2, subplot_spec=spec, wspace=0.08)
    axes = []
    for column, area in enumerate(AREAS):
        ax = fig.add_subplot(grid[0, column], sharey=axes[0] if axes else None)
        ax.set_gid(f"displacement-{area}")
        sub = per_animal.loc[per_animal["area"].eq(area)].copy()
        sub["x"] = sub["day_bin"].map(bin_center).astype(float)
        for metric, color, style, label in (
            ("d2_cv", CV_COLOR, "o-", "cross-validated displacement"),
            ("floor2", FLOOR_COLOR, "s--", "within-day noise reference"),
        ):
            for animal in animals:
                frame = sub.loc[sub["animal"].eq(animal)]
                if frame.empty:
                    continue
                ax.scatter(
                    frame["x"] + offsets[animal],
                    frame[metric],
                    s=22,
                    color=color,
                    alpha=0.5,
                    marker=markers[animal],
                    linewidths=0,
                )
            summary = bin_summary(sub, metric, rng, bin_center)
            ax.plot(
                summary["x"],
                summary["mean"],
                style,
                color=color,
                lw=1.8,
                ms=5.5,
                label=label if column == 0 else None,
                zorder=4,
            )
            ax.fill_between(
                summary["x"],
                summary["low"],
                summary["high"],
                color=color,
                alpha=0.15,
                lw=0,
                zorder=1,
            )
        for _, row in bin_summary(sub, "d2_cv", rng, bin_center).iterrows():
            interval = row["day_bin"]
            ax.annotate(
                f"{int(interval.left) + 1}–{int(interval.right)} d\nn = {row['n_animals']}",
                (row["x"], 1.0),
                xycoords=("data", "axes fraction"),
                textcoords="offset points",
                xytext=(0, 3),
                ha="center",
                va="bottom",
                fontsize=TICK - 1.5,
            )
        ax.set_xlabel("days between recording sessions", fontsize=LABEL)
        ax.set_title(area, fontsize=TITLE, color=AREA_COLORS[area], pad=26)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="0.9", lw=0.6)
        ax.spines[["top", "right"]].set_visible(False)
        if column:
            ax.tick_params(labelleft=False)
        axes.append(ax)
    axes[0].set_ylabel("squared RF-center displacement (deg²)", fontsize=LABEL)
    handles, labels = axes[0].get_legend_handles_labels()
    bottom = min(ax.get_position().y0 for ax in axes)
    legend = fig.legend(
        handles,
        labels,
        fontsize=TICK,
        loc="upper left",
        ncols=2,
        bbox_to_anchor=(axes[0].get_position().x0, bottom - 0.035),
        title="points = animal means per day bin; line = across-animal mean; "
        "band = animal-bootstrap 95% CI",
        title_fontsize=TICK - 1,
        alignment="left",
    )
    legend.set_gid("displacement-metric-legend")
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
        bbox_to_anchor=(axes[1].get_position().x0, bottom - 0.035),
        alignment="left",
    )
    animal_legend.set_gid("displacement-animal-legend")
    return axes


def robust_norm(rows: np.ndarray) -> np.ndarray:
    """Rectified per-row scaling: negatives to 0, positive 99.5th percentile to 1."""
    values = np.clip(np.nan_to_num(rows), 0.0, None)
    high = np.nanpercentile(values, 99.5, axis=1, keepdims=True)
    high = np.where(high > 0, high, 1.0)
    return np.clip(values / high, 0.0, 1.0)


def center_to_column(center_xy: np.ndarray, positions: np.ndarray) -> float:
    return float(
        np.argmin(np.hypot(positions[:, 0] - center_xy[0], positions[:, 1] - center_xy[1]))
    )


def _draw_example(
    fig: plt.Figure, spec, example: dict, data: dict, *, first: bool, last: bool
) -> None:
    dates = [str(d) for d in data["example_attrs"]["dates"]]
    positions = data["positions_deg"]
    t_grid = data["t_grid_s"]
    n_days = len(dates)
    grid = GridSpecFromSubplotSpec(
        3, n_days, subplot_spec=spec, height_ratios=[24, 17, 19], hspace=0.5, wspace=0.12
    )
    roi = int(example["attrs"]["roi_id"])
    area, plane = data["example_attrs"]["plane"].split("_")[0], data["example_attrs"]["plane"]

    # raster: days x positions
    ax = fig.add_subplot(grid[0, :])
    ax.set_gid(f"example-raster-roi{roi:04d}")
    ax.imshow(
        robust_norm(example["position_means"]),
        aspect="auto",
        cmap=RASTER_CMAP,
        interpolation="nearest",
        vmin=0.0,
        vmax=1.0,
    )
    x_change = np.flatnonzero(np.diff(positions[:, 0]) != 0) + 1
    for c in x_change:
        ax.axvline(c - 0.5, color="white", linewidth=0.8, zorder=4)
    edges = np.concatenate([[0], x_change, [len(positions)]])
    mids = 0.5 * (edges[:-1] + edges[1:])
    ax.set_xticks(mids)
    ax.set_xticklabels([f"{int(positions[int(e), 0])}°" for e in edges[:-1]], fontsize=TICK - 1)
    ax.xaxis.tick_top()
    ax.tick_params(axis="x", length=0, pad=1)
    for row, center in enumerate(example["center_deg"]):
        if np.isfinite(center).all():
            ax.plot(
                center_to_column(center, positions),
                row,
                marker=">",
                color="crimson",
                markersize=5,
                zorder=5,
                clip_on=False,
            )
    ax.set_yticks(range(n_days))
    ax.set_yticklabels(
        [f"{d}  (r = {r:.2f})" for d, r in zip(dates, example["reliability"], strict=True)],
        fontsize=TICK - 1,
    )
    ax.set_title(
        f"{plane} ROI {roi}: response by stimulus azimuth block (elevation sweeps "
        "within each block); triangle = daily RF center",
        fontsize=TICK,
        color=AREA_COLORS[area],
        loc="left",
        pad=14,
    )

    # daily RF maps
    fields = np.clip(example["rf_map"], 0.0, None)
    vmax = float(np.nanmax(fields)) if np.nanmax(fields) > 0 else 1e-9
    for column, date in enumerate(dates):
        fax = fig.add_subplot(grid[1, column])
        fax.imshow(
            fields[column].reshape(9, 9),
            origin="lower",
            cmap=FIELD_CMAP,
            vmin=0.0,
            vmax=vmax,
            extent=(-45, 45, -45, 45),
            interpolation="nearest",
        )
        center = example["center_deg"][column]
        if np.isfinite(center).all():
            fax.plot(
                center[0],
                center[1],
                marker=">",
                color="black",
                markersize=5,
                markeredgecolor="white",
                markeredgewidth=0.5,
            )
        fax.set_xticks([-40, 0, 40])
        fax.set_yticks([-40, 0, 40])
        fax.tick_params(labelsize=TICK - 2.5, length=1.5, pad=1)
        if column:
            fax.tick_params(labelleft=False)
        fax.set_title(
            f"{date[5:]}  ({int(round(center[0]))}, {int(round(center[1]))})°",
            fontsize=TICK - 2,
            pad=2,
        )
        if column == 0:
            fax.set_ylabel("RF map\nelevation (°)", fontsize=TICK - 1)

    # traces near the RF center
    means, sems = example["trace_mean"], example["trace_sem"]
    low = min(0.0, float(np.nanmin(means - 1.96 * sems)))
    high = float(np.nanmax(means + 1.96 * sems))
    pad = 0.05 * (high - low)
    peak_ticks = np.arange(0.0, high + 1e-6, 1.0 if high > 2.5 else 0.5)
    for column in range(n_days):
        tax = fig.add_subplot(grid[2, column])
        tax.axvspan(*STIM_SPAN_S, color="0.9", zorder=0)
        tax.axvline(0.0, color="0.5", lw=0.6, ls=":")
        tax.axhline(0.0, color="0.6", lw=0.5)
        tax.fill_between(
            t_grid,
            means[column] - 1.96 * sems[column],
            means[column] + 1.96 * sems[column],
            color=TRACE_COLOR,
            alpha=0.3,
            lw=0,
        )
        tax.plot(t_grid, means[column], color=TRACE_COLOR, lw=1.2)
        tax.set_ylim(low - pad, high + pad)
        tax.set_yticks(peak_ticks)
        tax.set_xticks([0.0, 0.5])
        tax.grid(axis="y", color="0.9", lw=0.5)
        tax.set_axisbelow(True)
        tax.tick_params(labelsize=TICK - 2.5, length=1.5, pad=1)
        tax.spines[["top", "right"]].set_visible(False)
        tax.set_title(f"n = {int(example['n_trials'][column])} trials", fontsize=TICK - 2, pad=2)
        if column:
            tax.tick_params(labelleft=False)
        else:
            tax.set_ylabel("near-center\nresponse (std dF/F)", fontsize=TICK - 1)
        if last and column == 0:
            tax.set_xlabel("time from onset (s)", fontsize=TICK - 1)


def build_figure(data: dict) -> plt.Figure:
    fig = plt.figure(figsize=(FIG_W, FIG_H))
    n_examples = len(data["examples"])
    # row 1 is an empty spacer that keeps the panel-A legends clear of panel B
    outer = GridSpec(
        2 + n_examples,
        1,
        figure=fig,
        height_ratios=[30, 5] + [31] * n_examples,
        left=0.105,
        right=0.985,
        top=0.965,
        bottom=0.035,
        hspace=0.3,
    )
    _draw_displacement(fig, outer[0], data)
    for index, example in enumerate(data["examples"]):
        _draw_example(
            fig, outer[2 + index], example, data, first=index == 0, last=index == n_examples - 1
        )
    _panel_letter(fig, 0.01, min(outer[0].get_position(fig).y1 + 0.035, 0.995), "A")
    _panel_letter(fig, 0.01, outer[2].get_position(fig).y1 + 0.02, "B")
    return fig


def _normalize_path_signed_zero(svg: str) -> str:
    """Replace signed zero (-0) in SVG path data so marker paths match across libm builds."""
    return re.sub(
        r' d="([^"]+)"',
        lambda m: ' d="' + re.sub(r"(?<=[ ,])-0(?=[ ,]|$)", "0", m.group(1)) + '"',
        svg,
    )


def write_mesoscope_rf_stability_svg(
    output: Path = OUTPUT_PATH, data_path: Path = DATA_PATH
) -> Path:
    """Render the static RF-stability figure from the committed intermediate."""
    data = load_rf_stability(data_path)
    with mpl.rc_context(RC_PARAMS):
        fig = build_figure(data)
        buffer = io.StringIO()
        fig.savefig(buffer, format="svg", dpi=200, metadata={"Date": None, "Creator": None})
        plt.close(fig)
    svg = canonical_svg_images(buffer.getvalue())
    svg = normalize_figure_svg(svg)
    svg = stable_svg_ids(svg, "mesoscope-rf")
    svg = _normalize_path_signed_zero(svg)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(svg, encoding="utf-8", newline="\n")
    return output
