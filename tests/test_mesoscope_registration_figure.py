"""Tests for the mesoscope registration figure and its committed intermediate."""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from pathlib import Path
from xml.etree import ElementTree

import h5py
import matplotlib as mpl
import numpy as np
import pytest
from matplotlib import pyplot as plt
from matplotlib.text import Text

from openscope_p3_publication.mesoscope_registration_figure import (
    AREAS,
    DATA_PATH,
    OUTPUT_PATH,
    PROVENANCE_PATH,
    RC_PARAMS,
    build_figure,
    depth_summary,
    load_registration,
    sha256,
    write_mesoscope_registration_svg,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
SVG_NS = "{http://www.w3.org/2000/svg}"


@pytest.fixture(scope="module")
def data() -> dict:
    return load_registration()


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
    assert provenance["generator"] == "scripts/extract_mesoscope_registration.py"
    assert provenance["pipeline"]["repository"].startswith("https://github.com/")
    assert all(
        {"path", "bytes", "sha256"} <= set(entry) for entry in provenance["results"]["inputs"]
    )


def test_checksum_mismatch_is_rejected(tmp_path: Path) -> None:
    corrupted = tmp_path / DATA_PATH.name
    corrupted.write_bytes(DATA_PATH.read_bytes() + b"\0")
    with pytest.raises(ValueError, match="SHA-256"):
        load_registration(corrupted)


def test_intermediate_schema(data: dict, provenance: dict) -> None:
    planes = list(data["footprints"])
    assert planes == [
        "VISp_0",
        "VISp_1",
        "VISp_2",
        "VISp_3",
        "VISl_4",
        "VISl_5",
        "VISl_6",
        "VISl_7",
    ]
    n_sessions = len(data["attrs"]["session_dates"])
    assert n_sessions == len(provenance["parameters"]["shared_sessions"]) == 8
    for plane in planes:
        entry = data["footprints"][plane]
        assert entry["image"].dtype == np.uint8 and entry["image"].ndim == 2
        assert len(entry["outlines"]) >= entry["attrs"]["n_accepted"] > 0
        assert all(poly.shape[1] == 2 for poly in entry["outlines"])
    with h5py.File(DATA_PATH, "r") as hf:
        accepted = {plane: int(hf["footprints"][plane].attrs["n_accepted"]) for plane in planes}
    assert sum(accepted.values()) == 686
    half = int(data["attrs"]["crop_half_px"])
    for area in AREAS:
        cells = data["tracked_cells"][area]
        assert len(cells) == 8
        for cell in cells:
            assert cell["crops"].shape == (n_sessions, 2 * half, 2 * half)
            assert cell["masks"].shape == cell["crops"].shape
            assert np.isnan(cell["p_same"][0]) and np.all(cell["p_same"][1:] > 0.5)
            assert cell["masks"][0].any()
    alignment = data["alignment"]
    assert set(alignment.columns) >= {
        "animal",
        "area",
        "plane",
        "depth_um",
        "ncc_aligned",
        "ncc_unaligned",
        "ncc_mismatched_plane",
        "n_sessions",
    }
    assert alignment["animal"].nunique() == 10
    assert len(alignment) == 80


def test_alignment_summary_values(data: dict) -> None:
    """Rigid alignment beats both references in every plane of every area."""
    rng = np.random.default_rng(0)
    for area in AREAS:
        aligned = depth_summary(data["alignment"], area, "ncc_aligned", rng)
        unaligned = depth_summary(data["alignment"], area, "ncc_unaligned", rng)
        mismatched = depth_summary(data["alignment"], area, "ncc_mismatched_plane", rng)
        assert list(aligned["plane"]) == list(unaligned["plane"]) == list(mismatched["plane"])
        assert (aligned["n_animals"] == 10).all()
        assert (aligned["mean"] > 0.8).all()
        assert (aligned["mean"] > unaligned["mean"] + 0.4).all()
        assert (unaligned["mean"] > mismatched["mean"]).all()
        assert (aligned["low"] <= aligned["mean"]).all() and (
            aligned["mean"] <= aligned["high"]
        ).all()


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
    assert letters == {"A", "B", "C"}
    gids = {axis.get_gid() for axis in rendered_figure.axes if axis.get_gid()}
    assert {f"footprints-{plane}" for plane in ("VISp_0", "VISl_7")} <= gids
    assert {"alignment-VISp", "alignment-VISl"} <= gids
    alignment = [
        axis for axis in rendered_figure.axes if (axis.get_gid() or "").startswith("alignment-")
    ]
    assert alignment[0].get_shared_y_axes().joined(alignment[0], alignment[1])


def test_svg_is_deterministic_and_normalized(tmp_path: Path) -> None:
    first = write_mesoscope_registration_svg(tmp_path / "first.svg")
    second = write_mesoscope_registration_svg(tmp_path / "second.svg")
    assert first.read_bytes() == second.read_bytes()
    assert first.read_bytes() == OUTPUT_PATH.read_bytes(), (
        f"{OUTPUT_PATH.name} is stale; run build-publication-figures"
    )
    root = ElementTree.fromstring(first.read_text(encoding="utf-8"))
    letters = [node for node in root.iter(f"{SVG_NS}text") if node.get("data-panel-letter")]
    assert sorted(node.get("data-panel-letter") for node in letters) == ["A", "B", "C"]
    assert all("Arial" in node.get("font-family", "") for node in root.iter(f"{SVG_NS}text"))
    svg_text = first.read_text(encoding="utf-8")
    assert not re.search(r'id="(?:p|m)[0-9a-f]{10}"', svg_text)
    assert not re.search(r' d="[^"]*(?<=[ ,])-0(?=[ ,"])', svg_text)
