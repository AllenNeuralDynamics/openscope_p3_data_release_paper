"""Tests for the mesoscope receptive-field stability figure and its intermediate."""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from pathlib import Path
from xml.etree import ElementTree

import matplotlib as mpl
import numpy as np
import pytest
from matplotlib import pyplot as plt
from matplotlib.text import Text

from openscope_p3_publication.mesoscope_rf_stability_figure import (
    AREAS,
    DATA_PATH,
    OUTPUT_PATH,
    PROVENANCE_PATH,
    RC_PARAMS,
    animal_bin_means,
    build_figure,
    load_rf_stability,
    sha256,
    write_mesoscope_rf_stability_svg,
)

SVG_NS = "{http://www.w3.org/2000/svg}"

# Across-animal mean squared displacement (deg²) and animal counts reported in the
# manuscript text for the first and last day bins under the permissive gate.
REPORTED = {
    "VISp": {"first": (10.1, 10), "last": (23.6, 8)},
    "VISl": {"first": (25.2, 9), "last": (63.0, 7)},
}


@pytest.fixture(scope="module")
def data() -> dict:
    return load_rf_stability()


@pytest.fixture(scope="module")
def provenance() -> dict:
    return json.loads(PROVENANCE_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def rendered_figure(data: dict) -> Iterator[plt.Figure]:
    with mpl.rc_context(RC_PARAMS):
        figure = build_figure(data)
        figure.canvas.draw()
        yield figure
        plt.close(figure)


def test_intermediate_matches_provenance(provenance: dict) -> None:
    assert provenance["output"]["sha256"] == sha256(DATA_PATH)
    assert provenance["output"]["bytes"] == DATA_PATH.stat().st_size
    assert DATA_PATH.stat().st_size < 10 * 1024 * 1024
    assert provenance["generator"] == "scripts/extract_mesoscope_rf_stability.py"
    assert provenance["pipeline"]["methods"].startswith("https://github.com/")
    assert all(
        {"path", "bytes", "sha256"} <= set(entry) for entry in provenance["results"]["inputs"]
    )


def test_checksum_mismatch_is_rejected(tmp_path: Path) -> None:
    corrupted = tmp_path / DATA_PATH.name
    corrupted.write_bytes(DATA_PATH.read_bytes() + b"\0")
    with pytest.raises(ValueError, match="SHA-256"):
        load_rf_stability(corrupted)


def test_gate_metadata(data: dict, provenance: dict) -> None:
    attrs = data["displacement_attrs"]
    assert attrs["gate"] == "permissive"
    assert 0.14 < attrs["gate_threshold"] < 0.16
    assert attrs["retained_fraction"] == pytest.approx(0.516, abs=0.005)
    assert attrs["retained_fraction"] == provenance["results"]["retained_fraction"]
    assert list(attrs["day_bin_edges"]) == [0, 3, 6, 9, 15, 40]
    pairs = data["pairs"]
    assert pairs["animal"].nunique() == 10
    assert set(pairs["area"]) == set(AREAS)
    assert (pairs["n_cells"] > 0).all()
    assert pairs["days_apart"].min() == 1
    # pairs beyond the last bin edge (40 d) are kept in the table but fall outside every bin
    assert (pairs["days_apart"] > 40).sum() < 0.01 * len(pairs)


def test_displacement_reproduces_reported_values(data: dict) -> None:
    per_animal = animal_bin_means(data["pairs"], list(data["displacement_attrs"]["day_bin_edges"]))
    for area, expected in REPORTED.items():
        sub = per_animal.loc[per_animal["area"].eq(area)]
        bins = sorted(sub["day_bin"].unique(), key=lambda interval: interval.left)
        for key, day_bin in (("first", bins[0]), ("last", bins[-1])):
            frame = sub.loc[sub["day_bin"] == day_bin]
            mean, n_animals = expected[key]
            assert frame["animal"].nunique() == n_animals
            assert frame["d2_cv"].mean() == pytest.approx(mean, abs=0.1)
        # cross-validated displacement sits below the within-day noise reference in every bin
        by_bin = sub.groupby("day_bin", observed=True)[["d2_cv", "floor2"]].mean()
        assert (by_bin["d2_cv"] < by_bin["floor2"]).all()


def test_example_cells(data: dict) -> None:
    attrs = data["example_attrs"]
    assert attrs["animal"] == "843000" and attrs["plane"] == "VISl_5"
    dates = list(attrs["dates"])
    assert len(dates) == 8 and dates == sorted(dates)
    assert data["positions_deg"].shape == (81, 2)
    assert [int(example["attrs"]["roi_id"]) for example in data["examples"]] == [24, 104, 134]
    n_t = len(data["t_grid_s"])
    for example in data["examples"]:
        assert example["position_means"].shape == (8, 81)
        assert example["rf_map"].shape == (8, 81)
        assert example["center_deg"].shape == (8, 2)
        assert np.isfinite(example["center_deg"]).all()
        assert np.abs(example["center_deg"]).max() <= 40
        assert example["trace_mean"].shape == example["trace_sem"].shape == (8, n_t)
        assert (example["n_trials"] > 0).all()
        assert (example["reliability"] > 0.3).all()


def test_layout_uses_bundled_font_metrics(rendered_figure: plt.Figure) -> None:
    assert all(
        text.get_fontproperties().get_name() == "DejaVu Sans"
        for text in rendered_figure.findobj(Text)
    )


def test_panels_are_lettered_and_grouped(rendered_figure: plt.Figure) -> None:
    letters = {
        text.get_text()
        for text in rendered_figure.texts
        if (text.get_gid() or "").startswith("panel-label-")
    }
    assert letters == {"A", "B"}
    gids = {axis.get_gid() for axis in rendered_figure.axes if axis.get_gid()}
    assert {"displacement-VISp", "displacement-VISl"} <= gids
    assert {f"example-raster-roi{roi:04d}" for roi in (24, 104, 134)} <= gids
    displacement = [
        axis for axis in rendered_figure.axes if (axis.get_gid() or "").startswith("displacement-")
    ]
    assert displacement[0].get_shared_y_axes().joined(displacement[0], displacement[1])


def test_svg_is_deterministic_and_normalized(tmp_path: Path) -> None:
    first = write_mesoscope_rf_stability_svg(tmp_path / "first.svg")
    second = write_mesoscope_rf_stability_svg(tmp_path / "second.svg")
    assert first.read_bytes() == second.read_bytes()
    assert first.read_bytes() == OUTPUT_PATH.read_bytes(), (
        f"{OUTPUT_PATH.name} is stale; run build-publication-figures"
    )
    root = ElementTree.fromstring(first.read_text(encoding="utf-8"))
    letters = [node for node in root.iter(f"{SVG_NS}text") if node.get("data-panel-letter")]
    assert sorted(node.get("data-panel-letter") for node in letters) == ["A", "B"]
    assert all("Arial" in node.get("font-family", "") for node in root.iter(f"{SVG_NS}text"))
    svg_text = first.read_text(encoding="utf-8")
    assert not re.search(r'id="(?:p|m)[0-9a-f]{10}"', svg_text)
    assert not re.search(r' d="[^"]*(?<=[ ,])-0(?=[ ,"])', svg_text)
