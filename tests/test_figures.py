import base64
import csv
import hashlib
import json
import math
import re
import runpy
import shutil
import statistics
import struct
import subprocess
import urllib.parse
from io import BytesIO, StringIO
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree

import pytest

from openscope_p3_publication.figures import (
    ANIMAL_RECORDS_PATH,
    ANIMAL_RECORDS_PROVENANCE_PATH,
    BEHAVIOR_EXCERPTS_PATH,
    BEHAVIOR_STATIC_FRAME_DIR,
    BEHAVIOR_STATIC_FRAME_PROVENANCE_PATH,
    BLOCKS,
    DATA_ACCESS_PATH,
    DATA_ACCESS_PROVENANCE_PATH,
    EYE_TRACKING_EXCERPTS_PATH,
    FIGURE_MONO_FONT,
    FIGURE_REFERENCE_WIDTH,
    FIGURE_SANS_FONT,
    FIGURE_TEXT_MARGIN,
    FIGURE_TYPE_SCALE,
    HARDWARE_DESCRIPTION_FONT_SIZE,
    NEURAL_EXCERPTS_PATH,
    NEURAL_LAYER_COLORS,
    NEURAL_MEDIA_DIR,
    NEURAL_SLAP2_PLANE_COLORS,
    NEURAL_STATIC_FRAME_DIR,
    NEURAL_STATIC_FRAME_PROVENANCE_PATH,
    NEUROPIXELS_TRAJECTORY_DATA_PATH,
    NEUROPIXELS_TRAJECTORY_PROVENANCE_PATH,
    OPTOTAGGING_HEATMAP_DATA_PATH,
    OPTOTAGGING_HEATMAP_PROVENANCE_PATH,
    OPTOTAGGING_HEATMAP_SOURCE_DIR,
    OPTOTAGGING_RESULTS_PATH,
    OPTOTAGGING_STATIC_SOURCE,
    OPTOTAGGING_STATIC_SUMMARY_PATH,
    REPO_ROOT,
    RUNNING_STATISTICS_PATH,
    SEGMENTATION_VIEWER_DATA_PATH,
    SEGMENTATION_VIEWER_OUTPUT,
    SEGMENTATION_VIEWER_PROVENANCE_PATH,
    SEGMENTATION_VIEWER_STATIC_OUTPUT,
    SEGMENTATION_VIEWER_STATIC_OUTPUTS,
    SESSION_RECORDS_PATH,
    SESSION_RECORDS_PROVENANCE_PATH,
    SESSION_TYPE_COLORS,
    SESSIONS,
    STIMULUS_EXCERPT_PROVENANCE_PATH,
    STIMULUS_SOURCES_PATH,
    UNIT_YIELD_DATA_PATH,
    UNIT_YIELD_PROVENANCE_PATH,
    ZEBRA_MOVIE_SOURCE,
    ZEBRA_POSTER_SOURCE,
    common_median_corrected_rgb,
    load_behavior_excerpts,
    load_data_access_table,
    load_experimental_design_sources,
    load_experimental_session_records,
    load_eye_tracking_excerpts,
    load_hardware_sources,
    load_neural_excerpts,
    load_neuropixels_trajectory_data,
    load_optotagging_heatmap_data,
    load_optotagging_static_summary,
    load_publication_table_data,
    load_running_statistics,
    load_segmentation_movies,
    load_segmentation_viewers,
    load_shared_stimulus_table_excerpts,
    load_slap2_acquisition_bands,
    load_slap2_raw_movies,
    load_stimulus_table_excerpts,
    load_unit_yield_data,
    session_table_modality,
    text_sha256_matches,
    total_duration_minutes,
    write_behavior_static_svg,
    write_behavior_viewer_html,
    write_context_controls_svg,
    write_data_explorer_html,
    write_eye_tracking_static_svg,
    write_eye_tracking_viewer_html,
    write_figure_1_panel_c_svg,
    write_hardware_figure_svg,
    write_hardware_supplement_svg,
    write_interactive_html,
    write_literature_comparison_html,
    write_merged_figure_1_svg,
    write_neural_static_svg,
    write_neural_viewer_html,
    write_neuropixels_implant_svg,
    write_neuropixels_trajectory_html,
    write_neuropixels_trajectory_svg,
    write_optotagging_heatmap_html,
    write_optotagging_heatmap_svg,
    write_optotagging_static_source,
    write_segmentation_viewer_html,
    write_segmentation_viewer_static_svg,
    write_segmentation_viewer_svg,
    write_segmentation_viewers,
    write_session_inventory_svg,
    write_svg_output,
    write_unit_yield_html,
    write_unit_yield_svg,
)

try:
    import numpy as np
    import pandas as pd
    from PIL import Image

    from openscope_p3_publication.optotagging import (
        CONDITIONS,
        SessionAnalysis,
        SessionSkipped,
        _unit_anatomy_acronyms,
        allen_major_parent_acronyms,
        baseline_zscore,
        build_session_numeric_atlas,
        compute_psth,
        compute_response_metrics,
        expand_pulse_times,
        heatmap_response_scores,
        laser_on_mask,
        mean_firing_rate_during_pulses,
        order_heatmap_rows,
        quantize_zscores,
        strongest_first_indices,
        validate_nwb,
        write_results,
    )
except ModuleNotFoundError:
    HAS_OPTOTAGGING_ANALYSIS_DEPS = False
else:
    HAS_OPTOTAGGING_ANALYSIS_DEPS = True

requires_optotagging_analysis_deps = pytest.mark.skipif(
    not HAS_OPTOTAGGING_ANALYSIS_DEPS,
    reason="Optotagging analysis dependencies are installed ad hoc by the extractor.",
)


def assert_modality_title_scale(svg: str, expected_count: int = 3) -> None:
    canvas_width = float(re.search(r'<svg[^>]+width="([^"]+)"', svg).group(1))
    font_sizes = [
        float(size)
        for size in re.findall(
            r'<text class="[^"]*modality-title[^"]*"[^>]*font-size="([^"]+)"',
            svg,
        )
    ]
    expected_size = canvas_width / FIGURE_REFERENCE_WIDTH * FIGURE_TYPE_SCALE["modality"]
    assert len(font_sizes) == expected_count
    assert font_sizes == pytest.approx([expected_size] * expected_count, abs=0.01)


def test_svg_output_uses_lf_line_endings(tmp_path: Path) -> None:
    output = tmp_path / "output.svg"
    write_svg_output(
        output,
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="800">',
            f'<text font-family="{FIGURE_SANS_FONT}" font-size="12">Test</text>',
            "</svg>",
        ],
    )

    assert output.read_bytes().endswith(b"</svg>\n")
    assert b"\r\n" not in output.read_bytes()


def test_experimental_design_data() -> None:
    assert FIGURE_SANS_FONT == "Arial, sans-serif"
    assert FIGURE_MONO_FONT == "Arial, sans-serif"
    assert FIGURE_REFERENCE_WIDTH == 1200
    assert FIGURE_TEXT_MARGIN == 8
    assert HARDWARE_DESCRIPTION_FONT_SIZE == 12
    assert FIGURE_TYPE_SCALE == {
        "panel": 34,
        "title": 28,
        "heading": 24,
        "modality": 20,
        "label": 15,
        "small": 12,
    }
    assert len(SESSIONS) == 4
    assert len(BLOCKS) == 8
    assert total_duration_minutes() == pytest.approx(71.3)
    assert SESSION_TYPE_COLORS == {
        "sensorimotor": "#283185",
        "standard": "#22BCAD",
        "sequence": "#B16027",
        "duration": "#CCAF2D",
    }
    assert {session.name: session.color for session in SESSIONS} == {
        "Standard oddball": "#22BCAD",
        "Sensorimotor mismatch": "#283185",
        "Sequence mismatch": "#B16027",
        "Duration mismatch": "#CCAF2D",
    }


def test_interactive_figures_share_readable_typography() -> None:
    source_dir = REPO_ROOT / "figure_sources" / "javascript"
    typography = (source_dir / "figure-typography.css").read_text(encoding="utf-8")
    assert "--figure-type-panel-title: 1.25rem" in typography
    assert "--figure-type-section-title: 1rem" in typography
    assert "--figure-type-body: 0.875rem" in typography
    assert "--figure-type-control: 0.8125rem" in typography
    assert "--figure-type-metadata: 0.75rem" in typography
    assert "--figure-type-axis: 0.75rem" in typography

    stylesheets = sorted(source_dir.glob("*.css"))
    panel_stylesheets = [
        path for path in stylesheets if path.name != "figure-typography.css"
    ]
    for path in panel_stylesheets:
        content = path.read_text(encoding="utf-8")
        for value, unit in re.findall(r"font-size:\s*([0-9.]+)(px|rem)", content):
            pixels = float(value) * (16 if unit == "rem" else 1)
            assert pixels >= 12, (path.name, pixels)

    javascript = (source_dir / "segmentation-viewer.js").read_text(encoding="utf-8")
    assert all(int(size) >= 12 for size in re.findall(r"\bsize:\s*(\d+)", javascript))

    for path in sorted((REPO_ROOT / "interactive").glob("*.html")):
        assert "--figure-type-metadata: 0.75rem" in path.read_text(encoding="utf-8")

    for path in sorted((REPO_ROOT / "images" / "figures" / "generated").glob("*.svg")):
        svg = path.read_text(encoding="utf-8")
        width_match = re.search(r'<svg[^>]+width="([0-9.]+)"', svg)
        if width_match is None:
            continue
        root = ElementTree.fromstring(svg)

        def text_sizes(
            node: ElementTree.Element, scale: float = 1, *, outermost: bool = False,
        ) -> list[float]:
            if not outermost and node.tag == "{http://www.w3.org/2000/svg}svg":
                # Inline panels retain their own viewBox coordinate units.
                _, _, width, height = map(float, node.get("viewBox").split())
                scale *= min(float(node.get("width")) / width, float(node.get("height")) / height)
            sizes = []
            size = node.get("font-size", "")
            if re.fullmatch(r"[0-9.]+", size):
                sizes.append(float(size) * scale)
            for child in node:
                sizes.extend(text_sizes(child, scale))
            return sizes

        sizes = text_sizes(root, outermost=True)
        if not sizes:
            continue
        if path.name in {"figure-01-overview.svg", "raw-neural-recordings.svg"}:
            minimum = min(sizes)
        else:
            minimum = (
                min(sizes)
                * FIGURE_REFERENCE_WIDTH
                / float(width_match.group(1))
            )
        assert minimum >= FIGURE_TYPE_SCALE["small"], (path.name, minimum)


def test_session_type_colors_are_consistent_across_figure_surfaces() -> None:
    context_surfaces = (
        REPO_ROOT / "figure_sources/data/experimental-design-sessions.csv",
        REPO_ROOT / "figure_sources/javascript/behavior-viewer.css",
        REPO_ROOT / "figure_sources/javascript/behavior-viewer.js",
        REPO_ROOT / "interactive/behavior-viewer.html",
        REPO_ROOT / "interactive/experimental-design.html",
        REPO_ROOT / "images/figures/generated/figure-02-context-controls.svg",
        REPO_ROOT / "images/figures/generated/figure-01-panel-c-cohorts.svg",
        REPO_ROOT / "images/figures/generated/session-inventory.svg",
        REPO_ROOT / "images/figures/generated/synchronized-behavior.svg",
    )
    legacy_colors = ("#008F80", "#3157B7", "#C65D13", "#A47C00")
    combined = "\n".join(path.read_text(encoding="utf-8") for path in context_surfaces)
    assert not any(color.lower() in combined.lower() for color in legacy_colors)
    assert all(color.lower() in combined.lower() for color in SESSION_TYPE_COLORS.values())


def test_unit_yield_calculation_uses_calendar_days_and_day_one_baseline(
    tmp_path: Path,
) -> None:
    data_path = tmp_path / "unit-yield.csv"
    data_path.write_text(
        "dandiset_id,asset_id,asset_path,session_id,mouse_id,date,total_unit_count,"
        "qc_unit_count,probe_count,probe_names\n"
        "001637,a,path-a,101_2026-01-01_10-00-00,101,2026-01-01,120,100,2,ProbeA;ProbeB\n"
        "001637,b,path-b,101_2026-01-03_10-00-00,101,2026-01-03,96,80,2,ProbeA;ProbeB\n"
        "001637,c,path-c,202_2026-02-01_10-00-00,202,2026-02-01,180,150,3,ProbeA;ProbeB;ProbeC\n",
        encoding="utf-8",
    )
    provenance_path = data_path.with_suffix(".provenance.json")
    provenance_path.write_text(
        json.dumps(
            {
                "dandiset_id": "001637",
                "rows": 3,
                "source_url": "https://dandiarchive.org/dandiset/001637/draft",
                "vendored_sha256": hashlib.sha256(data_path.read_bytes()).hexdigest(),
            }
        ),
        encoding="utf-8",
    )

    payload = load_unit_yield_data(data_path, provenance_path)

    assert [record["day"] for record in payload["records"]] == [1, 3, 1]
    assert [record["percentOfDay1"] for record in payload["records"]] == [100, 80, 100]
    assert payload["summary"] == [
        {
            "day": 1,
            "meanPercent": 100,
            "meanUnitsPerProbe": 50,
            "sessionCount": 2,
        },
        {
            "day": 3,
            "meanPercent": 80,
            "meanUnitsPerProbe": 40,
            "sessionCount": 1,
        },
    ]


def test_unit_yield_snapshot_is_source_backed() -> None:
    payload = load_unit_yield_data()
    provenance = json.loads(UNIT_YIELD_PROVENANCE_PATH.read_text(encoding="utf-8"))

    assert hashlib.sha256(UNIT_YIELD_DATA_PATH.read_bytes()).hexdigest() == (
        provenance["vendored_sha256"]
    )
    assert provenance["rows"] == 60
    assert provenance["subjects"] == 16
    assert len(provenance["skipped_assets"]) == 2
    assert {row["reason"] for row in provenance["skipped_assets"]} == {
        "missing-units-table"
    }
    assert len(payload["records"]) == 60
    assert {record["probeCount"] for record in payload["records"]} == {5, 6}
    assert [row["sessionCount"] for row in payload["summary"]] == [16, 15, 15, 14]
    assert payload["summary"][-1]["meanPercent"] == pytest.approx(80.9230526465)


def test_unit_yield_outputs_are_deterministic_and_inspectable(tmp_path: Path) -> None:
    html_path = write_unit_yield_html(tmp_path / "unit-yield.html")
    svg_path = write_unit_yield_svg(tmp_path / "unit-yield.svg")
    html = html_path.read_text(encoding="utf-8")
    svg = svg_path.read_text(encoding="utf-8")

    assert 'id="unit-yield-chart" viewBox="0 0 960 410"' in html
    assert "const mouseNeutral = \"#9AA29F\"" in html
    assert "const selectedMouse = \"#087F8C\"" in html
    assert 'state.metric === "percent" ? 140' in html
    assert "min-width: 620px;" in html
    assert "@media (max-width: 560px)" in html
    assert 'id="mouse-select"' in html
    assert '<details class="data-disclosure" id="session-data">' in html
    assert '<details class="data-disclosure" id="session-data" open>' not in html
    assert 'id="session-table-body"' in html
    assert 'id="session-row-count">60 rows' in html
    assert "QC units / probe" in html
    assert "Download visible session data as CSV" in html
    assert 'class="viewer-header"' not in html
    assert "DANDI source" not in html
    assert '"sessionCount":14' in html
    assert 'document.querySelector("body > main")' in html
    assert "__UNIT_YIELD_" not in html
    assert "__EMBED_AUTO_HEIGHT_JS__" not in html
    assert 'role="img"' in svg
    assert "QC-passing Neuropixels unit yield" in svg
    assert "Day 4" in svg
    assert ">140</text>" in svg
    assert 'stroke="#9AA29F"' in svg
    assert 'stroke="#E2E5E4"' not in svg

    write_unit_yield_html(html_path)
    write_unit_yield_svg(svg_path)
    assert html_path.read_text(encoding="utf-8") == html
    assert svg_path.read_text(encoding="utf-8") == svg


@requires_optotagging_analysis_deps
def test_expand_optotagging_pulse_times_uses_duration_and_frequency() -> None:
    pulses = expand_pulse_times(
        np.array([1.0, 3.0]),
        np.array([1.0, 0.5]),
        frequency_hz=5.0,
    )

    assert pulses == pytest.approx([1.0, 1.2, 1.4, 1.6, 1.8, 3.0, 3.2])


@requires_optotagging_analysis_deps
def test_optotagging_psth_returns_event_averaged_rate() -> None:
    centers, rates = compute_psth(
        np.array([0.001, 1.001]),
        np.array([0.0, 1.0]),
        window=(0.0, 0.004),
        bin_seconds=0.001,
    )

    assert centers == pytest.approx([0.0005, 0.0015, 0.0025, 0.0035])
    assert rates == pytest.approx([0.0, 1000.0, 0.0, 0.0])


@requires_optotagging_analysis_deps
def test_optotagging_response_metrics_match_paired_pre_post_counts() -> None:
    condition = CONDITIONS[1]
    metrics = compute_response_metrics(
        np.array([-0.005, 0.004, 0.006, 0.995, 1.004, 1.006]),
        np.array([0.0, 1.0]),
        condition,
    )

    assert metrics["pre_mean"] == pytest.approx(100.0)
    assert metrics["post_mean"] == pytest.approx(200.0)
    assert metrics["modulation_index"] == pytest.approx(1 / 3)
    assert 0.0 <= metrics["p_value"] <= 1.0


@requires_optotagging_analysis_deps
def test_optotagging_response_metrics_can_skip_unused_wilcoxon() -> None:
    metrics = compute_response_metrics(
        np.array([-0.005, 0.004, 0.006]),
        np.array([0.0]),
        CONDITIONS[1],
        compute_p_value=False,
    )

    assert metrics["pre_mean"] == pytest.approx(100.0)
    assert metrics["post_mean"] == pytest.approx(200.0)
    assert metrics["modulation_index"] == pytest.approx(1 / 3)
    assert np.isnan(metrics["p_value"])


@requires_optotagging_analysis_deps
def test_optotagging_heatmap_normalization_and_modulation_ordering() -> None:
    time_seconds = np.array([-0.002, -0.001, 0.001, 0.002])
    psths = np.array(
        [
            [0.0, 2.0, 5.0, 5.0],
            [0.0, 2.0, 2.0, 2.0],
        ]
    )

    zscored = baseline_zscore(psths, time_seconds)
    order = order_heatmap_rows(np.array([0.8, -0.2, np.nan, 0.8]))

    assert zscored[0] == pytest.approx([-1.0, 1.0, 4.0, 4.0])
    assert order.tolist() == [2, 1, 0, 3]


@requires_optotagging_analysis_deps
def test_optotagging_mean_firing_rate_during_exact_laser_pulses() -> None:
    rate = mean_firing_rate_during_pulses(
        spike_times=np.array(
            [
                0.001,
                0.009,
                0.015,
                0.201,
                0.209,
                0.215,
                0.401,
                0.409,
                0.415,
            ]
        ),
        pulse_times=np.array([0.0, 0.2, 0.4]),
        pulse_width_seconds=0.010,
    )

    assert rate == pytest.approx(200.0)


@requires_optotagging_analysis_deps
def test_optotagging_heatmap_ordering_uses_in_pulse_baseline_z() -> None:
    time_seconds = np.array([-0.0025, -0.0015, -0.0005, 0.0005, 0.0015, 0.2005, 0.2015])
    psths = np.array(
        [
            [0.0, 2.0, 0.0, 9.0, 1.0, 9.0, 1.0],
            [0.0, 2.0, 0.0, 1.0, 9.0, 1.0, 9.0],
            [1.0, 1.0, 1.0, 9.0, 9.0, 9.0, 9.0],
        ]
    )
    analysis = type(
        "Analysis",
        (),
        {
            "psths": {CONDITIONS[1].table_name: psths},
            "time_seconds": time_seconds,
            "trial_counts": {CONDITIONS[1].table_name: 2},
            "pulse_counts": {CONDITIONS[1].table_name: 4},
        },
    )()

    scores, label = heatmap_response_scores(analysis, CONDITIONS[1])

    assert label == "mean baseline z during laser pulses"
    assert scores[0] == pytest.approx(scores[1])
    assert np.isnan(scores[2])
    assert laser_on_mask(time_seconds, CONDITIONS[1], 2).tolist() == [
        False, False, False, True, True, True, True,
    ]
    assert strongest_first_indices(scores).tolist() == [0, 1, 2]


@requires_optotagging_analysis_deps
def test_optotagging_strongest_first_order_is_stable_and_puts_nan_last() -> None:
    order = strongest_first_indices(np.array([2.0, np.nan, 4.0, 4.0, -1.0]))

    assert order.tolist() == [2, 3, 0, 4, 1]


@requires_optotagging_analysis_deps
def test_optotagging_allen_major_parent_mapping_uses_hierarchy() -> None:
    class Regions:
        def acronym2id(self, acronym):
            return {"VISp": np.array([1]), "CP": np.array([2]), "unknown": np.array([])}[
                acronym
            ]

        def ancestors(self, region_id):
            values = {
                1: np.array(["root", "CH", "CTX", "Isocortex", "VISp"]),
                2: np.array(["root", "CH", "CNU", "STR", "STRd", "CP"]),
            }
            return type("Ancestors", (), {"acronym": values[region_id]})()

    parents = allen_major_parent_acronyms(
        ["VISp", "CP", "unknown"],
        brain_regions=Regions(),
    )

    assert parents.tolist() == ["Isocortex", "STR", "Other"]


@requires_optotagging_analysis_deps
def test_optotagging_unit_anatomy_uses_ragged_electrode_references() -> None:
    nwb = {
        "units": {
            "id": np.array([1, 2]),
            "electrodes": np.array([4, 2, 3]),
            "electrodes_index": np.array([2, 3]),
            "extremum_channel_index": np.array([1, 0]),
        },
        "general/extracellular_ephys/electrodes": {
            "location": np.array(["A", "B", "VISp", "CP", "TH"]),
        },
    }

    assert _unit_anatomy_acronyms(nwb).tolist() == ["VISp", "CP"]


@requires_optotagging_analysis_deps
def test_optotagging_unit_anatomy_uses_probe_local_extremum_indices() -> None:
    nwb = {
        "units": {
            "id": np.array([1, 2]),
            "device_name": np.array(["ProbeA", "ProbeB"]),
            "extremum_channel_index": np.array([1, 0]),
        },
        "general/extracellular_ephys/electrodes": {
            "group_name": np.array(["ProbeA", "ProbeB", "ProbeA"]),
            "location": np.array(["VISp", "TH", "CP"]),
        },
    }

    assert _unit_anatomy_acronyms(nwb).tolist() == ["CP", "TH"]


@requires_optotagging_analysis_deps
def test_optotagging_unit_anatomy_is_optional_for_legacy_nwbs() -> None:
    nwb = {"units": {"id": np.array([1, 2])}}

    assert _unit_anatomy_acronyms(nwb).tolist() == ["Other", "Other"]


@requires_optotagging_analysis_deps
def test_optotagging_numeric_atlas_retains_rows_and_laser_orders() -> None:
    time_seconds = np.linspace(-0.5, 1.2, 10, endpoint=False)
    psths = np.array(
        [
            np.linspace(0, 9, 10),
            np.linspace(9, 0, 10),
            np.ones(10),
        ]
    )
    analysis = SessionAnalysis(
        session_id="ecephys_test",
        asset_id="asset",
        asset_path="session.nwb",
        metrics=pd.DataFrame({"unit_id": ["a", "b", "c"]}),
        psths={condition.table_name: psths for condition in CONDITIONS},
        pulse_firing_rates={
            condition.table_name: np.array([2.0, 5.0, np.nan])
            for condition in CONDITIONS
        },
        time_seconds=time_seconds,
        trial_counts={condition.table_name: 1 for condition in CONDITIONS},
        pulse_counts={condition.table_name: 1 for condition in CONDITIONS},
        unit_count=3,
        major_parent_acronyms=np.array(["TH", "Isocortex", "TH"]),
    )

    metadata, image = build_session_numeric_atlas(analysis)

    assert image.startswith(b"\x89PNG\r\n\x1a\n")
    with Image.open(BytesIO(image)) as atlas_image:
        assert atlas_image.mode == "L"
        assert atlas_image.size == (10, 9)
    assert metadata["parent_areas"] == ["Isocortex", "TH"]
    assert metadata["parent_codes"] == [1, 0, 1]
    assert metadata["strongest_first_unit_indices"][
        "raised_cosine_presentations"
    ] == [0, 1, 2]
    assert metadata["time_bin_count"] == 10
    assert metadata["quantization"]["dtype"] == "int8"
    assert metadata["quantization"]["scale"] == pytest.approx(127 / 8)


@requires_optotagging_analysis_deps
def test_optotagging_atlas_quantization_reserves_nan_sentinel() -> None:
    quantized = quantize_zscores(
        np.array([-9.0, -8.0, -4.0, 0.0, 4.0, 8.0, 9.0, np.nan])
    )

    assert quantized.dtype == np.int8
    assert quantized.tolist() == [-127, -127, -64, 0, 64, 127, 127, -128]


@requires_optotagging_analysis_deps
def test_optotagging_validate_nwb_reports_missing_conditions() -> None:
    with pytest.raises(SessionSkipped, match="missing optotagging tables"):
        validate_nwb({"intervals": {}, "units": {}})


@requires_optotagging_analysis_deps
def test_optotagging_write_results_round_trips_parquet(tmp_path: Path) -> None:
    pytest.importorskip("pyarrow")
    metric_columns = {
        "asset_id": ["asset-1"],
        "asset_path": ["sub-1/session.nwb"],
        "session_id": ["ecephys_1"],
        "unit_id": ["unit-1"],
    }
    for condition in CONDITIONS:
        for metric in ("pre_mean", "post_mean", "modulation_index", "p_value"):
            metric_columns[f"{condition.table_name}__{metric}"] = [0.25]
    metrics = pd.DataFrame(metric_columns)
    assets = [
        {
            "asset_id": "asset-1",
            "asset_path": "sub-1/session.nwb",
            "modified": "2026-01-01T00:00:00+00:00",
            "size": 123,
        }
    ]

    parquet_path, provenance_path = write_results(
        metrics,
        assets=assets,
        skipped=[],
        failed=[],
        output_dir=tmp_path,
    )

    pd.testing.assert_frame_equal(pd.read_parquet(parquet_path), metrics)
    provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
    assert provenance["rows"] == 1
    assert provenance["sessions"] == 1
    assert len(provenance["output_sha256"]) == 64


def test_optotagging_results_snapshot_is_source_backed() -> None:
    data_path = REPO_ROOT / "figure_sources/data/optotagging-results.parquet"
    provenance = json.loads(
        data_path.with_suffix(".provenance.json").read_text(encoding="utf-8")
    )

    assert hashlib.sha256(data_path.read_bytes()).hexdigest() == provenance["output_sha256"]
    assert provenance["output_path"] == data_path.relative_to(REPO_ROOT).as_posix()
    assert provenance["rows"] == 133357
    assert provenance["sessions"] == 60
    assert provenance["dandiset_id"] == "001637"
    assert provenance["dandiset_version"] == "draft"
    assert provenance["retrieved_date"] == "2026-10-09"
    assert provenance["unit_filter"] == "decoder_label != 'noise'"
    assert provenance["failed_sessions"] == []
    assert len(provenance["asset_manifest"]) == 60
    assert len({asset["asset_id"] for asset in provenance["asset_manifest"]}) == 60
    assert len(provenance["skipped_sessions"]) == 0

    readme = (REPO_ROOT / "figure_sources/data/README.md").read_text(encoding="utf-8")
    assert "optotagging_analysis.py" not in readme
    assert "python scripts/extract_optotagging_results.py" in readme
    assert (REPO_ROOT / "scripts/extract_optotagging_results.py").is_file()


@requires_optotagging_analysis_deps
def test_optotagging_results_table_matches_provenance() -> None:
    pytest.importorskip("pyarrow")
    data_path = REPO_ROOT / "figure_sources/data/optotagging-results.parquet"
    provenance = json.loads(
        data_path.with_suffix(".provenance.json").read_text(encoding="utf-8")
    )
    results = pd.read_parquet(data_path)
    metric_names = ("pre_mean", "post_mean", "modulation_index", "p_value")
    identifier_columns = ["asset_id", "asset_path", "session_id", "unit_id"]
    expected_columns = set(identifier_columns) | {
        f"{condition.table_name}__{metric}"
        for condition in CONDITIONS
        for metric in metric_names
    }

    assert set(results.columns) == expected_columns
    assert not results[identifier_columns].isna().any().any()
    assert len(results) == provenance["rows"]
    assert results["session_id"].nunique() == provenance["sessions"]
    assert not results.duplicated(["session_id", "unit_id"]).any()
    pd.testing.assert_frame_equal(
        results,
        results.sort_values(["session_id", "unit_id"], kind="stable").reset_index(drop=True),
    )

    manifest_assets = {
        (asset["asset_id"], asset["asset_path"]) for asset in provenance["asset_manifest"]
    }
    observed_assets = set(results[["asset_id", "asset_path"]].itertuples(index=False, name=None))
    assert observed_assets <= manifest_assets
    assert len(observed_assets) == provenance["sessions"]
    assert {asset_path for _, asset_path in manifest_assets - observed_assets} == {
        session["asset_path"] for session in provenance["skipped_sessions"]
    }
    assert provenance["conditions"] == [
        {
            "table_name": condition.table_name,
            "pulse_frequency_hz": condition.pulse_frequency_hz,
            "count_window_seconds": condition.count_window_seconds,
            "post_delay_seconds": condition.post_delay_seconds,
        }
        for condition in CONDITIONS
    ]

    for condition in CONDITIONS:
        for metric in metric_names:
            values = results[f"{condition.table_name}__{metric}"].dropna().to_numpy()
            assert np.isfinite(values).all()
            if metric == "modulation_index":
                assert ((values >= -1) & (values <= 1)).all()
            elif metric == "p_value":
                assert ((values >= 0) & (values <= 1)).all()
            else:
                assert (values >= 0).all()


@requires_optotagging_analysis_deps
def test_optotagging_results_extractor_records_supported_and_skipped_sessions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pytest.importorskip("pyarrow")
    extract_results = runpy.run_path(
        str(REPO_ROOT / "scripts/extract_optotagging_results.py")
    )["extract_results"]
    assets = [
        {"asset_id": "asset-2", "asset_path": "sub-2/session.nwb"},
        {"asset_id": "asset-1", "asset_path": "sub-1/session.nwb"},
        {"asset_id": "asset-skipped", "asset_path": "sub-3/schema.nwb"},
    ]
    analyzed_assets = []

    def analyze_test_asset(asset: dict[str, str]) -> SimpleNamespace:
        analyzed_assets.append(asset)
        if asset["asset_id"] == "asset-skipped":
            raise SessionSkipped("missing intervals group")
        return SimpleNamespace(
            metrics=pd.DataFrame([{**asset, "session_id": asset["asset_id"], "unit_id": 1}])
        )

    monkeypatch.setitem(extract_results.__globals__, "discover_session_assets", lambda: assets)
    monkeypatch.setitem(extract_results.__globals__, "analyze_asset", analyze_test_asset)
    parquet_path, provenance_path = extract_results(tmp_path)

    assert analyzed_assets == assets
    assert pd.read_parquet(parquet_path)["session_id"].tolist() == ["asset-1", "asset-2"]
    provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
    assert provenance["rows"] == 2
    assert provenance["sessions"] == 2
    assert provenance["skipped_sessions"] == [
        {"asset_path": "sub-3/schema.nwb", "reason": "missing intervals group"}
    ]
    assert provenance["failed_sessions"] == []
    assert len(provenance["asset_manifest"]) == len(assets)


@requires_optotagging_analysis_deps
@pytest.mark.parametrize("failure", ["empty_inventory", "all_skipped", "unexpected_error"])
def test_optotagging_results_extractor_preserves_outputs_on_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failure: str
) -> None:
    extract_results = runpy.run_path(
        str(REPO_ROOT / "scripts/extract_optotagging_results.py")
    )["extract_results"]
    parquet_path = tmp_path / "optotagging-results.parquet"
    provenance_path = tmp_path / "optotagging-results.provenance.json"
    parquet_path.write_bytes(b"previous results")
    provenance_path.write_text("previous provenance", encoding="utf-8")
    assets = [] if failure == "empty_inventory" else [
        {"asset_path": "complete.nwb"}, {"asset_path": "unavailable.nwb"}
    ]

    def analyze_test_asset(asset: dict[str, str]) -> SimpleNamespace:
        if failure == "all_skipped":
            raise SessionSkipped("missing intervals group")
        if asset["asset_path"] == "complete.nwb":
            return SimpleNamespace(metrics=pd.DataFrame({"unit_id": [1]}))
        raise OSError("NWB unavailable")

    monkeypatch.setitem(extract_results.__globals__, "discover_session_assets", lambda: assets)
    monkeypatch.setitem(extract_results.__globals__, "analyze_asset", analyze_test_asset)
    with pytest.raises(OSError if failure == "unexpected_error" else RuntimeError):
        extract_results(tmp_path)

    assert parquet_path.read_bytes() == b"previous results"
    assert provenance_path.read_text(encoding="utf-8") == "previous provenance"


def test_optotagging_snapshot_is_source_backed(tmp_path: Path) -> None:
    payload = load_optotagging_heatmap_data()
    provenance = json.loads(
        OPTOTAGGING_HEATMAP_PROVENANCE_PATH.read_text(encoding="utf-8")
    )

    assert text_sha256_matches(
        OPTOTAGGING_HEATMAP_DATA_PATH,
        provenance["manifest_sha256"],
    )
    assert payload["session_count"] == 3
    assert payload["version"] == 2
    assert payload["total_unit_count"] == sum(
        session["unit_count"] for session in payload["sessions"]
    )
    assert payload["default_session_id"] == "ecephys_830851_2026-03-19_10-49-11"
    assert (
        payload["static_example_session_id"]
        == "ecephys_830851_2026-03-19_10-49-11"
    )
    assert len(payload["sessions"]) == 3
    assert payload["selection"] == {
        "strategy": "fixed_example_sessions",
        "source_session_count": 60,
        "sessions": [
            "ecephys_830851_2026-03-19_10-49-11",
            "ecephys_832691_2026-03-24_10-04-30",
            "ecephys_848390_2026-05-06_09-54-56",
        ],
        "yield_summary": "figure_sources/data/optotagging-static-summary.json",
    }
    assert provenance["failed_assets"] == []
    assert provenance["skipped_assets"] == []
    assert provenance["source_session_count"] == 60
    assert len(provenance["asset_manifest"]) == 60
    assert all(
        asset["digest"]["dandi:sha2-256"]
        for asset in provenance["asset_manifest"]
    )
    assert {
        path.name for path in OPTOTAGGING_HEATMAP_SOURCE_DIR.glob("*.atlas.json")
    } == {session["atlas_file"] for session in payload["sessions"]}
    assert {
        path.name for path in OPTOTAGGING_HEATMAP_SOURCE_DIR.glob("*.atlas.png")
    } == {session["numeric_png_file"] for session in payload["sessions"]}
    assert {path.name for path in OPTOTAGGING_HEATMAP_SOURCE_DIR.glob("*.webp")} == {
        session["image_file"]
        for session in payload["sessions"]
        if "image_file" in session
    }
    interactive_html = (
        REPO_ROOT / "interactive" / "optotagging-heatmaps.html"
    ).read_text(encoding="utf-8")
    assert "globalThis.OPTOTAGGING_ATLASES" in interactive_html
    assert interactive_html.count("data:image/png;base64,") == 3
    assert {
        path.name
        for path in (REPO_ROOT / "interactive" / "media" / "optotagging").iterdir()
    } == {"optotagging-heatmaps.svg", "supplementary-cell-type-validation.svg"}
    assert "media/optotagging/supplementary-cell-type-validation.svg" in interactive_html
    summary = load_optotagging_static_summary()
    assert summary["source"] == OPTOTAGGING_RESULTS_PATH.relative_to(REPO_ROOT).as_posix()
    assert summary["source_sha256"] == hashlib.sha256(
        OPTOTAGGING_RESULTS_PATH.read_bytes()
    ).hexdigest()
    assert summary["version"] == 3
    assert summary["rule"] == {
        "condition": "5 hz pulse train_presentations",
        "p_value_lt": 0.05,
        "modulation_index_gt": 0.1,
    }
    assert summary["source_session_count"] == 60
    assert summary["overall"]["sampled_session_count"] == 60
    assert summary["overall"]["mean"] == pytest.approx(100.116667)
    assert summary["unregistered"]["sessions"] == []
    regional_sessions = 60 - len(summary["unregistered"]["sessions"])
    assert all(
        record["sampled_session_count"] <= regional_sessions
        for record in summary["major_parent"] + summary["structures"]
    )
    assert [record["label"] for record in summary["major_parent"][:2]] == ["Isocortex", "HPF"]
    assert [
        (pick["session_id"], pick["tagged_units"], pick["rank"], pick["percentile"])
        for pick in summary["representative_sessions"]
    ] == [
        ("ecephys_830851_2026-03-19_10-49-11", 85, 20, 35.0),
        ("ecephys_848390_2026-05-06_09-54-56", 135, 49, 83.3),
        ("ecephys_832691_2026-03-24_10-04-30", 137, 52, 86.7),
    ]
    assert set(payload["selection"]["sessions"]) == {
        pick["session_id"] for pick in summary["representative_sessions"]
    }
    assert OPTOTAGGING_STATIC_SUMMARY_PATH.is_file()
    static_svg = OPTOTAGGING_STATIC_SOURCE.read_text(encoding="utf-8")
    assert 'width="1200" height="960"' in static_svg
    assert 'role="img" aria-labelledby="title description"' in static_svg
    assert "Optotagging response and yield summary" in static_svg
    assert "Laser-aligned 5 Hz response" not in static_svg
    assert "Overall yield" not in static_svg
    assert "Major parent area" in static_svg
    assert "Structure acronym" in static_svg
    expected_structures = sorted(
        summary["structures"],
        key=lambda record: (-record["mean"], record["label"]),
    )[:18]
    assert all(f'>{record["label"]}</text>' in static_svg for record in expected_structures)
    assert static_svg.count('height="8"') == 18
    assert 'stroke="#DDE1DF"' not in static_svg
    assert ">Session</text>" not in static_svg
    assert all(f">{label}</text>" in static_svg for label in "ABCD")
    assert FIGURE_SANS_FONT in static_svg
    assert FIGURE_MONO_FONT in static_svg
    assert "DejaVuSans" not in static_svg
    assert "#315F73" in static_svg
    assert "#3B4CC0" in static_svg
    assert "#B40426" in static_svg
    assert not any(color in static_svg for color in ("#82ed83", "#ed828e", "#a4d3ed"))
    regenerated = write_optotagging_static_source(tmp_path / "optotagging-static.svg")
    assert regenerated.read_bytes() == OPTOTAGGING_STATIC_SOURCE.read_bytes()


def test_optotagging_outputs_are_deterministic_and_accessible(tmp_path: Path) -> None:
    media_dir = tmp_path / "source-media"
    media_dir.mkdir()
    static_source = media_dir / "optotagging-static-composite.svg"
    image = b"RIFF\x04\x00\x00\x00WEBP"
    image_file = "ecephys_test.webp"
    image_sha256 = hashlib.sha256(image).hexdigest()
    (media_dir / image_file).write_bytes(image)
    session = {
        "asset_id": "asset-1",
        "asset_path": "sub-1/session.nwb",
        "image_file": image_file,
        "image_height": 1,
        "image_sha256": image_sha256,
        "image_width": 1,
        "session_id": "ecephys_test",
        "unit_count": 12,
        "condition_counts": {},
    }
    payload = {
        "version": 1,
        "default_session_id": "ecephys_test",
        "session_count": 1,
        "total_unit_count": 12,
        "conditions": [],
        "psth": {},
        "sessions": [session],
    }
    data_path = tmp_path / "optotagging-heatmaps.json"
    data_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    image_manifest = [{"image_file": image_file, "image_sha256": image_sha256}]
    asset_manifest = [
        {
            "asset_id": "asset-1",
            "asset_path": "sub-1/session.nwb",
            "digest": {"dandi:sha2-256": "source-checksum"},
        }
    ]
    provenance = {
        "version": 1,
        "asset_manifest": asset_manifest,
        "asset_manifest_sha256": hashlib.sha256(
            json.dumps(asset_manifest, separators=(",", ":"), sort_keys=True).encode()
        ).hexdigest(),
        "failed_assets": [],
        "manifest_sha256": hashlib.sha256(data_path.read_bytes()).hexdigest(),
        "media_manifest_sha256": hashlib.sha256(
            json.dumps(image_manifest, separators=(",", ":"), sort_keys=True).encode()
        ).hexdigest(),
        "session_count": 1,
        "skipped_assets": [],
        "total_unit_count": 12,
    }
    provenance_path = tmp_path / "optotagging-heatmaps.provenance.json"
    provenance_path.write_text(json.dumps(provenance), encoding="utf-8")
    static_source.write_text(
        '<svg role="img"><text>Optotagging response and yield summary</text>'
        "<text>Major parent area</text><text>Structure acronym</text></svg>",
        encoding="utf-8",
    )

    html_path = write_optotagging_heatmap_html(
        tmp_path / "interactive" / "optotagging.html",
        data_path,
        provenance_path,
        media_dir,
        static_output=tmp_path / "optotagging.svg",
    )
    svg_path = write_optotagging_heatmap_svg(
        tmp_path / "optotagging.svg",
        data_path,
        provenance_path,
        media_dir,
    )
    html = html_path.read_text(encoding="utf-8")
    svg = svg_path.read_text(encoding="utf-8")

    assert 'label for="session-select"' in html
    assert 'label for="parent-area"' in html
    assert 'label for="color-limit"' in html
    assert '<select id="session-select"></select>' in html
    assert '<select id="parent-area" disabled>' in html
    assert 'id="session-search"' not in html
    assert "<datalist" not in html
    assert 'type="search"' not in html
    assert 'type="range" min="0.5" max="8" step="0.5" value="2"' in html
    assert 'data-view="interactive"' in html
    assert 'data-view="static"' in html
    assert 'id="interactive-view"' in html
    assert 'id="static-view"' in html
    assert "Four-panel optotagging figure" in html
    assert "optotagging.svg" in html
    assert "selectView" in html
    assert 'parentSelect.addEventListener("change", scheduleRedraw)' in html
    assert "normalizeParentArea" not in html
    assert "globalThis.OPTOTAGGING_ATLASES" in html
    assert "<canvas" not in html  # Panels are created without duplicating markup.
    assert "createElement(\"canvas\")" in html
    assert 'aria-live="polite"' in html
    assert '"default_session_id":"ecephys_test"' in html
    assert "__OPTOTAGGING_" not in html
    assert "__EMBED_AUTO_HEIGHT_JS__" not in html
    assert (html_path.parent / "media" / "optotagging" / image_file).read_bytes() == image
    assert (
        html_path.parent / "media" / "optotagging" / "optotagging.svg"
    ).read_bytes() == svg_path.read_bytes()
    assert not list(
        (html_path.parent / "media" / "optotagging").glob("*.atlas.js")
    )
    assert 'role="img"' in svg
    assert "Optotagging response and yield summary" in svg
    assert "Major parent area" in svg
    assert "Structure acronym" in svg

    write_optotagging_heatmap_html(
        html_path,
        data_path,
        provenance_path,
        media_dir,
        static_output=svg_path,
    )
    write_optotagging_heatmap_svg(
        svg_path,
        data_path,
        provenance_path,
        media_dir,
    )
    assert html_path.read_text(encoding="utf-8") == html
    assert svg_path.read_text(encoding="utf-8") == svg

    (media_dir / image_file).write_bytes(image + b"changed")
    with pytest.raises(RuntimeError, match="image is invalid"):
        load_optotagging_heatmap_data(data_path, provenance_path, media_dir)


def test_optotagging_version_2_numeric_atlas_validation(tmp_path: Path) -> None:
    media_dir = tmp_path / "media"
    media_dir.mkdir()
    atlas_file = "ecephys_test.atlas.json"
    png_file = "ecephys_test.atlas.png"
    image_file = "ecephys_test.webp"
    atlas = {
        "version": 2,
        "unit_count": 2,
        "time_bin_count": 2,
        "time_seconds": [-0.5, 1.2],
        "numeric_png_file": png_file,
        "parent_areas": ["TH"],
        "parent_codes": [0, 0],
        "strongest_first_unit_indices": {"raised": [1, 0]},
        "condition_row_offsets": {"raised": 0},
        "quantization": {
            "dtype": "int8",
            "scale": 15.875,
            "range": [-8.0, 8.0],
            "nan_sentinel": -128,
            "png_channels": "single-channel uint8 viewed as signed int8",
        },
    }
    assets = {
        atlas_file: (json.dumps(atlas) + "\n").encode(),
        png_file: (
            b"\x89PNG\r\n\x1a\n"
            + b"\x00" * 8
            + struct.pack(">II", 2, 2)
            + b"\x08\x00"
        ),
        image_file: b"RIFF\x04\x00\x00\x00WEBP",
    }
    for filename, content in assets.items():
        (media_dir / filename).write_bytes(content)
    session = {
        "asset_id": "asset-1",
        "asset_path": "session.nwb",
        "session_id": "ecephys_test",
        "unit_count": 2,
        "condition_counts": {"raised": {"presentations": 1, "pulses": 1}},
        "atlas_file": atlas_file,
        "atlas_sha256": hashlib.sha256(assets[atlas_file]).hexdigest(),
        "numeric_png_file": png_file,
        "numeric_png_sha256": hashlib.sha256(assets[png_file]).hexdigest(),
        "image_file": image_file,
        "image_sha256": hashlib.sha256(assets[image_file]).hexdigest(),
        "image_width": 1,
        "image_height": 1,
    }
    payload = {
        "version": 2,
        "default_session_id": "ecephys_test",
        "session_count": 1,
        "total_unit_count": 2,
        "conditions": [{"table_name": "raised", "display_name": "Raised"}],
        "psth": {},
        "sessions": [session],
    }
    data_path = tmp_path / "snapshot.json"
    data_path.write_text(json.dumps(payload), encoding="utf-8")
    asset_manifest = [
        {
            "asset_id": "asset-1",
            "asset_path": "session.nwb",
            "digest": {"dandi:sha2-256": "source"},
        }
    ]
    media_manifest = [
        {"file": atlas_file, "sha256": session["atlas_sha256"]},
        {"file": png_file, "sha256": session["numeric_png_sha256"]},
        {"file": image_file, "sha256": session["image_sha256"]},
    ]
    provenance = {
        "version": 2,
        "manifest_sha256": hashlib.sha256(data_path.read_bytes()).hexdigest(),
        "session_count": 1,
        "total_unit_count": 2,
        "asset_manifest": asset_manifest,
        "asset_manifest_sha256": hashlib.sha256(
            json.dumps(asset_manifest, separators=(",", ":"), sort_keys=True).encode()
        ).hexdigest(),
        "media_manifest_sha256": hashlib.sha256(
            json.dumps(media_manifest, separators=(",", ":"), sort_keys=True).encode()
        ).hexdigest(),
        "skipped_assets": [],
        "failed_assets": [],
    }
    provenance_path = tmp_path / "snapshot.provenance.json"
    provenance_path.write_text(json.dumps(provenance), encoding="utf-8")

    assert load_optotagging_heatmap_data(
        data_path,
        provenance_path,
        media_dir,
    ) == payload


def test_neuropixels_trajectory_snapshot_is_source_backed() -> None:
    payload = load_neuropixels_trajectory_data()
    provenance = json.loads(
        NEUROPIXELS_TRAJECTORY_PROVENANCE_PATH.read_text(encoding="utf-8")
    )

    assert hashlib.sha256(NEUROPIXELS_TRAJECTORY_DATA_PATH.read_bytes()).hexdigest() == (
        provenance["vendored_sha256"]
    )
    assert payload["summary"] == {
        "excludedSessions": 3,
        "insertions": 332,
        "localizedSessions": 57,
        "sourceSessions": 60,
        "subjects": 16,
    }
    assert [len(payload["brainSurface"][field]) for field in ("vertices", "faces")] == [
        60_687,
        121_248,
    ]
    assert {record["probe"] for record in payload["insertions"]} == set("ABCDEF")
    assert payload["probeColors"] == {
        "A": "#8CC63F",
        "B": "#C5E9FA",
        "C": "#25AAE1",
        "D": "#283892",
        "E": "#39B54A",
        "F": "#156C49",
    }
    assert all(
        record["areas"][0]["acronym"] != "void"
        and record["areas"][-1]["acronym"] != "void"
        and all(
            current["endDepthUm"] == following["startDepthUm"]
            for current, following in zip(
                record["areas"][:-1],
                record["areas"][1:],
                strict=True,
            )
        )
        for record in payload["insertions"]
    )
    assert {record["mouseId"] for record in payload["insertions"]} == {
        "820454",
        "820459",
        "830794",
        "830795",
        "830846",
        "830847",
        "830848",
        "830849",
        "830851",
        "830852",
        "832691",
        "834686",
        "834687",
        "834691",
        "848387",
        "848390",
    }
    assert {row["reason"] for row in provenance["exclusions"]} == {
        "missing-ccf-coordinates:x,y,z"
    }
    atlas_midline_um = payload["brainSurface"]["annotationShape"][2] * 12.5
    planned_entry_lateral_um = {
        "A": 800,
        "B": 2_000,
        "C": 2_300,
        "D": 4_200,
        "E": 2_600,
        "F": 1_500,
    }
    observed_entry_lateral_um = {
        probe: statistics.median(
            atlas_midline_um - record["points"][0][2]
            for record in payload["insertions"]
            if record["probe"] == probe
        )
        for probe in planned_entry_lateral_um
    }
    source_sign_error_um = statistics.mean(
        abs(observed_entry_lateral_um[probe] - planned_lateral)
        for probe, planned_lateral in planned_entry_lateral_um.items()
    )
    reflected_sign_error_um = statistics.mean(
        abs(-observed_entry_lateral_um[probe] - planned_lateral)
        for probe, planned_lateral in planned_entry_lateral_um.items()
    )
    assert source_sign_error_um < 500
    assert reflected_sign_error_um > 4_000


def test_implant_composite_preserves_source_panels_and_recorded_trajectories(
    tmp_path: Path,
) -> None:
    output = write_neuropixels_implant_svg(tmp_path / "implant.svg")
    first = output.read_bytes()
    root = ElementTree.fromstring(first)
    namespace = {"svg": "http://www.w3.org/2000/svg"}
    panels = root.findall("svg:svg[@class='implant-panel']", namespace)
    assert [panel.get("data-panel") for panel in panels] == list("ABCD")
    assert panels[1].get("height") == "1150"
    assert panels[2].get("viewBox") == "1480 650 370 555"
    assert len(root.findall(".//svg:clipPath", namespace)) == 4
    for panel in panels:
        letter = panel.get("data-panel")
        crop = panel.find(f"svg:defs/svg:clipPath[@id='implant-crop-{letter}']/svg:rect", namespace)
        assert [crop.get(key) for key in ("x", "y", "width", "height")] == (
            panel.get("viewBox").split()
        )
    assert len(root.findall(".//svg:polyline", namespace)) == 332
    assert len(root.findall(".//svg:line[@class='ccf-scale-bar']", namespace)) == 1
    orientation_axes = root.findall(".//svg:line[@class='ccf-orientation-axis']", namespace)
    assert len(orientation_axes) == 3
    for axis in orientation_axes:
        horizontal = float(axis.get("x2")) - float(axis.get("x1"))
        vertical = float(axis.get("y2")) - float(axis.get("y1"))
        assert math.hypot(horizontal, vertical) == pytest.approx(38, abs=0.01)
        assert float(axis.get("stroke-width")) == pytest.approx(2.4)
    brain = root.find(".//svg:image[@class='ccf-brain-render']", namespace)
    assert brain.get("data-view") == "implant-oblique"
    assert panels[3].get("height") == "1130"
    native_source = root.findall(".//svg:image[@id='implant-slide']", namespace)
    assert len(native_source) == 1
    assert native_source[0].get("width") == "2048"
    assert native_source[0].get("height") == "1408"
    source_dir = REPO_ROOT / "figure_sources/google-slides"
    provenance = json.loads(
        (source_dir / "slide-15-neuropixels-implant.provenance.json").read_text()
    )["native_image"]
    source_path = source_dir / provenance["file"]
    original_bytes = source_path.read_bytes()
    assert hashlib.sha256(original_bytes).hexdigest() == provenance["sha256"]
    assert base64.b64decode(native_source[0].get("href").split(",", 1)[1]) == original_bytes
    transform = [
        float(value) for value in native_source[0].get("transform")[7:-1].split()
    ]
    assert transform == pytest.approx(provenance["native_to_slide_transform"])
    assert transform == pytest.approx(
        [0.8499973958333333, 0, 0, 0.8499971064814815, 402.6900077160494, 32.9623912037037]
    )
    assert 1 / transform[0] > 1.17
    assert root.find("svg:defs/svg:g[@id='recorded-trajectories']", namespace) is not None
    assert root.find("svg:defs/svg:svg[@id='recorded-trajectories']", namespace) is None
    assert not root.findall(".//svg:text[@class='probe-legend-label']", namespace)
    assert not root.findall(".//svg:text[@class='implant-probe-legend-label']", namespace)
    gray_source = root.find("svg:defs/svg:image[@id='implant-structure-slide']", namespace)
    assert gray_source.get("data-render-mode") == "grayscale-body-colored-header"
    assert gray_source.get("transform") == native_source[0].get("transform")
    gray_png = base64.b64decode(gray_source.get("href").split(",", 1)[1])
    pixels = np.asarray(Image.open(BytesIO(gray_png)))
    assert pixels.shape == (1408, 2048, 4)
    header_bottom = int(gray_source.get("data-color-header-bottom"))
    assert header_bottom == 79
    table = pixels[header_bottom:685, 1056:2009]
    np.testing.assert_array_equal(table[..., 0], table[..., 1])
    np.testing.assert_array_equal(table[..., 1], table[..., 2])
    with Image.open(source_path) as source_image:
        original = np.asarray(source_image.convert("RGBA"))
    np.testing.assert_array_equal(
        pixels[:header_bottom, 1056:2009], original[:header_bottom, 1056:2009]
    )
    assert np.any(pixels[:header_bottom, 1056:2009, 0]
                  != pixels[:header_bottom, 1056:2009, 1])
    assert panels[1].find(".//svg:use", namespace).get("href") == "#implant-structure-slide"
    anterior_labels = root.findall(
        "svg:defs/svg:g[@id='recorded-trajectories']/svg:text", namespace
    )
    assert sum(
        label.text == "A" and label.get("class") != "probe-legend-label"
        for label in anterior_labels
    ) == 1
    write_neuropixels_implant_svg(output)
    assert output.read_bytes() == first
    assert b"\r\n" not in first

    from openscope_p3_publication.figures import ccf_static_projection

    planned_coordinates = {
        "A": (-0.1, 0.8), "B": (-2.0, 2.0), "C": (-3.7, 2.3),
        "D": (-3.9, 4.2), "E": (1.5, 2.6), "F": (2.7, 1.5),
    }
    horizontal = {
        probe: ccf_static_projection((lateral, 0.0, anterior), "implant-oblique")[0]
        for probe, (anterior, lateral) in planned_coordinates.items()
    }
    assert sorted(horizontal, key=horizontal.get) == list("FEABDC")
    assert ccf_static_projection((0.0, 0.0, 1.0), "implant-oblique")[1] > 0


def test_neuropixels_trajectory_outputs_are_deterministic(tmp_path: Path) -> None:
    html_path = write_neuropixels_trajectory_html(
        tmp_path / "neuropixels-trajectories.html",
        tmp_path / "supplementary-neuropixels-trajectories.svg",
    )
    svg_path = tmp_path / "supplementary-neuropixels-trajectories.svg"
    html = html_path.read_text(encoding="utf-8")
    svg = svg_path.read_text(encoding="utf-8")

    assert 'id="brain-canvas"' in html
    assert 'id="orientation-canvas"' in html
    assert 'id="area-list"' in html
    assert 'id="brain-opacity"' in html
    assert 'data-probe="A"' in html
    assert "three@0.179.1" in html
    assert "OrbitControls" in html
    assert "preserveDrawingBuffer: true" in html
    assert "camera.position.clone().sub(controls.target).normalize()" in html
    assert "orientationRenderer.render(orientationScene, orientationCamera)" in html
    assert "atlasCenter.x - point[2]" in html
    assert "point[2] - atlasCenter.x" not in html
    assert "camera.fov = fittedVerticalFov(camera.aspect)" in html
    assert "dorsal: { position: [0, 17500, 0.01], up: [0, 0, 1] }" in html
    assert '<div class="orientation"' not in html
    assert '"insertions":332' in html
    assert 'role="img"' in svg
    assert ">A</text>" in svg
    assert ">B</text>" in svg
    assert "Oblique CCF surface</text>" not in svg
    assert "Dorsal CCF surface</text>" not in svg
    assert svg.count('fill="#F7F9F8"') == 0
    assert svg.count('class="ccf-brain-render"') == 2
    assert svg.count('data-surface-opacity="0.12"') == 2
    assert svg.count("data:image/png;base64,") == 2
    brain_images = re.findall(
        r'<image class="ccf-brain-render"[^>]+href="data:image/png;base64,([^"]+)"',
        svg,
    )
    assert len(brain_images) == 2
    assert all(
        image.startswith(b"\x89PNG\r\n\x1a\n")
        and image[25] == 6
        and len(image) > 50_000
        for image in map(base64.b64decode, brain_images)
    )
    assert svg.count('class="ccf-scale-bar"') == 2
    assert svg.count(">2 mm</text>") == 2
    assert svg.count('class="ccf-orientation-axis"') == 5
    assert svg.count('class="probe-legend-title"') == 1
    assert ">Probe:</text>" in svg
    assert svg.count('class="probe-legend-label"') == 6
    assert "100 µm surface mesh" not in svg
    assert "probe-port colors" not in svg
    assert "localized insertions ·" not in svg
    assert ".viewer.static-active .source-strip" in html
    assert ".static-view img { width: 100%; max-width: 100%; }" in html
    assert ".static-view img { width: 980px;" not in html
    assert svg.count("<polyline ") == 664
    payload = load_neuropixels_trajectory_data()
    insertion_count = len(payload["insertions"])
    trajectory_polylines = re.findall(r'<polyline points="([^"]+)"', svg)
    dorsal_polylines = trajectory_polylines[insertion_count:]
    assert len(dorsal_polylines) == insertion_count
    shape = payload["brainSurface"]["annotationShape"]
    center = tuple(dimension * 12.5 for dimension in shape)
    static_screen_x = []
    static_screen_y = []
    interactive_screen_x = []
    interactive_screen_y = []
    for record, polyline in zip(
        payload["insertions"], dorsal_polylines, strict=True
    ):
        screen_x, screen_y = map(
            float, polyline.split(maxsplit=1)[0].split(",", maxsplit=1)
        )
        anterior_posterior, dorsal_ventral, medial_lateral = record["points"][0]
        world_x = center[2] - medial_lateral
        world_y = center[1] - dorsal_ventral
        world_z = center[0] - anterior_posterior
        camera_depth = 17_500 - world_y
        static_screen_x.append(screen_x)
        static_screen_y.append(screen_y)
        interactive_screen_x.append(-world_x / camera_depth)
        interactive_screen_y.append(-world_z / camera_depth)
    assert statistics.correlation(static_screen_x, interactive_screen_x) > 0.99
    assert statistics.correlation(static_screen_y, interactive_screen_y) > 0.99
    assert "__NEUROPIXELS_TRAJECTORY_" not in html
    assert "__EMBED_AUTO_HEIGHT_JS__" not in html
    copied_static = (
        tmp_path
        / "media"
        / "neuropixels-trajectories"
        / "supplementary-neuropixels-trajectories.svg"
    )
    assert copied_static.read_bytes() == svg_path.read_bytes()

    write_neuropixels_trajectory_html(html_path, svg_path)
    write_neuropixels_trajectory_svg(svg_path)
    assert html_path.read_text(encoding="utf-8") == html
    assert svg_path.read_text(encoding="utf-8") == svg


def test_segmentation_viewer_snapshot_is_source_backed() -> None:
    payload = load_segmentation_viewers()
    provenance = json.loads(
        SEGMENTATION_VIEWER_PROVENANCE_PATH.read_text(encoding="utf-8")
    )

    assert hashlib.sha256(SEGMENTATION_VIEWER_DATA_PATH.read_bytes()).hexdigest() == (
        provenance["vendored_sha256"]
    )
    assert payload["version"] == 4
    viewers = {viewer["id"]: viewer for viewer in payload["viewers"]}
    expected_counts = {
        "neuropixels": [569, 502, 534, 799, 542, 604],
        "mesoscope": [399, 463, 70, 277, 374, 356, 124, 321],
        "slap2": [45, 74],
    }
    assert {
        modality: [source["filterCount"] for source in viewer["sources"]]
        for modality, viewer in viewers.items()
    } == expected_counts
    assert {
        modality: viewer["asset"]["dandiset_id"]
        for modality, viewer in viewers.items()
    } == {
        "neuropixels": "001637",
        "mesoscope": "001768",
        "slap2": "001424",
    }
    assert viewers["slap2"]["asset"]["asset_id"] == (
        "1b6509ef-70d7-46e4-9c8e-587bb6ace95f"
    )
    assert [source["sourceId"] for source in viewers["neuropixels"]["sources"]] == [
        "probe-a", "probe-b", "probe-c", "probe-d", "probe-e", "probe-f"
    ]
    assert [source["sourceId"] for source in viewers["mesoscope"]["sources"]] == [
        "visp_0", "visp_1", "visp_2", "visp_3",
        "visl_4", "visl_5", "visl_6", "visl_7",
    ]
    assert [source["sourceId"] for source in viewers["slap2"]["sources"]] == [
        "dmd1", "dmd2"
    ]
    for source in viewers["neuropixels"]["sources"]:
        assert source["waveformColumns"] == 210
        assert source["viewType"] == "spike-map"
        assert (source["rawRows"], source["rawColumns"]) == (96, 3000)
        assert len(base64.b64decode(source["rawDataBase64"])) == 288_000
        assert source["spikeEvents"]
        assert source["traceColumns"] == 600
        assert source["traceTimesSeconds"][-1] == pytest.approx(11.99)
        assert all(
            "isQcPassing" not in row
            and "snr" not in row
            and "firingRateHz" not in row
            for row in source["filters"]
        )
    for source in (*viewers["mesoscope"]["sources"], *viewers["slap2"]["sources"]):
        assert source["traceTimesSeconds"][-1] > 29.8
        assert "activityImage" not in source
        assert source["traceLabel"] == "ΔF/F (%)"
        assert source["traceScale"] == 100
        assert source["traceUnit"] == "%"
    assert {
        source["fastScanAxis"] for source in viewers["mesoscope"]["sources"]
    } == {"horizontal"}
    assert {
        source["fastScanAxis"] for source in viewers["slap2"]["sources"]
    } == {"vertical"}
    assert {
        source["displayTransform"] for source in viewers["mesoscope"]["sources"]
    } == {"stored-yx"}
    assert {
        source["displayTransform"] for source in viewers["slap2"]["sources"]
    } == {"transpose-for-publication"}
    assert (
        viewers["slap2"]["sources"][0]["baseImage"]["width"],
        viewers["slap2"]["sources"][0]["baseImage"]["height"],
    ) == (408, 427)
    assert (
        viewers["slap2"]["sources"][1]["baseImage"]["width"],
        viewers["slap2"]["sources"][1]["baseImage"]["height"],
    ) == (587, 429)
    referenced_media = {
        Path(source[field]["assetPath"]).name
        for viewer in viewers.values()
        for source in viewer["sources"]
        for field in ("baseImage", "labelImage", "filterOverlay")
        if field in source
    }
    assert set(provenance["vendored_media_sha256"]) == referenced_media
    assert len(referenced_media) == 30
    assert not any("activity" in name for name in referenced_media)


def test_common_median_correction_removes_time_column_offsets() -> None:
    corrected = common_median_corrected_rgb(
        bytes((10, 20, 30, 110, 120, 130)),
        rows=2,
        columns=3,
        contrast=1,
    )

    assert corrected == bytes((78, 78, 78) * 3 + (178, 178, 178) * 3)


def test_slap2_raw_movies_are_source_backed(tmp_path: Path) -> None:
    raw_payload = load_neural_excerpts()
    movies = load_slap2_raw_movies(raw_payload)
    coverage = load_slap2_acquisition_bands(raw_payload)
    assert len(movies) == 4
    for option_id, record in movies.items():
        assert record["referenceBackground"] is False
        assert record["temporalAveragingFrames"] == 1
        assert record["displayTransform"] == "native-yx"
        assert record["fastScanAxis"] == "horizontal"
        assert (record["frameWidth"], record["frameHeight"]) == (640, 400)
        assert record["frameCount"] == 60
        assert len(record["cycleIndices"]) == record["frameCount"]
        assert all(left < right for left, right in zip(
            record["cycleIndices"], record["cycleIndices"][1:], strict=False
        ))
        overlay = coverage[f"{record['sourceId']}-composite"]["bandOverlay"]
        with Image.open(REPO_ROOT / "figure_sources" / overlay["assetPath"]) as image:
            marked = np.asarray(image.getchannel("A")).T > 0
        hashes = set()
        with Image.open(REPO_ROOT / "figure_sources" / record["assetPath"]) as sheet:
            for frame_index in range(record["frameCount"]):
                left = frame_index % record["sheetColumns"] * record["frameWidth"]
                top = frame_index // record["sheetColumns"] * record["frameHeight"]
                frame = np.asarray(sheet.crop((
                    left, top, left + record["frameWidth"], top + record["frameHeight"]
                )).convert("RGB"))
                assert np.array_equal(frame[..., 0], frame[..., 1])
                assert np.array_equal(frame[..., 1], frame[..., 2])
                assert not np.any(frame[~marked])
                assert np.any(frame[marked])
                hashes.add(hashlib.sha256(frame.tobytes()).hexdigest())
        assert len(hashes) == record["frameCount"], option_id

    snapshot = json.loads((REPO_ROOT / "figure_sources/data/segmentation-movies.json").read_text())
    snapshot["slap2RawMovies"][0]["referenceBackground"] = True
    bad_path = tmp_path / "bad-raw-movie.json"
    bad_path.write_text(json.dumps(snapshot), encoding="utf-8")
    with pytest.raises(RuntimeError, match="geometry or provenance"):
        load_slap2_raw_movies(raw_payload, bad_path)


def test_registered_movies_match_all_imaging_sources(tmp_path: Path) -> None:
    viewers = load_segmentation_viewers()
    movies = load_segmentation_movies(viewers)
    assert len(movies) == 10
    somatic_band = movies[("slap2", "dmd1")]["somaticBand"]
    assert somatic_band["sourceLabel"] == "soma"
    assert somatic_band["boundsXY"] == [160, 187, 240, 243]
    assert somatic_band["pixelCount"] == 3103
    assert somatic_band["annotationUrl"].endswith("/ANNOTATIONS.mat")
    for (modality, source_id), movie in movies.items():
        assert movie["frameCount"] == (38 if modality == "mesoscope" else 40)
        assert 3.5 < movie["frameTimesSeconds"][-1] < 4
        assert movie["width"] >= 400
        assert movie["height"] >= 400
        assert movie["sourceId"] == source_id
        assert movie["decodedFramesSha256"]
        assert all(record.get("etag") or record.get("sha256") for record in movie["sources"])

    path = tmp_path / "segmentation-movies.json"
    payload = json.loads((REPO_ROOT / "figure_sources/data/segmentation-movies.json").read_text())
    payload["movies"][0]["baseImageSha256"] = "0" * 64
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(RuntimeError, match="alignment or checksum"):
        load_segmentation_movies(viewers, path)


def test_segmentation_viewer_outputs_are_deterministic(tmp_path: Path) -> None:
    html_path = write_segmentation_viewer_html(tmp_path / "segmentation-viewer.html")
    html = html_path.read_text(encoding="utf-8")
    assert 'id="modality-selector"' in html
    assert 'role="tablist"' in html
    assert 'id="source-select"' in html
    assert 'id="source-label"' in html
    assert 'id="source-canvas"' in html
    assert 'id="filter-select"' in html
    assert 'id="activity-chart"' in html
    assert 'id="background-intensity"' in html
    assert 'id="figure-legend-toggle"' in html
    assert 'aria-label="Figure legend" title="Figure legend"' in html
    assert 'aria-expanded="false" aria-controls="figure-legend"' in html
    assert 'aria-labelledby="figure-legend-title" hidden' in html
    assert html.count('data-legend-modality="') == 3
    assert 'section.dataset.legendModality !== modality.id' in html
    assert 'toggle.focus()' in html
    assert 'event.key === "Escape"' in html
    assert 'setLegendOpen(false)' in html
    assert 'id="common-mode-toggle"' in html
    assert 'id="common-mode-control"' in html
    assert '<option value="merged">' not in html
    assert 'channel: "0"' in html
    assert 'state.channel === "merged"' not in html
    assert '"registeredMovie":' in html
    assert '"coordinateSystem":"registered-segmentation-image"' in html
    assert '"rawOptions":' in html
    assert html.count('"referenceBackground":false') == 4
    assert '"assetPath":"media/segmentation-movies/slap2-dmd1-detector-1-raw.webp"' in html
    assert (tmp_path / "media/segmentation-movies/slap2-dmd1.webp").is_file()
    assert (tmp_path / "media/neural-viewer/slap2-dmd1-composite.webp").is_file()
    assert 'class="view-button active" data-view="static"' in html
    assert 'data-view="static"' in html
    assert 'id="interactive-view"' in html
    assert 'id="static-view"' in html
    assert "ten vertically stacked activity traces per modality" in html
    assert 'id="panel-label"' not in html
    assert 'id="session-line"' not in html
    assert 'id="viewer-title"' in html
    assert 'const colors = ["#25aae1", "#8cc63f", "#ccaf2d"' in html
    assert 'context.filter = "grayscale(1)"' not in html
    assert "filterColor(event.filterIndex)" in html
    assert 'id="overlay-opacity"' not in html
    for source_id in (
        "probe-a", "probe-b", "probe-c", "probe-d", "probe-e", "probe-f",
        "visp_0", "visp_1", "visp_2", "visp_3",
        "visl_4", "visl_5", "visl_6", "visl_7", "dmd1", "dmd2",
    ):
        assert f'"sourceId":"{source_id}"' in html
    assert "protocol.viewers.map" in html
    assert "activateModality" in html
    assert "activateSource" in html
    assert "populateSourceSelect" in html
    assert 'class="modality-logo"' in html
    assert html.count("data:image/png;base64,") == 3
    assert "tab-count" not in html
    assert 'id="filter-count"' not in html
    assert 'id="qc-toggle"' not in html
    assert 'id="qc-key"' not in html
    assert 'id="activity-toggle"' not in html
    assert 'id="activity-key"' not in html
    assert "isQcPassing" not in html
    assert "activityImage" not in html
    assert "firingRateHz" not in html
    assert '"snr"' not in html
    assert "Firing rate" not in html
    assert '["SNR"' not in html
    assert 'document.querySelector("body > main")' in html
    assert "[hidden] { display: none !important; }" in html
    assert "filterAt(event)" in html
    assert "chart-event" not in html
    assert "Sequence omission" not in html
    assert "Motor orientation 90" not in html
    assert "Common-mode-corrected AP voltage" not in html
    assert "drawWhiteScaleBar" in html
    assert '"20 ms"' in html
    assert "Centroid x" not in html
    assert "Centroid y" not in html
    assert "Footprint pixels" not in html
    assert html.count('["Pixels", formatNumber(filter.pixelCount, 0)]') == 2
    assert 'id="source-link"' not in html
    assert "Detected sorted spikes" not in html
    assert "Extraction filters" not in html
    assert "Fast scan" not in html
    assert 'id="trace-window"' not in html
    assert "0.0–30.0 s" not in html
    assert "Peak channel</span>" not in html
    assert '["Peak channel", String(filter.peakChannel)]' in html
    assert '["Source", String(filter.id + 1)]' in html
    assert r"\u0394F/F (%)" in html
    assert '"traceScale":100' in html
    assert "value * scale" in html
    assert 'options.yUnit === "%"' in html
    assert "const margin = { left: 96, right: 40" in html
    assert "Source Delta F/F" not in html
    assert 'context.fillStyle = "#ffffff"' in html
    assert "context.filter = \"grayscale(1)\"" not in html
    assert "const colors = [" in html
    assert 'class="chart-tick"' in html
    assert "Raw AP contrast" in html
    assert "Background intensity" in html
    assert "state.overlayOpacity" not in html
    assert "dandiset/001637/draft/files" in html
    assert "dandiset/001768/draft/files" in html
    assert "dandiset/001424/draft/files" in html
    assert "__SEGMENTATION_" not in html
    assert "__EMBED_AUTO_HEIGHT_JS__" not in html

    static_paths = {
        modality: tmp_path / SEGMENTATION_VIEWER_STATIC_OUTPUTS[modality].name
        for modality in SEGMENTATION_VIEWER_STATIC_OUTPUTS
    }
    first_static_renders = {}
    for modality, panel_labels, removed_heading in (
        ("neuropixels", ("A", "B"), "Neuropixels unit-template viewer"),
        ("mesoscope", ("C", "D"), "Mesoscope ROI segmentation viewer"),
        ("slap2", ("E", "F"), "SLAP2 source-segmentation viewer"),
    ):
        svg_path = write_segmentation_viewer_svg(modality, static_paths[modality])
        svg = svg_path.read_text(encoding="utf-8")
        first_static_renders[modality] = svg
        assert 'role="img"' in svg
        assert 'filter id="neutral-overlay"' not in svg
        assert "Mouse " not in svg
        for panel_label in panel_labels:
            assert f">{panel_label}</text>" in svg
        assert "Selected filter" not in svg
        assert " filters</text>" not in svg
        assert "Activity traces ·" not in svg
        assert svg.count('class="static-modality-logo"') == 1
        assert removed_heading not in svg.split("</title>", maxsplit=1)[1]
        assert '<rect x="748" y="100"' not in svg
        assert svg.count('class="static-activity-trace"') == 10
        assert svg.count('class="trace-scale-bar"') == 2
        assert 'class="trace-scale-tick"' not in svg
        assert svg.count('stroke="#000000" stroke-width="4"') == 2
        assert 'stroke="#E2E6E4"' not in svg
        assert "Fast scan" not in svg
        if modality == "neuropixels":
            assert "Probe length from tip (µm)" not in svg
            assert "Excerpt time (ms)" not in svg
            assert 'data-label="1000 µm"' in svg
            assert 'data-label="20 ms"' in svg
            assert svg.count('data-vertical-gain="1"') == 10
            assert "310 detected spikes" not in svg
            assert "common-mode-corrected AP voltage" not in svg
            assert "Sequence omission" not in svg
            assert 'fill="#25AAE1"' in svg
            assert "Binned spike rate" not in svg
        else:
            expected_gain = "3" if modality == "mesoscope" else "2"
            assert svg.count(f'data-vertical-gain="{expected_gain}"') == 10
            assert svg.count("<clipPath") == 10
            assert svg.count("data:image/png;base64,") >= 3
            assert 'filter="url(#neutral-overlay)"' not in svg
            assert svg.count('class="represented-filter-fills"') == 1
            assert 'class="represented-filter"' not in svg
            assert "<circle" not in svg
            assert "ΔF/F (%)" not in svg
            assert "%</text>" in svg
            if modality == "slap2":
                assert 'class="somatic-band" data-source-label="soma"' in svg
                assert ">Somatic band</text>" in svg

    combined_path = write_segmentation_viewer_static_svg(
        tmp_path / "figure-06-segmentation-viewers.svg",
        static_paths,
    )
    combined_svg = combined_path.read_text(encoding="utf-8")
    assert 'width="1400" height="2280"' in combined_svg
    assert 'role="img"' in combined_svg
    assert combined_svg.count("data:image/svg+xml;base64,") == 3

    copied_media = tmp_path / "media" / "segmentation-viewers"
    assert {path.name for path in copied_media.glob("*.png")} == set(
        json.loads(
            SEGMENTATION_VIEWER_PROVENANCE_PATH.read_text(encoding="utf-8")
        )["vendored_media_sha256"]
    )
    assert (copied_media / SEGMENTATION_VIEWER_STATIC_OUTPUT.name).read_bytes() == (
        SEGMENTATION_VIEWER_STATIC_OUTPUT.read_bytes()
    )
    assert write_segmentation_viewer_html(html_path).read_text(encoding="utf-8") == html
    assert write_segmentation_viewer_static_svg(
        combined_path,
        static_paths,
    ).read_text(encoding="utf-8") == combined_svg
    for modality, svg in first_static_renders.items():
        assert write_segmentation_viewer_svg(
            modality,
            static_paths[modality],
        ).read_text(encoding="utf-8") == svg


def test_segmentation_viewer_orchestrator_writes_all_modalities(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    output_path = tmp_path / SEGMENTATION_VIEWER_OUTPUT.name
    combined_static_path = tmp_path / SEGMENTATION_VIEWER_STATIC_OUTPUT.name
    static_paths = {
        modality: tmp_path / f"segmentation-{modality}.svg"
        for modality in ("neuropixels", "mesoscope", "slap2")
    }
    monkeypatch.setattr(
        "openscope_p3_publication.figures.SEGMENTATION_VIEWER_OUTPUT",
        output_path,
    )
    monkeypatch.setattr(
        "openscope_p3_publication.figures.SEGMENTATION_VIEWER_STATIC_OUTPUT",
        combined_static_path,
    )
    monkeypatch.setattr(
        "openscope_p3_publication.figures.SEGMENTATION_VIEWER_STATIC_OUTPUTS",
        static_paths,
    )

    assert write_segmentation_viewers() == output_path
    assert output_path.is_file()
    assert combined_static_path.is_file()
    assert all(path.is_file() for path in static_paths.values())


def test_stimulus_sources_are_pinned() -> None:
    sources = json.loads(STIMULUS_SOURCES_PATH.read_text(encoding="utf-8"))

    assert sources["upstream_revision"] == "0365ae32f0f0473320ed202b7c5d2bce6cf5df6b"
    assert sources["zebra_movie_sha256"] == (
        "3ee4d88356dba7220eb67e53f7d117400932f3adf95132d6301fe212ff7cf899"
    )
    assert len(sources["sessions"]) == 4
    for source in sources["sessions"]:
        assert source["example_table_url"].endswith("_example.csv")
        assert len(source["sha256"]) == 64


def test_stimulus_excerpts_preserve_pinned_source_order() -> None:
    sources = json.loads(STIMULUS_SOURCES_PATH.read_text(encoding="utf-8"))
    provenance = json.loads(
        STIMULUS_EXCERPT_PROVENANCE_PATH.read_text(encoding="utf-8")
    )
    contexts = load_stimulus_table_excerpts(sources)
    shared = load_shared_stimulus_table_excerpts(sources)

    assert provenance["upstream_revision"] == sources["upstream_revision"]
    assert set(contexts) == {"1", "2", "3", "4"}
    assert set(shared) == {"0", "2", "3", "4", "5", "7"}
    assert contexts["1"]["firstMismatchTrial"] == 572
    assert contexts["2"]["firstMismatchTrial"] == 1070
    assert contexts["1"]["rows"][0]["trialNumber"] == 560
    assert contexts["1"]["rows"][0]["sourceRow"] == 561
    assert contexts["1"]["rows"][12]["trialNumber"] == 572
    assert [row["orientation"] for row in shared["0"]["rows"][:4]] == [
        45.0,
        45.0,
        247.5,
        90.0,
    ]
    assert shared["7"]["rows"][0]["diameterX"] == 20.0
    assert shared["0"]["rows"][0]["sourceRow"] == 2
    c4_phases = [row["phaseCycles"] for row in shared["5"]["rows"]]
    assert all(phase is not None for phase in c4_phases)
    assert max(
        abs(current - previous)
        for previous, current in zip(c4_phases[:-1], c4_phases[1:], strict=True)
    ) < 0.17


def test_figure_outputs_are_accessible_and_interactive(tmp_path: Path) -> None:
    html_path = write_interactive_html(tmp_path / "experimental-design.html")
    svg_path = write_context_controls_svg(tmp_path / "figure-02-context-controls.svg")

    html = html_path.read_text(encoding="utf-8")
    svg = svg_path.read_text(encoding="utf-8")

    assert 'id="stimulus-viewer"' in html
    assert 'data-view="playback"' in html
    assert 'data-view="static"' in html
    assert ">Interactive</button>" in html
    assert ">Static</button>" in html
    assert 'class="view-button active" data-view="static" aria-pressed="true"' in html
    assert '<div id="playback-view" hidden>' in html
    assert 'selectView("static")' in html
    assert 'id="static-panel"' in html
    assert "detailed context, control, receptive-field, and zebra-movie blocks" in html
    assert "selectView" in html
    assert 'id="stimulus-canvas"' in html
    assert 'id="session-selector"' in html
    assert 'id="play-toggle"' in html
    assert 'id="block-track"' in html
    assert html.index('id="session-selector"') < html.index('id="block-track"')
    assert html.index('id="block-track"') < html.index('id="stimulus-canvas"')
    assert 'id="context-selector"' in html
    assert "--context-start" in html
    assert 'contextButton.textContent = "Context"' in html
    assert 'elements.sessionTitle.textContent = "Context block"' in html
    assert "contextButton.textContent = sessionLabels[index]" not in html
    assert "grid-template-columns: minmax(0, 1fr);" in html
    assert 'id="stimulus-video"' in html
    assert 'class="source-links"' not in html
    assert "updateSourceLinks" not in html
    assert "0365ae32f0f0473320ed202b7c5d2bce6cf5df6b" in html
    assert "setInterval" in html
    assert "Standard oddball" in html
    assert "Duration mismatch" in html
    assert (
        'const sessionLabels = ["Standard oddball", "Sensorimotor", "Sequence", "Duration"]'
        in html
    )
    assert "background: var(--tab-color);" in html
    assert "max-width: 760px;" in html
    assert "width: min(100%, 380px);" in html
    assert "--tab-text-color" in html
    assert "white-space: nowrap;" in html
    for context_color in ("#283185", "#22BCAD", "#B16027", "#CCAF2D"):
        assert context_color in html
    assert 'width="480" height="380"' in html
    assert "stimulusTableExcerpts" in html
    assert "sharedTableExcerpts" in html
    assert '"trialNumber":572' in html
    assert "angularDistanceDegrees" in html
    assert "normalizedX * 120 / 2" in html
    assert "normalizedY * 95 / 2" in html
    assert "zebra-stimulus-excerpt.m4v" in html
    assert "zebra-stimulus-poster.png" in html
    assert "#stimulus-video[hidden]" in html
    assert "display: none !important" in html
    assert "Open-loop playback" in html
    assert "nextRow.phaseCycles" in html
    assert ".block-tab.context {" in html
    assert "background: var(--accent);" in html
    assert 'id="sync-square"' not in html
    assert "drawZebraFallback" not in html
    for removed_function in (
        "oddballSpec",
        "sensorimotorSpec",
        "sequenceSpec",
        "durationSpec",
        "standardControlSpec",
        "receptiveFieldSpec",
    ):
        assert removed_function not in html
    assert 'id="mock-mouse"' not in html
    assert 'id="event-log"' not in html
    assert 'id="trigger-mismatch"' not in html
    assert 'document.querySelector("body > main")' in html
    assert 'classList.add("is-embedded")' in html
    assert "__EMBED_AUTO_HEIGHT_JS__" not in html
    assert "__SIMULATOR_" not in html
    assert 'role="img"' in svg
    assert 'aria-labelledby="title description"' in svg
    assert "Within-session controls enable cross-context comparisons" in svg
    assert svg.count("data:image/png;base64,") == 2
    assert "Five panels showing the predictive-processing framework" in html
    overview = (REPO_ROOT / "images/figures/generated/figure-01-overview.svg").read_bytes()
    assert base64.b64encode(overview).decode("ascii") in html
    assert "Source Sans 3" not in html
    assert 'font-family: "Myriad Pro", Arial, sans-serif;' in html
    assert "IBM Plex Sans" not in svg
    assert "Source Sans 3" not in svg
    assert 'font-family="Arial, sans-serif"' in svg

    assert hashlib.sha256(
        (tmp_path / ZEBRA_MOVIE_SOURCE.name).read_bytes()
    ).hexdigest() == hashlib.sha256(ZEBRA_MOVIE_SOURCE.read_bytes()).hexdigest()
    assert hashlib.sha256(
        (tmp_path / ZEBRA_POSTER_SOURCE.name).read_bytes()
    ).hexdigest() == hashlib.sha256(ZEBRA_POSTER_SOURCE.read_bytes()).hexdigest()

    first_render = html
    write_interactive_html(html_path)
    assert html_path.read_text(encoding="utf-8") == first_render


def test_opening_figures_are_source_backed(tmp_path: Path) -> None:
    assets = load_experimental_design_sources()
    assert set(assets) == {
        "figure_2_detailed_blocks",
        "figure_2_stimulus_timeline",
    }

    figure_1 = write_merged_figure_1_svg(tmp_path / "figure-01-overview.svg").read_text(
        encoding="utf-8"
    )
    assert 'width="3640" height="1620"' in figure_1
    assert figure_1.count("data:image/png;base64,") == 7
    assert "data:image/svg+xml;base64," not in figure_1
    assert 'viewBox="0 60 580 460"' in figure_1
    assert figure_1.count('class="panel-label"') == 5
    figure_1_root = ElementTree.fromstring(figure_1)
    cohorts = figure_1_root.find(".//{http://www.w3.org/2000/svg}svg[@class='cohort-panel']")
    assert cohorts is not None
    cohort_labels = " ".join(cohorts.itertext())
    assert "Habituation / training" in cohort_labels
    assert "Neural recording contexts" in cohort_labels
    assert "Motor cohort" in cohort_labels and "Sequence cohort" in cohort_labels
    labels = figure_1_root.findall(".//{http://www.w3.org/2000/svg}text[@class='panel-label']")
    assert [float(label.get("font-size")) * 170 / 3640 * 72 / 25.4
            for label in labels] == pytest.approx([9] * 5)
    assert {label.get("font-family") for label in labels} == {FIGURE_SANS_FONT}
    assert figure_1_root.get("data-embedded-artwork-typography") == "inherited"
    assert 'class="context-panels" data-panels="D E"' in figure_1
    assert ">D</text>" in figure_1
    assert ">E</text>" in figure_1
    assert figure_1.count('class="workflow-label-mask"') == 1
    assert figure_1.count('class="workflow-modality-label"') == 1
    assert 'class="workflow-modality-label" x="526" y="203"' in figure_1
    assert '>Mesoscope</text>' in figure_1
    assert "Predictive-processing framework and experimental workflow" in figure_1

    panel_c = write_figure_1_panel_c_svg(
        tmp_path / "figure-01-panel-c-cohorts.svg"
    ).read_text(encoding="utf-8")
    assert 'width="1600" height="640"' in panel_c
    assert panel_c.count('class="modality-cohort" data-modality=') == 3
    assert panel_c.count('class="modality-title"') == 3
    panel_c_root = ElementTree.fromstring(panel_c)
    modality_groups = panel_c_root.findall(
        ".//{http://www.w3.org/2000/svg}g[@class='modality-cohort']"
    )
    assert [
        [label.text for label in group.findall("{http://www.w3.org/2000/svg}text")]
        for group in modality_groups
    ] == [["Neuropixels"], ["Mesoscope"], ["SLAP2"]]
    assert_modality_title_scale(panel_c)
    assert panel_c.count('class="platform-logo"') == 3
    assert panel_c.count('class="cohort-line"') == 5
    assert panel_c.count('class="habituation-session"') == 40
    assert panel_c.count('class="cohort-session"') == 28
    session_dimensions = re.findall(
        r'class="(?:habituation|cohort)-session"[^>]+width="([^"]+)" '
        r'height="([^"]+)"',
        panel_c,
    )
    assert session_dimensions == [("38", "38")] * 68
    assert len(re.findall(r'class="cohort-session" data-cohort="1"', panel_c)) == 16
    assert len(re.findall(r'class="cohort-session" data-cohort="2"', panel_c)) == 12
    for context in ("sensorimotor", "standard oddball", "sequence", "duration"):
        assert panel_c.count(f'data-context="{context}"') == 7
    assert "Habituation / training" in panel_c
    assert "Habituation without mismatch" in panel_c
    assert panel_c.count('font-size="26.67"') == 5
    assert panel_c.count('font-size="32"') == 0
    assert panel_c.count('font-size="20"') == 10
    assert panel_c.count('width="110" height="110"') == 3
    assert "#F6F8F7" not in panel_c

    figure_3 = write_context_controls_svg(
        tmp_path / "figure-02-context-controls.svg"
    ).read_text(encoding="utf-8")
    assert 'width="1600" height="1600"' in figure_3
    assert figure_3.count("data:image/png;base64,") == 2
    assert figure_3.count('class="panel-label"') == 2
    assert "Shared session architecture" in figure_3
    assert "Context, control, and system-identification blocks" in figure_3


def test_hardware_figure_is_powerpoint_source_backed(tmp_path: Path) -> None:
    assets = load_hardware_sources()
    assert len(assets) == 9
    assert {
        asset_id.rsplit("_", maxsplit=2)[0]
        for asset_id in assets
    } == {"neuropixels", "mesoscope", "slap2"}
    assert {asset["mode"] for asset in assets.values()} == {"RGBA"}
    assert sum(asset["width"] == 2048 for asset in assets.values()) == 7
    assert assets["slap2_brain_targeting"]["width"] == 448
    assert assets["neuropixels_brain_targeting"]["width"] == 1172
    assert all(len(asset["slide_box_inches"]) == 4 for asset in assets.values())

    supplement = write_hardware_supplement_svg(tmp_path / "supplementary-hardware.svg")
    supplemental_svg = supplement.read_text(encoding="utf-8")
    assert supplemental_svg.count('class="hardware-image"') == 6
    assert "_brain_targeting" not in supplemental_svg
    assert 'class="zoom-connector"' not in supplemental_svg
    assert "Rig geometry" in supplemental_svg
    assert "Mouse platform" in supplemental_svg

    svg = write_hardware_figure_svg(tmp_path / "multimodal-hardware.svg").read_text(
        encoding="utf-8"
    )
    assert 'width="1800" height="1310"' in svg
    assert svg.count('class="hardware-image"') == 9
    assert svg.count('class="hardware-modality" data-modality=') == 3
    assert svg.count('class="modality-title"') == 3
    assert_modality_title_scale(svg)
    assert svg.count('class="platform-logo"') == 3
    assert svg.count('width="190" height="190"') == 3
    assert svg.count("data:image/png;base64,") == 12
    assert svg.count('viewBox="') == 4
    assert "Rig geometry" in svg
    assert "Mouse platform" in svg
    assert "Brain targeting" in svg
    assert 'class="hardware-caption"' not in svg
    assert "6 probes spanning cortical" not in svg
    assert "8 imaging planes across" not in svg
    assert "Dual-plane dendritic imaging" not in svg
    assert "pan-neuronal calcium imaging" not in svg
    assert "Behavior cohorts" not in svg
    assert "motor cohort" not in svg.lower()
    assert svg.count('class="zoom-focus-box"') == 2
    assert 'data-modality="mesoscope"' in svg
    focus_angle = float(
        re.search(
            r'data-modality="mesoscope"[^>]+transform="rotate\(([-0-9.]+)',
            svg,
        ).group(1)
    )
    layer_segment = re.search(
        r'class="mesoscope-layer-plane"[^>]+x1="([^"]+)" y1="([^"]+)" '
        r'x2="([^"]+)" y2="([^"]+)"',
        svg,
    )
    layer_x1, layer_y1, layer_x2, layer_y2 = map(float, layer_segment.groups())
    layer_angle = math.degrees(
        math.atan2(layer_y1 - layer_y2, layer_x1 - layer_x2)
    )
    assert focus_angle == pytest.approx(layer_angle, abs=0.02)
    assert svg.count('class="mesoscope-target-border"') == 1
    assert svg.count('class="zoom-connector"') == 6
    assert svg.count('data-stage="neuropixels-to-mesoscope"') == 2
    assert svg.count('data-stage="mesoscope-internal"') == 2
    assert svg.count('data-stage="mesoscope-to-slap2"') == 2
    assert svg.count('stroke-dasharray="2 10"') == 6
    assert svg.count('class="mesoscope-layer-plane"') == 8
    assert svg.count('data-layer="I"') == 2
    assert svg.count('data-layer="II/III"') == 2
    assert svg.count('data-layer="IV"') == 2
    assert svg.count('data-layer="V"') == 2
    assert svg.count('class="slap2-plane-label"') == 2
    hardware_description_sizes = re.findall(
        r'class="slap2-plane-label"[^>]+font-size="([^"]+)"',
        svg,
    )
    assert hardware_description_sizes == ["18"] * 2
    plane_label_positions = re.findall(
        r'class="slap2-plane-label" x="([^"]+)" y="([^"]+)"', svg
    )
    assert len(plane_label_positions) == 2
    assert len({position[0] for position in plane_label_positions}) == 1
    assert 'class="slap2-plane-label" x="1680" y="1009" text-anchor=' not in svg
    for label in (
        "Layer I",
        "Layer II/III",
        "Layer IV",
        "Layer V",
        "VISlm",
        "VISp",
        "Apical plane",
        "Proximal plane",
    ):
        assert label in svg
    assert '<text x="1318" y="746"' in svg
    assert '<text x="1460" y="716"' in svg
    assert 'class="mesoscope-target-legend"' in svg
    assert svg.count('paint-order="stroke"') == 4
    for asset_id in assets:
        assert f'data-asset="{asset_id}"' in svg


def test_static_inventory_and_behavior_fit_available_width() -> None:
    publication_styles = (REPO_ROOT / "styles.css").read_text(encoding="utf-8")
    assert "article > figure.fig-figure:not(.table-hover-source)" in publication_styles
    assert "#nwb-file-contents-viewer" in publication_styles
    assert "grid-column: screen-start / screen-end" in publication_styles
    assert "max-width: 80ch" in publication_styles
    for name in ("data-explorer.css", "behavior-viewer.css", "optotagging-heatmaps.css"):
        stylesheet = (REPO_ROOT / "figure_sources/javascript" / name).read_text(encoding="utf-8")
        assert "min-width: 900px" not in stylesheet
        assert "min-width: 864px" not in stylesheet
        assert "width: 90%" not in stylesheet
        assert "width: calc(100% / 0.95)" not in stylesheet
        assert "translateX(-2.5%)" not in stylesheet
        rule = re.search(r"[.]static-shell img\s*\{([^}]+)\}", stylesheet)
        assert rule is not None
        assert "width: 100%" in rule.group(1)
        assert "min-width: 0" in rule.group(1)


def test_data_explorer_is_deterministic(tmp_path: Path) -> None:
    static_path = tmp_path / "session-inventory.svg"
    explorer_path = write_data_explorer_html(
        tmp_path / "data-explorer.html",
        static_output=static_path,
    )
    html = explorer_path.read_text(encoding="utf-8")

    assert 'id="data-explorer"' in html
    assert "Download visible rows as CSV" in html
    assert ">Mesoscope</text>" in html
    assert "832700_2026-01-30" in html
    assert "841193" in html
    assert 'data-view="interactive"' in html
    assert 'data-view="static"' in html
    assert 'id="static-view"' in html
    assert 'class="view-button active" data-view="static" aria-pressed="true"' in html
    assert '<div id="interactive-view" hidden>' in html
    assert 'selectView("static")' in html
    assert 'selectView("interactive")' in html
    assert '<g class="session-target" data-session-id=' in html
    assert "__SESSION_INVENTORY_SVG__" not in html
    assert "focusDataAccess" in html
    assert 'selectTable("dataAccess")' in html
    assert "No Data Access record is available" in html
    assert 'target.dataset.sessionId === "unknown session id"' in html
    assert 'target.classList.add("is-clickable")' in html
    assert 'row.classList.add("selected-session")' in html
    assert "selectView" in html
    assert 'document.querySelector("body > main")' in html
    assert 'classList.add("is-embedded")' in html
    assert "__EMBED_AUTO_HEIGHT_JS__" not in html

    write_data_explorer_html(explorer_path, static_output=static_path)
    assert explorer_path.read_text(encoding="utf-8") == html


@pytest.mark.parametrize(
    ("kind", "modality"),
    [
    ("animals", ""),
    ("sessions", ""),
    ("dataAccess", "neuropixels"),
    ("dataAccess", "mesoscope"),
    ("dataAccess", "slap2-glutamate"),
    ("dataAccess", "slap2-voltage"),
    ],
)
@pytest.mark.parametrize("visible_count", [0, 1])
def test_data_explorer_csv_exports_match_source_columns(
    kind: str, modality: str, visible_count: int
) -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is required to exercise the browser CSV exporter")
    table = load_publication_table_data()["tables"][kind]
    table["rows"] = table["rows"][:2]
    if kind == "dataAccess":
        table["csvHeaders"].reverse()
        for row in table["rows"]:
            row["csvValues"].reverse()
    table["rows"][-1]["csvValues"][0] = 'quoted, "value"\nsecond line'
    visible_rows = table["rows"][-visible_count:] if visible_count else []
    headers = table["columnViews"][modality] if kind == "dataAccess" else table["csvHeaders"]
    expected_rows = [
    [row["csvValues"][table["csvHeaders"].index(header)] for header in headers]
    for row in visible_rows
    ]
    script = r"""
const fs = require("node:fs");
const vm = require("node:vm");
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const source = fs.readFileSync(process.argv[1], "utf8");
const boundary = source.indexOf("\n  elements.search.addEventListener(");
if (boundary < 0) throw new Error("Cannot locate the viewer event-binding boundary");
const context = {
    document: {
        getElementById(id) {
            if (id === "explorer-data") {
                return {textContent: JSON.stringify({tables: {[input.kind]: input.table}})};
            }
            return id === "modality-filter" ? {value: input.modality} : {};
        },
        querySelectorAll() { return []; },
    },
    inputState: {kind: input.kind, visibleRows: input.visibleRows},
};
const download = vm.runInNewContext(source.slice(0, boundary) + `
    Object.assign(state, inputState);
    updateDownloadLink();
    return elements.download;
})();`, context);
process.stdout.write(JSON.stringify(download));
"""
    result = subprocess.run(
        [node, "-e", script, str(REPO_ROOT / "figure_sources/javascript/data-explorer.js")],
        input=json.dumps(
            {
                "kind": kind,
                "modality": modality,
                "table": table,
                "visibleRows": visible_rows,
            }
        ),
        text=True,
        capture_output=True,
        check=True,
        timeout=10,
    )
    download = json.loads(result.stdout)
    prefix = "data:text/csv;charset=utf-8,"
    assert download["href"].startswith(prefix)
    decoded = urllib.parse.unquote(download["href"][len(prefix):])
    assert decoded.startswith("\ufeff")
    parsed_csv = list(csv.reader(StringIO(decoded.removeprefix("\ufeff"))))
    assert parsed_csv == [headers, *expected_rows]
    suffix = f"{kind}-{modality}" if kind == "dataAccess" else kind
    assert download["download"] == f"openscope-predictive-processing-{suffix}.csv"


def test_data_access_table_uses_modality_specific_columns(tmp_path: Path) -> None:
    headers = (
        "Session ID,Mouse ID,Date,Modality,Context,Dandiset ID,DANDI path,"
        "DANDI link,Source session S3 asset,Spike-sorted S3 asset,CCF S3 asset,"
        "Behavior S3 asset,Behavior videos S3 asset,Motion-corrected S3 asset,"
        "Annotated S3 asset,Processed S3 asset,NWB S3 asset\n"
    )
    rows = (
        "ecephys_1_2026-01-01_00-00-00,1,2026-01-01,Neuropixels,Sequence,"
        "001637,path-a,https://dandi/a,https://s3/source,https://s3/sorted,"
        "INTERNAL,,,,,,https://s3/nwb\n"
        "multiplane-ophys_2_2026-01-02_00-00-00,2,2026-01-02,Mesoscope,Duration,"
        "001768,path-b,https://dandi/b,https://s3/source,,,https://s3/behavior,"
        "https://s3/videos,,,https://s3/processed,https://s3/nwb\n"
        "SLAP2_3_2026-01-03_00-00-00,3,2026-01-03,SLAP2,Sensorimotor,001424,"
        "path-c,https://dandi/c,https://s3/source,,,,,https://s3/motion,"
        "https://s3/annotated,https://s3/processed,https://s3/nwb\n"
    )
    source = tmp_path / "data-access.csv"
    source.write_text(headers + rows, encoding="utf-8")
    provenance = tmp_path / "data-access.provenance.json"
    provenance.write_text(
        json.dumps(
            {
                "rows": 3,
                "source_url": "https://example.org/data-access.csv",
                "vendored_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            }
        ),
        encoding="utf-8",
    )
    table = load_data_access_table(source, provenance)

    assert len(table["rows"]) == 3
    assert {row["modality"] for row in table["rows"]} == {
        "neuropixels", "mesoscope", "slap2"
    }
    assert "CCF S3 asset" in table["columnViews"]["neuropixels"]
    assert "Annotated S3 asset" not in table["columnViews"]["mesoscope"]
    assert table["columnViews"]["slap2"][-5:] == [
        "Source session S3 asset",
        "Motion-corrected S3 asset",
        "Annotated S3 asset",
        "Processed S3 asset",
        "NWB S3 asset",
    ]


def test_slap2_table_modality_uses_intended_green_channel() -> None:
    assert session_table_modality({
        "modality": "slap2",
        "intended_recording_green_channel": "iGluSnFR4f",
    }) == "slap2-glutamate"
    assert session_table_modality({
        "modality": "slap2",
        "intended_recording_green_channel": "ASAP7y",
    }) == "slap2-voltage"
    assert session_table_modality({
        "modality": "slap2",
        "intended_recording_green_channel": "",
    }) == "slap2"


def test_data_access_snapshot_is_source_backed() -> None:
    provenance = json.loads(DATA_ACCESS_PROVENANCE_PATH.read_text(encoding="utf-8"))
    assert hashlib.sha256(DATA_ACCESS_PATH.read_bytes()).hexdigest() == (
        provenance["vendored_sha256"]
    )
    with DATA_ACCESS_PATH.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == provenance["rows"]
    assert all(len(row["Dandiset ID"]) == 6 for row in rows)


def test_data_access_explorer_source_has_required_controls() -> None:
    javascript = (
        Path(__file__).parents[1] / "figure_sources" / "javascript" / "data-explorer.js"
    ).read_text(encoding="utf-8")

    assert '["inventory", "animals", "sessions", "dataAccess"]' in javascript
    assert 'inventory: "Session Inventory"' in javascript
    assert 'dataAccess: "Data Access"' in javascript
    assert 'table.columnViews[elements.modality.value]' in javascript
    assert 'state.kind === "sessions" || state.kind === "dataAccess"' in javascript
    assert 'appendLinks(cell, value, header)' in javascript


def test_experimental_session_snapshot_and_static_figure(tmp_path: Path) -> None:
    provenance = json.loads(
        SESSION_RECORDS_PROVENANCE_PATH.read_text(encoding="utf-8")
    )
    assert hashlib.sha256(SESSION_RECORDS_PATH.read_bytes()).hexdigest() == (
        provenance["vendored_sha256"]
    )

    payload = load_experimental_session_records()
    records = payload["records"]
    assert len(records) == provenance["rows"] == provenance["source_rows"]
    assert {
        modality: sum(record["modality"] == modality for record in records)
        for modality in ("neuropixels", "mesoscope", "slap2")
    } == provenance["modality_rows"]

    svg_path = write_session_inventory_svg(tmp_path / "session-inventory.svg")
    svg = svg_path.read_text(encoding="utf-8")
    assert svg.startswith("<svg ")
    assert 'aria-label="Recording sessions per mouse across three modalities"' in svg
    assert svg.count('class="platform-heading" data-modality=') == 3
    assert svg.count('class="platform-logo"') == 3
    assert '>A</text>' in svg and '>Neuropixels</text>' in svg
    assert '>B</text>' in svg and '>Mesoscope</text>' in svg
    assert '>C</text>' in svg and '>SLAP2</text>' in svg
    assert 'id="session-inventory-legend"' in svg

    session_targets = re.findall(r'<g class="session-target"([^>]*)>', svg)
    assert session_targets
    for attributes in session_targets:
        assert 'data-session-id="' in attributes
        assert 'data-session-type="' in attributes
        assert 'data-qc-tag-labels="' in attributes
        if 'data-session-id="unknown session id"' not in attributes:
            for name in ("data-mouse-id", "data-date", "data-modality"):
                assert f'{name}="' in attributes

    displayed_modalities = set(re.findall(r'data-modality="([^"]+)"', svg))
    assert {
        "neuropixels",
        "mesoscope",
        "slap2-glutamate",
        "slap2-voltage",
    }.issubset(displayed_modalities)

    failed_blocks = re.findall(
        r'<rect class="session-block"[^>]+fill="none" '
        r'stroke="(#[0-9A-F]{6})" stroke-width="2" pointer-events="all"\s*/>',
        svg,
    )
    assert failed_blocks
    assert len(failed_blocks) == svg.count(
        'class="session-qc-outline" data-qc-kind="session-fail"'
    )
    assert set(failed_blocks) == set(SESSION_TYPE_COLORS.values())

    filled_blocks = re.findall(
        r'<rect class="session-block"[^>]+fill="(#[0-9A-F]{6})" '
        r'stroke="(#[0-9A-F]{6})" stroke-width="2"\s*/>',
        svg,
    )
    assert filled_blocks
    assert all(fill == stroke for fill, stroke in filled_blocks)

    qc_tag_labels = re.findall(r'data-qc-tags="([0-9,]+)"', svg)
    assert qc_tag_labels
    assert all(
        numbers == sorted(numbers)
        for label in qc_tag_labels
        for numbers in [[int(number) for number in label.split(",")]]
    )
    marker_numbers = {
        int(number)
        for label in qc_tag_labels
        for number in label.split(",")
    }
    legend = svg[svg.index('id="session-inventory-legend"') :]
    legend_numbers = {int(number) for number in re.findall(r">(\d+)</text>", legend)}
    assert marker_numbers <= legend_numbers

    write_session_inventory_svg(svg_path)
    assert svg_path.read_text(encoding="utf-8") == svg


def test_literature_comparison_is_deterministic(tmp_path: Path) -> None:
    comparison_path = write_literature_comparison_html(
        tmp_path / "literature-comparison.html"
    )
    html = comparison_path.read_text(encoding="utf-8")

    assert 'id="literature-comparison"' in html
    assert "Compare parameter" in html
    assert "Study profile" in html
    assert "Attinger et al 2017" in html
    assert "Westerberg et al 2025" in html
    assert "Download visible rows as CSV" in html
    assert 'document.querySelector("body > main")' in html
    assert 'classList.add("is-embedded")' in html
    assert "__EMBED_AUTO_HEIGHT_JS__" not in html
    assert "__LITERATURE_" not in html

    write_literature_comparison_html(comparison_path)
    assert comparison_path.read_text(encoding="utf-8") == html


def test_behavior_excerpts_are_source_backed_and_synchronized() -> None:
    payload = load_behavior_excerpts(BEHAVIOR_EXCERPTS_PATH)
    expected_video_times = {
        "neuropixels": {
            "behavior": (443.49, 448.49),
            "face": (442.953, 447.953),
            "eye": (443.18, 448.18),
        },
        "mesoscope": {
            "behavior": (429.922, 434.922),
            "face": (429.185, 434.185),
            "eye": (429.521, 434.521),
            "nose": (428.857, 433.857),
        },
        "slap2": {
            "body": (841.285, 846.812),
            "face": (833.228, 838.703),
            "eye": (828.016, 833.456),
        },
    }

    def video_time_at(time_map: list[list[float]], local_time: float) -> float:
        for first, second in zip(time_map[:-1], time_map[1:], strict=True):
            if first[0] <= local_time <= second[0]:
                fraction = (local_time - first[0]) / (second[0] - first[0])
                return first[1] + fraction * (second[1] - first[1])
        raise AssertionError(f"No frame-map interval covers {local_time}")

    assert [session["id"] for session in payload["sessions"]] == [
        "neuropixels",
        "mesoscope",
        "slap2",
    ]
    assert [session["event"]["trialNumber"] for session in payload["sessions"]] == [
        1070,
        1070,
        112,
    ]
    assert {session["traceUnit"] for session in payload["sessions"]} == {"cm/s"}
    assert {session["traceLabel"] for session in payload["sessions"]} == {
        "Running speed"
    }
    for session in payload["sessions"]:
        assert len(session["trace"]) == 321
        assert session["trace"][0][0] == 0.0
        assert session["trace"][-1][0] == payload["durationSeconds"]
        assert session["event"]["time"] == 5.0
        assert any(
            row["start"] <= session["event"]["time"] <= row["end"]
            for row in session["stimulus"]
        )
        assert all(
            camera["url"].startswith(
                "https://aind-open-data.s3.us-west-2.amazonaws.com/"
            )
            for camera in session["cameras"]
        )
        for camera in session["cameras"]:
            if session["id"] in {"neuropixels", "mesoscope"}:
                assert camera["timing"]["clock"] == "NI-DAQ sync"
                assert camera["timing"]["clockRateHz"] == 100_000.0
                assert camera["timing"]["encodedRateHz"] == 60.0
                assert camera["timing"]["leadingMetadataFrames"] == 1
                assert "syncLine" in camera["timing"]
            else:
                assert camera["timing"] == {
                    "clock": "Harp CameraFrameTime",
                    "encodedRateHz": 30.0,
                    "leadingMetadataFrames": 0,
                    "reportedDroppedFrames": 0,
                }
            expected_start, expected_event = expected_video_times[session["id"]][
                camera["id"]
            ]
            assert video_time_at(camera["timeMap"], 0.0) == pytest.approx(
                expected_start, abs=0.002
            )
            assert video_time_at(camera["timeMap"], 5.0) == pytest.approx(
                expected_event, abs=0.002
            )
        assert all(
            camera["timeMap"][0][0] <= 0
            and camera["timeMap"][-1][0] >= payload["durationSeconds"]
            and all(
                current[0] > previous[0] and current[1] > previous[1]
                for previous, current in zip(
                    camera["timeMap"][:-1], camera["timeMap"][1:], strict=True
                )
            )
            for camera in session["cameras"]
        )
        assert all(
            source.get("sha256") or source.get("etag")
            for source in session["sources"]
        )


def test_behavior_viewer_is_deterministic(tmp_path: Path) -> None:
    static_path = tmp_path / "synchronized-behavior.svg"
    viewer_path = write_behavior_viewer_html(
        tmp_path / "behavior-viewer.html",
        static_output=static_path,
    )
    html = viewer_path.read_text(encoding="utf-8")

    assert 'id="behavior-viewer"' in html
    assert "Neuropixels" in html
    assert "Mesoscope" in html
    assert "SLAP2" in html
    assert html.count('"logo":"data:image/png;base64,') == 3
    assert 'className = "modality-logo"' in html
    assert 'button.append(logo, session.label)' in html
    assert "820459" in html
    assert "832700" in html
    assert "796630" in html
    assert "aind-open-data.s3.us-west-2.amazonaws.com" in html
    assert 'data-view="interactive"' in html
    assert 'data-view="static"' in html
    assert 'id="static-view"' in html
    assert "media/behavior-viewer/synchronized-behavior.svg" in html
    assert "selectView" in html
    assert "Wheel recording trace with synchronized playback cursor" in html
    assert 'id="running-summary-canvas"' not in html
    assert "runningStatistics" not in html
    assert "drawRunningSummary" not in html
    assert "Control versus context-block running" not in html
    assert "videoTimeAt" in html
    assert "localTimeAt" in html
    assert html.count('id="play-toggle"') == 1
    assert 'id="stage-play"' not in html
    assert "stagePlay" not in html
    assert 'document.querySelector("body > main")' in html
    assert 'classList.add("is-embedded")' in html
    assert 'document.documentElement.style.overflow = "hidden"' in html
    assert 'addEventListener("resize", syncHeight)' in html
    assert "@media (max-width: 560px)" in html
    assert 'id="alignment-label"' not in html
    assert "offsetSeconds" not in html
    for label, color in {
        "Sensorimotor mismatch": "#283185",
        "Standard oddball": "#22bcad",
        "Sequence mismatch": "#b16027",
        "Duration mismatch": "#ccaf2d",
    }.items():
        assert f'"{label}": "{color}"' in html
    assert "#3157b7" not in html
    assert "#008f80" not in html
    assert "__EMBED_AUTO_HEIGHT_JS__" not in html
    assert "__BEHAVIOR_" not in html
    copied_static = tmp_path / "media" / "behavior-viewer" / static_path.name
    assert copied_static.read_bytes() == static_path.read_bytes()

    write_behavior_viewer_html(viewer_path, static_output=static_path)
    assert viewer_path.read_text(encoding="utf-8") == html


def test_eye_tracking_snapshot_is_source_backed() -> None:
    payload = load_eye_tracking_excerpts()

    assert payload["version"] == 3
    assert payload["durationSeconds"] == 16.0
    assert [session["id"] for session in payload["sessions"]] == [
        "neuropixels",
        "mesoscope",
        "slap2",
    ]
    assert [session["subject"] for session in payload["sessions"]] == [
        "834687",
        "839909",
        "828409",
    ]
    assert [session["context"] for session in payload["sessions"]] == [
        "Neuropixels example",
        "Mesoscope example",
        "SLAP2 example",
    ]
    for session in payload["sessions"]:
        assert set(session["fits"]) == {"pupil", "corneal_reflection", "ellipse"}
        assert [session["fits"][fit_id]["label"] for fit_id in (
            "pupil",
            "corneal_reflection",
            "ellipse",
        )] == ["Pupil", "Corneal reflection", "Eye ellipse"]
        for fit in session["fits"].values():
            assert fit["sampleFields"] == [
                "time", "x", "y", "width", "height", "area", "angle", "blink"
            ]
            assert len(fit["samples"]) >= 390
            assert fit["samples"][0][0] <= 0.04
            assert fit["samples"][-1][0] >= 15.95
            assert any(sample[-1] for sample in fit["samples"])
            reference = fit["fieldReference"]
            assert 0 <= reference["medianX"] < reference["frameWidth"]
            assert 0 <= reference["medianY"] < reference["frameHeight"]
            assert reference["areaLow"] < reference["areaHigh"]
            assert reference["validNonblinkSamples"] > 80_000
        assert session["camera"]["id"] == "eye"
        assert session["camera"]["timeMap"][0][0] <= 0
        assert session["camera"]["timeMap"][-1][0] >= payload["durationSeconds"]
        assert all(
            source.get("sha256") or source.get("etag") or source.get("asset_id")
            for source in session["sources"]
        )
    assert EYE_TRACKING_EXCERPTS_PATH.stat().st_size < 4_000_000


def test_eye_tracking_viewer_is_deterministic(tmp_path: Path) -> None:
    static_path = tmp_path / "synchronized-eye-tracking.svg"
    viewer_path = write_eye_tracking_viewer_html(
        tmp_path / "eye-tracking-viewer.html",
        static_output=static_path,
    )
    html = viewer_path.read_text(encoding="utf-8")

    assert 'id="eye-tracking-viewer"' in html
    assert 'id="eye-video"' in html
    assert 'id="stimulus-canvas"' not in html
    assert "drawStimulus" not in html
    assert 'id="processed-eye-video"' in html
    assert 'id="eye-overlay"' in html
    assert 'id="pupil-trace"' in html
    assert 'id="overlay-key"' in html
    assert 'id="cleaning-toggle"' in html
    assert "SLAP2" in html
    assert "Corneal reflection" in html
    assert "Eye ellipse" in html
    assert "fieldReference" in html
    assert "sampleBounds" not in html
    assert "Selected eye-fit area traces with blink intervals" in html
    assert "Likely blink" in html
    assert "drawOverlay" in html
    assert "cleanedSession" in html
    assert "updateCleaningMode" in html
    assert "blinkIntervals" in html
    assert 'data-view="static"' in html
    assert 'id="static-view"' in html
    assert "synchronized-eye-tracking.svg" in html
    assert "videoTimeAt" in html
    assert "localTimeAt" in html
    assert html.count('id="play-toggle"') == 1
    assert 'id="stage-play"' not in html
    assert "stagePlay" not in html
    assert '<section class="session-metadata"' in html
    assert html.index('id="pupil-trace"') < html.index('class="session-metadata"')
    assert html.index('class="session-metadata"') < html.index('id="source-links"')
    assert "aind-open-data.s3.us-west-2.amazonaws.com" in html
    assert 'document.querySelector("body > main")' in html
    assert "@media (max-width: 760px)" in html
    assert "__EYE_TRACKING_" not in html
    assert "__EMBED_AUTO_HEIGHT_JS__" not in html
    copied_static = tmp_path / "media" / "eye-tracking-viewer" / static_path.name
    assert copied_static.read_bytes() == static_path.read_bytes()

    write_eye_tracking_viewer_html(viewer_path, static_output=static_path)
    assert viewer_path.read_text(encoding="utf-8") == html


def test_eye_tracking_static_figure_is_source_backed(tmp_path: Path) -> None:
    output = write_eye_tracking_static_svg(tmp_path / "synchronized-eye-tracking.svg")
    svg = output.read_text(encoding="utf-8")

    assert "Synchronized eye-tracking signals across recording modalities" in svg
    assert 'class="oddball-period"' not in svg
    assert svg.count('class="blink-period"') == 84
    assert svg.count("X position") == 3
    assert svg.count("Y position") == 3
    assert svg.count("Pupil area") == 3
    for label, subject in (
        ("Neuropixels", "834687"),
        ("Mesoscope", "839909"),
        ("SLAP2", "828409"),
    ):
        assert label in svg
        assert f"mouse {subject}" in svg

    write_eye_tracking_static_svg(output)
    assert output.read_text(encoding="utf-8") == svg


def test_behavior_static_figure_is_source_backed(tmp_path: Path) -> None:
    provenance = json.loads(
        BEHAVIOR_STATIC_FRAME_PROVENANCE_PATH.read_text(encoding="utf-8")
    )
    assert provenance["version"] == 2
    assert provenance["behavior_excerpts_sha256"] == hashlib.sha256(
        BEHAVIOR_EXCERPTS_PATH.read_bytes()
    ).hexdigest()
    assert provenance["running_statistics_sha256"] == hashlib.sha256(
        RUNNING_STATISTICS_PATH.read_bytes()
    ).hexdigest()
    assert provenance["local_time_seconds"] == 8.0
    assert len(provenance["frames"]) == 10
    assert {
        modality: sum(record["modality"] == modality for record in provenance["frames"])
        for modality in ("neuropixels", "mesoscope", "slap2")
    } == {"neuropixels": 3, "mesoscope": 4, "slap2": 3}
    for record in provenance["frames"]:
        frame_path = BEHAVIOR_STATIC_FRAME_DIR / record["asset_path"]
        assert hashlib.sha256(frame_path.read_bytes()).hexdigest() == record[
            "output_sha256"
        ]
        assert record["source_etag"]
        assert record["source_content_length"] > 0
        assert record["mouse_id"]
        assert record["source_session_id"]
        assert record["decoded_video_time_seconds"] >= record[
            "target_video_time_seconds"
        ]
        contrast = record["display_contrast"]
        assert contrast["method"] == "luminance percentile stretch with adaptive gamma"
        assert contrast["low_percentile"] == 1.0
        assert contrast["high_percentile"] == 99.0
        assert contrast["target_median"] == 0.35
        assert 0 <= contrast["low_value"] < contrast["high_value"] <= 255
        assert 0.35 <= contrast["gamma"] <= 1.0

    svg_path = write_behavior_static_svg(tmp_path / "synchronized-behavior.svg")
    svg = svg_path.read_text(encoding="utf-8")
    statistics_payload = load_running_statistics()
    assert 'width="1800" height="1310"' in svg
    assert svg.count("data:image/jpeg;base64,") == 10
    assert svg.count("data:image/png;base64,") == 3
    assert svg.count('class="platform-heading" data-modality=') == 3
    assert_modality_title_scale(svg)
    assert svg.count('class="platform-logo"') == 3
    assert svg.count('width="54" height="54"') == 3
    assert svg.count('class="behavior-camera-card" data-modality="neuropixels"') == 3
    assert svg.count('class="behavior-camera-card" data-modality="mesoscope"') == 4
    assert svg.count('class="behavior-camera-card" data-modality="slap2"') == 3
    assert "camera stills: 8 s in synchronized excerpts" not in svg
    assert "Full-session running profile" not in svg
    assert "camera streams" not in svg
    assert svg.count('class="running-profile"') == 3
    assert 'class="running-profile-block"' not in svg
    assert svg.count('class="running-profile-boundary"') == 21
    assert svg.count('class="running-time-axis-title"') == 3
    assert svg.count('class="running-speed-axis-title"') == 3
    assert 'font-family="IBM Plex Mono, monospace"' not in svg
    root = ElementTree.fromstring(svg)
    namespace = {"svg": "http://www.w3.org/2000/svg"}
    examples = root.findall("svg:g[@class='example-running-panel']", namespace)
    headings = root.findall("svg:g[@class='platform-heading']/svg:text", namespace)
    assert [heading.text for heading in headings if heading.get("class") != "modality-title"] == (
        list("ABC")
    )
    assert [example.get("data-panel") for example in examples] == list("DEF")
    assert [example.find("svg:text", namespace).text for example in examples] == list("DEF")
    summary = root.find("svg:g[@class='running-summary']", namespace)
    assert summary.get("data-panel") == "G"
    assert summary.find("svg:text[@class='running-panel-label']", namespace).text == "G"
    summary_offset = float(summary.get("transform").split()[1].rstrip(")"))
    profile_bottom = max(
        float(label.get("y"))
        for label in root.findall(".//svg:text[@class='running-time-axis-title']", namespace)
    )
    summary_top = min(float(rect.get("y")) for rect in summary.findall("svg:rect", namespace))
    assert 20 <= summary_offset + summary_top - profile_bottom <= 30
    for example in examples:
        assert ">Std</text>" not in ElementTree.tostring(example, encoding="unicode")
        labels = example.findall(".//svg:text[@class='running-block-label']", namespace)
        assert [label.text for label in labels] == [
            "C1", "Context", "C1", "C2", "C3", "C4", "Movie", "RF",
        ]
        boundaries = example.findall(".//svg:line[@class='running-profile-boundary']", namespace)
        assert len(boundaries) == 7
    for modality in ("neuropixels", "mesoscope", "slap2"):
        cards = root.findall(f"svg:g[@class='behavior-camera-card'][@data-modality='{modality}']",
                             namespace)
        assert {card.get("data-grid-column") for card in cards} == {"0", "1"}
        assert {card.get("data-grid-row") for card in cards} == {"0", "1"}
    for line in root.findall(".//svg:line[@class='running-profile-boundary']", namespace):
        assert line.get("stroke-dasharray") == "5 5"
    assert "Wheel encoder velocity (counts/s)" not in svg
    assert "Average running speed across blocks" not in svg
    assert svg.count('class="running-summary-plot" data-shared-y-axis="true"') == 1
    assert '<g class="running-summary" data-panel="G" transform="translate(0 220)">' in svg
    assert 'class="running-panel-label"' in svg
    assert svg.count('class="running-block-header"') == 0
    assert 'class="running-block-region"' not in svg
    assert svg.count('class="running-summary-boundary"') == 7
    assert svg.count('class="running-block-axis-title"') == 1
    assert svg.count("Mean speed (cm/s)") == 1
    assert "forward" not in svg.lower()
    axis_title = re.search(r'<text class="running-y-axis-title"[^>]*>', svg)
    assert axis_title is not None
    assert 'transform="rotate(' in axis_title.group()
    assert svg.count('class="running-block-mean"') == 24
    assert svg.count('class="running-block-point"') == len(
        statistics_payload["mouse_block"]
    )
    for modality, color in {
        "neuropixels": "#4B79C6",
        "mesoscope": "#14866C",
        "slap2": "#168EA0",
    }.items():
        assert len(
            re.findall(
                rf'class="running-block-mean" data-block="[^"]+" '
                rf'data-modality="{modality}"[^>]+fill="{color}"',
                svg,
            )
        ) == 8
    profiles = {
        profile["modality"]: profile
        for profile in statistics_payload["example_profiles"]
    }
    for record in provenance["frames"]:
        assert record["mouse_id"] == profiles[record["modality"]]["mouse_id"]
        assert record["source_session_id"] == profiles[record["modality"]][
            "source_session_id"
        ]


def test_running_statistics_are_source_backed_and_mouse_aggregated() -> None:
    payload = load_running_statistics()

    assert payload["version"] == 2
    assert payload["sample_rate_hz"] == 20
    assert payload["threshold_cm_s"] == 1.0
    assert payload["source_session_records"]["sha256"] == hashlib.sha256(
        SESSION_RECORDS_PATH.read_bytes()
    ).hexdigest()
    assert [context["id"] for context in payload["contexts"]] == [
        "sensorimotor",
        "standard",
        "sequence",
        "duration",
    ]
    calibration = payload["calibration"]["slap2"]
    assert calibration["counts_per_revolution"] == 8192
    assert calibration["wheel_radius_cm"] == 8.255
    assert calibration["subject_position"] == pytest.approx(2 / 3)
    assert "37ce6471824c5f76b18820e429c7d8fd69352f0a" in calibration["source_url"]

    sessions = payload["sessions"]
    summaries = payload["mouse_context"]
    mouse_blocks = payload["mouse_block"]
    coverage = payload["coverage"]
    profiles = payload["example_profiles"]
    expected_blocks = [
        "standard",
        "context",
        "standard_repeat",
        "sequence",
        "jitter",
        "open_loop",
        "movie",
        "rf",
    ]
    assert {record["modality"] for record in sessions} == {
        "neuropixels",
        "mesoscope",
        "slap2",
    }
    assert len(coverage) == 12
    assert sum(record["included_sessions"] for record in coverage) == len(sessions)
    assert sum(record["included_mice"] for record in coverage) == len(summaries)
    assert len(mouse_blocks) % 8 == 0
    assert {(record["modality"], record["block"]) for record in mouse_blocks} == {
        (modality, block)
        for modality in ("neuropixels", "mesoscope", "slap2")
        for block in expected_blocks
    }
    assert [record["modality"] for record in profiles] == [
        "neuropixels",
        "mesoscope",
        "slap2",
    ]
    assert all(profile["bin_seconds"] == 5 for profile in profiles)
    assert all(4200 < profile["duration_seconds"] < 4400 for profile in profiles)
    assert all(len(profile["points"]) > 800 for profile in profiles)
    assert all(
        [block["id"] for block in profile["blocks"]] == expected_blocks
        for profile in profiles
    )
    assert all(record["duration_seconds"] > 60 * 60 for record in sessions)
    assert all(0 <= record["running_fraction"] <= 1 for record in sessions)
    assert all(0 <= record["mean_forward_speed_cm_s"] < 100 for record in sessions)
    assert all(
        [block["id"] for block in record["blocks"]] == expected_blocks
        for record in sessions
    )
    assert all(
        0 <= record["control_mean_forward_speed_cm_s"] < 100
        and 0 <= record["context_mean_forward_speed_cm_s"] < 100
        for record in sessions
    )

    for session in sessions:
        source = session["source"]
        if session["modality"] == "slap2":
            assert source["encoder"]["etag"]
            assert len(source["encoder"]["sha256"]) == 64
            assert source["device"]["etag"]
            assert source["pulse_do0"]["etag"]
            assert source["pulse_do2"]["etag"]
            assert source["stimulus"]["etag"]
        else:
            assert source["asset_id"]
            assert source["size"] > 0
            assert source["download_url"].endswith("/download/")

    for summary in summaries:
        matching = [
            session
            for session in sessions
            if session["modality"] == summary["modality"]
            and session["mouse_id"] == summary["mouse_id"]
            and session["context"] == summary["context"]
        ]
        assert len(matching) == summary["session_count"]
        assert sorted(record["source_session_id"] for record in matching) == summary[
            "source_session_ids"
        ]
        assert summary["mean_forward_speed_cm_s"] == pytest.approx(
            sum(record["mean_forward_speed_cm_s"] for record in matching)
            / len(matching),
            abs=1e-4,
        )
        assert summary["running_fraction"] == pytest.approx(
            sum(record["running_fraction"] for record in matching) / len(matching),
            abs=1e-6,
        )
        assert summary["control_mean_forward_speed_cm_s"] == pytest.approx(
            sum(record["control_mean_forward_speed_cm_s"] for record in matching)
            / len(matching),
            abs=1e-4,
        )
        assert summary["context_mean_forward_speed_cm_s"] == pytest.approx(
            sum(record["context_mean_forward_speed_cm_s"] for record in matching)
            / len(matching),
            abs=1e-4,
        )

    for summary in mouse_blocks:
        matching = [
            session
            for session in sessions
            if session["modality"] == summary["modality"]
            and session["mouse_id"] == summary["mouse_id"]
        ]
        assert len(matching) == summary["session_count"]
        assert summary["mean_forward_speed_cm_s"] == pytest.approx(
            sum(
                record["block_mean_forward_speed_cm_s"][summary["block"]]
                for record in matching
            )
            / len(matching),
            abs=1e-4,
        )


def test_neural_excerpts_are_source_backed_and_aligned() -> None:
    assert hashlib.sha256(NEURAL_EXCERPTS_PATH.read_bytes()).hexdigest() == (
        "d9c5e84a3417c44ec6a929763e59bb61db20f2ff7bc3a7a55b3bbaa32b6f99d8"
    )
    payload = load_neural_excerpts(NEURAL_EXCERPTS_PATH)

    assert [session["id"] for session in payload["sessions"]] == [
        "neuropixels",
        "mesoscope",
        "slap2",
    ]
    assert [session["viewType"] for session in payload["sessions"]] == [
        "heatmap",
        "movie",
        "movie",
    ]
    assert [len(session["options"]) for session in payload["sessions"]] == [6, 8, 4]
    assert [session["signalUnit"] for session in payload["sessions"]] == [
        "uV",
        "detector counts",
        "detector counts",
    ]
    assert payload["sessions"][0]["session"] == "ecephys_830846_2026-03-09_10-32-54"
    assert payload["sessions"][0]["subject"] == "830846"
    assert payload["sessions"][0]["context"] == "Sequence mismatch"
    assert payload["sessions"][0]["event"] == {
        "label": "Sequence omission",
        "time": 0.0,
        "trialNumber": 549,
    }
    for session in payload["sessions"]:
        assert session["event"]["time"] == 0.0
        assert any(row["start"] <= 0 <= row["end"] for row in session["stimulus"])
    for option in payload["sessions"][0]["options"]:
        assert (option["rows"], option["columns"]) == (96, 3000)
        assert len(base64.b64decode(option["dataBase64"])) == 288_000
        assert (option["depthMinUm"], option["depthMaxUm"]) == (0.0, 3800.0)
        assert option["nativeSampleRateHz"] == 30_000.0
        assert option["sourceChannels"] == list(range(380, -1, -4))
        assert option["timeStartSeconds"] <= -0.0499
        assert option["timeEndSeconds"] >= 0.0498
        assert "apDataBase64" not in option
        assert option["anatomySegments"][0]["startRow"] == 0
        assert option["anatomySegments"][-1]["endRow"] == 96
        assert all(
            current["endRow"] == following["startRow"]
            for current, following in zip(
                option["anatomySegments"][:-1],
                option["anatomySegments"][1:],
                strict=True,
            )
        )
    assert [
        len(option["anatomySegments"])
        for option in payload["sessions"][0]["options"]
    ] == [17, 18, 21, 19, 13, 13]
    assert [
        segment["label"]
        for segment in payload["sessions"][0]["options"][0]["anatomySegments"]
    ] == [
        "void",
        "MOs1",
        "MOs2/3",
        "MOs5",
        "ACAd5",
        "ACAd6a",
        "ACAv6a",
        "ACAv5",
        "ACAv6a",
        "cing",
        "ccb",
        "LSc",
        "fi",
        "V3",
        "sm",
        "TH",
        "IAD",
    ]
    assert payload["sessions"][0]["options"][2]["anatomyLabel"] == (
        "VISp L1–L6a · CA1–CA3 / DG · LGd / VPM"
    )
    movie_options = [
        option for session in payload["sessions"][1:] for option in session["options"]
    ]
    assert [
        (option["id"], option["imagingDepthUm"], option["channel"])
        for option in payload["sessions"][1]["options"]
    ] == [
        ("visp_0", 152, 2),
        ("visp_1", 300, 1),
        ("visp_2", 49, 2),
        ("visp_3", 402, 1),
        ("visl_4", 149, 2),
        ("visl_5", 300, 1),
        ("visl_6", 50, 2),
        ("visl_7", 404, 1),
    ]
    assert [option["targetLayer"] for option in payload["sessions"][1]["options"]] == [
        "L2/3",
        "L4",
        "L1",
        "L5",
        "L2/3",
        "L4",
        "L1",
        "L5",
    ]
    assert {
        option["micronsPerPixel"] for option in payload["sessions"][1]["options"]
    } == {0.78}
    assert [option["measurement"] for option in payload["sessions"][2]["options"]] == [
        "iGluSnFR4f",
        "RCaMP3",
        "iGluSnFR4f",
        "RCaMP3",
    ]
    assert [
        option["remoteFocusDepthBelowPiaUm"]
        for option in payload["sessions"][2]["options"]
    ] == [91.0, 91.0, 123.75, 123.75]
    assert {
        option["micronsPerPixel"] for option in payload["sessions"][2]["options"]
    } == {0.25}
    slap2_options = payload["sessions"][2]["options"]
    assert {
        (
            option["frameWidth"],
            option["frameHeight"],
            option["spatialDownsampleFactor"],
            option["spriteEncoding"],
        )
        for option in slap2_options
    } == {(400, 640, 2, "lossless WebP")}
    assert {
        (
            option["nativeWidth"],
            option["nativeHeight"],
            option["displayWidth"],
            option["displayHeight"],
            option["storedWidth"],
            option["storedHeight"],
            option["displayTransform"],
        )
        for option in slap2_options
    } == {(1280, 800, 800, 1280, 1280, 800, "transpose-for-publication")}
    assert {option["fastScanAxis"] for option in slap2_options} == {"vertical"}
    for green_option, red_option in zip(
        slap2_options[0::2], slap2_options[1::2], strict=True
    ):
        assert green_option["frameTimes"] == red_option["frameTimes"]
        assert green_option["compositeAssetPath"] == red_option["compositeAssetPath"]
        assert (
            green_option["compositeSheetSha256"]
            == red_option["compositeSheetSha256"]
        )
        composite_asset = NEURAL_MEDIA_DIR / Path(
            green_option["compositeAssetPath"]
        ).name
        assert hashlib.sha256(composite_asset.read_bytes()).hexdigest() == (
            green_option["compositeSheetSha256"]
        )
    assert len(movie_options) == 12
    for option in movie_options:
        assert option["frameTimes"][0] <= -0.9
        assert option["frameTimes"][-1] >= 2.89
        assert len(option["frameTimes"]) == option["frameCount"]
        asset = NEURAL_MEDIA_DIR / Path(option["assetPath"]).name
        assert hashlib.sha256(asset.read_bytes()).hexdigest() == option["sheetSha256"]
    slap2_ranges = [
        source
        for source in payload["sessions"][2]["sources"]
        if "rangeSha256" in source
    ]
    assert [source["trialNumber"] for source in slap2_ranges] == [26, 26]
    assert [source["rangeStop"] - source["rangeStart"] for source in slap2_ranges] == [
        40_649_112,
        46_698_496,
    ]


def test_neural_excerpts_require_anatomical_context(tmp_path: Path) -> None:
    payload = json.loads(NEURAL_EXCERPTS_PATH.read_text(encoding="utf-8"))
    payload["sessions"][0]["options"][0]["anatomyLabel"] = " "
    snapshot_path = tmp_path / "raw-neural-excerpts.json"
    snapshot_path.write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(RuntimeError, match="lacks anatomical context"):
        load_neural_excerpts(snapshot_path)


def test_neural_viewer_is_deterministic(tmp_path: Path) -> None:
    static_path = tmp_path / "raw-neural-recordings.svg"
    viewer_path = write_neural_viewer_html(
        tmp_path / "neural-viewer.html",
        static_output=static_path,
    )
    html = viewer_path.read_text(encoding="utf-8")

    assert 'id="segmentation-viewer"' in html
    assert 'id="source-canvas"' in html
    assert 'id="source-select"' in html
    assert 'id="background-intensity"' in html
    assert 'id="movie-playhead"' in html
    assert 'id="movie-play"' in html
    assert 'id="segmentation-toggle"' in html
    assert 'id="filter-select"' in html
    assert 'id="activity-chart"' in html
    assert 'data-image-mode="registered"' in html
    assert 'data-image-mode="raw"' in html
    assert 'data-image-mode="reference"' in html
    assert 'data-view="interactive"' in html
    assert 'data-view="static"' in html
    assert 'id="static-view"' in html
    assert "media/neural-viewer/raw-neural-recordings.svg" in html
    assert "max-width: 900px" not in html
    assert "max-width: 1200px" not in html
    assert "function movieRecord()" in html
    assert "function animateMovie(timestamp)" in html
    assert "function nearestMovieFrame(times, target)" in html
    assert "state.showSegmentation" in html
    assert "selectView" in html
    assert "Registered movie time (s)" in html
    assert "Raw movie time (s)" in html
    assert "Excerpt time (ms)" not in html
    assert "Probe length from tip (µm)" in html
    assert "Time from event onset" not in html
    assert "aligned to event onset" not in html
    assert "event-tick" not in html
    assert "xForExcerptTime" not in html
    assert '"event":' not in html
    assert '"stimulus":' not in html
    assert '"alignment":' not in html
    assert "Neuropixels" in html
    assert "Mesoscope" in html
    assert "SLAP2" in html
    assert html.count('"logo":"data:image/png;base64,') == 3
    assert 'class="modality-logo"' in html
    assert '"20 ms"' in html
    assert "colorbarX" not in html
    assert "CCF area" in html
    assert "anatomySegments" in html
    assert "drawProbeAnatomy(plot)" in html
    assert "function drawScaleBar(rect)" in html
    assert "LFP" not in html.partition('<script id="segmentation-data"')[0]
    assert "apDataBase64" not in html
    assert "raw.displayWidth || raw.nativeWidth" in html
    assert "rawDataBase64" in html
    assert "mesoscope-visp-0.webp" in html
    assert "rawExcerptSha256" in html
    assert 'document.querySelector("body > main")' in html
    assert 'id="signal-summary"' not in html
    assert "event-key" not in html
    assert "drawStimulusTrack" not in html
    assert "__SEGMENTATION_" not in html
    assert "__EMBED_AUTO_HEIGHT_JS__" not in html
    copied_media = tmp_path / "media" / "neural-viewer"
    assert len(list(copied_media.glob("*.webp"))) == 14
    assert (copied_media / "slap2-dmd1-composite.webp").is_file()
    assert (copied_media / "slap2-dmd2-composite.webp").is_file()
    registered = tmp_path / "media/segmentation-movies"
    assert len(list(registered.glob("*.webp"))) == 14
    assert not (tmp_path / "media/segmentation-viewers/raw-neural-recordings.svg").exists()
    assert (copied_media / static_path.name).read_bytes() == static_path.read_bytes()

    write_neural_viewer_html(viewer_path, static_output=static_path)
    assert viewer_path.read_text(encoding="utf-8") == html


def test_slap2_acquisition_bands_are_source_backed(tmp_path: Path) -> None:
    payload = load_neural_excerpts()
    raw_session = next(session for session in payload["sessions"] if session["id"] == "slap2")
    records = load_slap2_acquisition_bands(payload)
    assert len(records) == 2
    for record in records.values():
        assert record["regionCount"] == 6
        assert record["maskSha256"]
        assert record["referenceProjectionSha256"]
        reference = np.asarray(Image.open(REPO_ROOT / "figure_sources" /
                                         record["referenceImage"]["assetPath"]))
        assert np.array_equal(reference[..., 0], reference[..., 1])
        assert np.array_equal(reference[..., 1], reference[..., 2])
        overlay = np.asarray(Image.open(REPO_ROOT / "figure_sources" /
                                       record["bandOverlay"]["assetPath"]))
        marked = overlay[..., 3] > 0
        assert 0 < marked.sum() < marked.size / 4
        assert np.all(overlay[marked, :3] == [37, 170, 225])
        assert np.all(overlay[marked, 3] == 150)
        raw_preview = np.asarray(
            Image.open(NEURAL_STATIC_FRAME_DIR / f"slap2-{record['optionId']}.png").convert("RGB")
        )
        sampled = (raw_preview[..., 0] != raw_preview[..., 2]) | (
            raw_preview[..., 1] != raw_preview[..., 2]
        )
        assert sampled.any()
        assert not np.any(sampled & ~marked)
        raw_option = next(
            option for option in raw_session["options"]
            if option["id"] == f"{record['plane'].lower()}-detector-1"
        )
        with Image.open(NEURAL_MEDIA_DIR / Path(raw_option["compositeAssetPath"]).name) as sheet:
            assert raw_option["frameCount"] == 60
            for frame_index in range(raw_option["frameCount"]):
                left = frame_index % raw_option["sheetColumns"] * raw_option["frameWidth"]
                top = frame_index // raw_option["sheetColumns"] * raw_option["frameHeight"]
                frame = np.asarray(sheet.crop((
                    left, top, left + raw_option["frameWidth"], top + raw_option["frameHeight"]
                )).convert("RGB"))
                samples = (frame[..., 0] != frame[..., 2]) | (frame[..., 1] != frame[..., 2])
                assert samples.shape == marked.shape
                assert not np.any(samples & ~marked)

    snapshot = json.loads(
        (REPO_ROOT / "figure_sources/data/slap2-acquisition-bands.json").read_text()
    )
    snapshot["planes"][0]["sources"][0]["sha256"] = "0" * 64
    bad_path = tmp_path / "bad-bands.json"
    bad_path.write_text(json.dumps(snapshot), encoding="utf-8")
    with pytest.raises(RuntimeError, match="geometry or sources changed"):
        load_slap2_acquisition_bands(payload, bad_path)


def test_static_calcium_examples_prefer_sustained_transients_without_changing_samples() -> None:
    from openscope_p3_publication.figures import static_segmentation_trace_indices

    noise = [float(index % 2 * 2 - 1) for index in range(100)]
    transient = [0.0] * 100
    transient[20:25] = [8, 8, 6, 4, 2]
    isolated = [0.0] * 100
    isolated[30] = 100
    rows = [noise, transient, isolated]
    original = [row.copy() for row in rows]
    assert static_segmentation_trace_indices(rows, count=1, prefer_clean_transients=True) == [1]
    assert rows == original


def test_neural_static_figure_is_source_backed(tmp_path: Path) -> None:
    provenance = json.loads(
        NEURAL_STATIC_FRAME_PROVENANCE_PATH.read_text(encoding="utf-8")
    )
    assert provenance["version"] == 2
    assert provenance["raw_neural_excerpts_sha256"] == hashlib.sha256(
        NEURAL_EXCERPTS_PATH.read_bytes()
    ).hexdigest()
    assert len(provenance["frames"]) == 10
    assert {
        (record["modality"], record["option_id"])
        for record in provenance["frames"]
    } == {
        ("mesoscope", "visp_0"),
        ("mesoscope", "visp_1"),
        ("mesoscope", "visp_2"),
        ("mesoscope", "visp_3"),
        ("mesoscope", "visl_4"),
        ("mesoscope", "visl_5"),
        ("mesoscope", "visl_6"),
        ("mesoscope", "visl_7"),
        ("slap2", "dmd1-composite"),
        ("slap2", "dmd2-composite"),
    }
    for record in provenance["frames"]:
        frame_path = NEURAL_STATIC_FRAME_DIR / record["asset_path"]
        assert hashlib.sha256(frame_path.read_bytes()).hexdigest() == record[
            "output_sha256"
        ]
        if record["modality"] == "mesoscope":
            contrast = record["display_contrast"]
            assert contrast["method"] == "max-channel hue-preserving linear stretch"
            assert contrast["low_percentile"] == 1.0
            assert contrast["high_percentile"] == 99.5
            assert 0 <= contrast["low_value"] < contrast["high_value"] <= 255
        else:
            assert record["frame_size"] == [400, 640]
            assert record["spatial_downsample_factor"] == 2
            assert record["temporal_averaging_frames"] == 1
            assert record["display_contrast"] == {
                "gamma": 0.55,
                "method": "max-channel hue-preserving gamma",
            }
            assert record["channel_composite"] == {
                "green": "iGluSnFR4f",
                "red": "RCaMP3",
                "source_high_percentile": 99.5,
                "source_low_percentile": 1.0,
            }

    svg_path = write_neural_static_svg(tmp_path / "raw-neural-recordings.svg")
    svg = svg_path.read_text(encoding="utf-8")
    assert 'width="1876" height="2380"' in svg
    assert 'transform="translate(76 480)"' in svg
    assert svg.count('class="figure-row-label"') == 4
    assert svg.count('class="figure-row-label" x="60"') == 4
    assert svg.count('class="targeting-panel"') == 3
    assert svg.count('class="raw-panel-label"') == 12
    root = ElementTree.fromstring(svg)
    namespace = {"svg": "http://www.w3.org/2000/svg"}
    cards = root.findall(".//svg:g[@class='raw-image-card']", namespace)
    probe_colors = load_neuropixels_trajectory_data()["probeColors"]
    for card in cards:
        identity = card.get("data-target-identity")
        modality = card.get("data-modality")
        expected = (
            probe_colors[identity] if modality == "neuropixels"
            else NEURAL_LAYER_COLORS[identity] if modality == "mesoscope"
            else NEURAL_SLAP2_PLANE_COLORS[identity]
        )
        assert card.get("data-target-color") == expected
        label = card.find("svg:text", namespace)
        assert label.get("fill") == "#000000"
        image = card.find("svg:image[@class='raw-card-image']", namespace)
        assert float(label.get("y")) < float(image.get("y"))
        outline = card.find("svg:rect[@class='raw-color-outline']", namespace)
        assert outline.get("stroke") == expected
    assert len(cards) == 16
    extracted = root.findall(".//svg:g[@class='extraction-panel'][@data-row='3']", namespace)
    assert [panel.get("data-target-color") for panel in extracted] == [
        probe_colors["A"], NEURAL_LAYER_COLORS["L2/3"], NEURAL_SLAP2_PLANE_COLORS["dmd1"]
    ]
    for panel in extracted:
        outline = panel.find("svg:rect[@class='extraction-color-outline']", namespace)
        assert outline.get("stroke") == panel.get("data-target-color")
        for label in panel.findall("svg:text", namespace):
            assert label.get("fill") == "#000000"
            assert float(label.get("y")) < float(outline.get("y"))
        viewport = panel.find("svg:svg", namespace)
        content_x, content_y, content_width, content_height = map(
            float, panel.get("data-source-content-bounds").split()
        )
        view_x, view_y, view_width, view_height = map(float, viewport.get("viewBox").split())
        scale = min(float(viewport.get("width")) / view_width,
                    float(viewport.get("height")) / view_height)
        assert float(outline.get("width")) == pytest.approx(content_width * scale, abs=0.001)
        assert float(outline.get("height")) == pytest.approx(content_height * scale, abs=0.001)
        assert float(outline.get("x")) > float(viewport.get("x"))
        assert float(outline.get("y")) > float(viewport.get("y"))
    assert 'class="modality-scale"' not in svg
    target_labels = root.findall(".//svg:text[@class='slap2-plane-label']", namespace)
    assert [label.text for label in target_labels] == ["DMD1 · apical", "DMD2 · proximal"]
    assert all(label.get("text-anchor") == "end" for label in target_labels)
    assert [float(label.get("data-plane-label-offset-y")) for label in target_labels] == [-55, 55]
    assert all(label.get("fill") == "#000000" for label in target_labels)
    connectors = root.findall("svg:line[@class='zoom-connector']", namespace)
    assert len(connectors) == 6
    assert all(float(line.get("x2")) > float(line.get("x1")) for line in connectors)
    target_groups = root.findall("svg:g[@class='targeting-panel']", namespace)
    mesoscope = next(group for group in target_groups if group.get("data-modality") == "mesoscope")
    border = mesoscope.find("svg:rect[@class='mesoscope-target-border']", namespace)
    offset_x, offset_y, scale = map(float, re.findall(r"[-0-9.]+", mesoscope.get("transform")))
    corners = [
        (offset_x + float(border.get("x")) * scale,
         offset_y + (float(border.get("y")) + index * float(border.get("height"))) * scale)
        for index in (0, 1)
    ]
    lines = [line for line in connectors
             if line.get("data-stage") == "neuropixels-to-mesoscope"]
    for line, corner in zip(lines, corners, strict=True):
        assert (float(line.get("x2")), float(line.get("y2"))) == pytest.approx(corner, abs=0.01)
    slap2 = next(group for group in target_groups if group.get("data-modality") == "slap2")
    image = next(child for child in slap2 if child.get("data-asset") == "slap2_brain_targeting")
    offset_x, offset_y, scale = map(float, re.findall(r"[-0-9.]+", slap2.get("transform")))
    box_x, box_y, box_width, box_height = (
        float(image.get(key)) for key in ("x", "y", "width", "height")
    )
    aspect = 448 / 406
    render_width = min(box_width, box_height * aspect)
    render_height = render_width / aspect
    expected_corners = [
        (offset_x + (box_x + (box_width - render_width) / 2 + 18 / 448 * render_width) * scale,
         offset_y + (box_y + (box_height - render_height) / 2 + row / 406 * render_height) * scale)
        for row in (79, 329)
    ]
    lines = [line for line in connectors if line.get("data-stage") == "mesoscope-to-slap2"
             and line.get("stroke") == "#000000"]
    for line, corner in zip(lines, expected_corners, strict=True):
        assert (float(line.get("x2")), float(line.get("y2"))) == pytest.approx(corner, abs=0.01)
    assert svg.count(">Raw data</text>") == 1
    assert svg.count(">Extracted sources</text>") == 1
    assert svg.count(">Activity traces</text>") == 1
    assert svg.count('class="extraction-panel"') == 6
    assert svg.count('data-row="3"') == 3
    assert svg.count('data-row="4"') == 3
    assert svg.count('class="source-panel-label"') == 3
    assert "VISp · L2/3 · 152 µm</text>" in svg
    assert ">VISp 0</text>" not in svg
    for trace_panel in re.findall(
        r'<g class="extraction-panel"[^>]+data-row="4".*?</g>', svg, re.DOTALL
    ):
        assert 'class="source-panel-label"' not in trace_panel
    for label in re.findall(r'<text class="image-scale-label"[^>]+>', svg):
        assert 'text-anchor="end"' in label
    for raw_panel in re.findall(
        r'<g class="raw-image-card" data-modality="neuropixels".*?</g>', svg, re.DOTALL
    ):
        assert 'width="526"' in raw_panel
        assert "#E2E7E5" not in raw_panel
        assert "#EEF1F0" not in raw_panel
    assert svg.count("data:image/svg+xml;base64,") == 3
    embedded_scale = min(550 / 670, 530 / 640)
    for encoded_panel in re.findall(r'href="data:image/svg\+xml;base64,([^"]+)"', svg):
        panel = base64.b64decode(encoded_panel).decode("utf-8")
        sizes = re.findall(r'class="image-scale-label"[^>]+font-size="([^"]+)"', panel)
        strokes = re.findall(r'class="image-scale-bar"[^>]+stroke-width="([^"]+)"', panel)
        assert sizes and strokes
        assert all(math.isclose(float(size) * embedded_scale, 24, abs_tol=0.02) for size in sizes)
        assert all(math.isclose(float(size) * embedded_scale, 4, abs_tol=0.01) for size in strokes)
    for modality in ("neuropixels", "mesoscope", "slap2"):
        assert svg.count(f'href="#extraction-{modality}"') == 2
    assert svg.count("data:image/png;base64,") == 24
    assert svg.count('class="acquisition-band-overlay"') == 2
    assert "Cyan: targeted raster regions" not in svg
    assert svg.count('class="acquisition-band-legend"') == 1
    assert 'class="acquisition-band-swatch" x="1395" y="647.5"' in svg
    assert 'width="18" height="18" fill="#25AAE1"' in svg
    assert any(element.text == "targeted raster regions" and element.get("fill") == "#25AAE1"
               for element in root.iter("{http://www.w3.org/2000/svg}text"))
    assert svg.index('class="acquisition-band-legend"') > svg.index(
        'data-option-id="dmd2-composite"'
    )
    assert svg.count('class="platform-heading" data-modality=') == 3
    assert_modality_title_scale(svg)
    assert svg.count('class="platform-logo"') == 3
    for heading in re.findall(r'<g class="platform-heading".*?</g>', svg, re.DOTALL):
        letter_x = float(re.search(r'<text[^>]+ x="([^"]+)"', heading).group(1))
        logo_x = float(re.search(r'class="platform-logo"[^>]+ x="([^"]+)"', heading).group(1))
        assert logo_x - letter_x == 56
    assert svg.count('y="1" width="96" height="96"') == 3
    assert svg.count('class="raw-image-card" data-modality="neuropixels"') == 6
    assert svg.count('class="raw-image-card" data-modality="mesoscope"') == 8
    assert svg.count('class="raw-image-card" data-modality="slap2"') == 2
    assert svg.count('data-modality="slap2" data-option-id=') == 2
    assert svg.count('data-card-width="380"') == 2
    assert svg.count('data-static-transform="transpose" data-fast-scan-axis="horizontal"') == 2
    assert 'data-static-rotation="90"' not in svg
    assert svg.count('class="raw-card-image"') == 16
    assert svg.count('data-modality="mesoscope" data-option-id=') == 8
    assert svg.count('data-card-width="255"') == 8
    assert "Probe A" in svg
    assert "Probe F" in svg
    assert "VISp · 4 planes" in svg
    assert "VISl · 4 planes" in svg
    assert "DMD1 · 91 µm" in svg
    assert "DMD2 · 123.75 µm" in svg
    assert "green + red composite" not in svg
    assert svg.count(">50 µm</text>") == 2
    assert svg.count(">25 µm</text>") == 2
    assert 'data-label="20 ms"' in svg
    assert 'data-label="1000 µm"' in svg
    assert 'stroke="#8F9996"' not in svg
    assert "100 ms raw AP excerpt" not in svg
    assert svg.count('<clipPath id="raw-') == 11
    for image in re.findall(
        r'class="raw-card-image" href="data:image/png;base64,([^"]+)"', svg
    ):
        pixels = np.asarray(Image.open(BytesIO(base64.b64decode(image))))
        assert np.array_equal(pixels[..., 0], pixels[..., 1])
        assert np.array_equal(pixels[..., 1], pixels[..., 2])
    assert ">6 probe recordings</text>" not in svg
    assert ">8 planes · 4 VISp + 4 VISl</text>" not in svg
    assert ">2 VISp planes</text>" not in svg
    assert "all raw excerpts" not in svg
    assert "all raw frames" not in svg
    assert "reference + acquisition bands" not in svg
    assert "±" not in svg
    assert "µV" not in svg
    assert 'class="image-scale-label"' in svg
    assert set(re.findall(r'class="image-scale-label"[^>]+font-size="([^"]+)"', svg)) == {"24"}
    assert svg.count('class="neural-detail-label"') == 2
    assert re.findall(
        r'class="neural-detail-label"[^>]+\sy="([^"]+)"[^>]+font-size="([^"]+)"',
        svg,
    ) == [("122", "18.76")] * 2
    assert '<rect x="650.00" y="135.00" width="255"' in svg
    assert '<rect x="1320.00" y="104.00" width="380"' in svg
    assert '<rect x="1320.00" y="380.75" width="380"' in svg
    coverage = load_slap2_acquisition_bands(load_neural_excerpts())
    registered_sources = {
        source["sourceId"]: source
        for viewer in load_segmentation_viewers()["viewers"] if viewer["id"] == "slap2"
        for source in viewer["sources"]
    }
    crop_bounds = {"dmd1-composite": (0, 46, 400, 563), "dmd2-composite": (0, 53, 400, 564)}
    registered_crop_offsets = {"dmd1-composite": (49, 47), "dmd2-composite": (48, 51)}
    for panel in re.findall(
        r'<g class="raw-image-card" data-modality="slap2".*?</g>', svg, re.DOTALL
    ):
        option_id = re.search(r'data-option-id="([^"]+)"', panel).group(1)
        left, top, right, bottom = crop_bounds[option_id]
        assert f'data-source-crop="{left} {top} {right} {bottom}"' in panel
        image_width = float(re.search(
            r'class="raw-card-image"[^>]+ width="([^"]+)"', panel
        ).group(1))
        scale = re.search(
            r'class="image-scale-bar" x1="([^"]+)"[^>]+ x2="([^"]+)"', panel
        )
        assert math.isclose(
            float(scale.group(2)) - float(scale.group(1)),
            image_width * 25 / ((bottom - top) * 0.5),
            abs_tol=0.01,
        )
        for image_class, field in (
            ("raw-card-image", "referenceImage"),
            ("acquisition-band-overlay", "bandOverlay"),
        ):
            encoded = re.search(
                rf'class="{image_class}"[^>]+href="data:image/png;base64,([^"]+)"', panel
            ).group(1)
            rendered = np.asarray(Image.open(BytesIO(base64.b64decode(encoded))))
            source = np.asarray(Image.open(REPO_ROOT / "figure_sources" /
                                          coverage[option_id][field]["assetPath"]))
            assert rendered.shape[:2] == (right - left, bottom - top)
            assert np.array_equal(rendered, source[top:bottom, left:right].transpose(1, 0, 2))
            if image_class == "raw-card-image":
                edge_level = max(source[0, 0, 0], source[0, -1, 0],
                                 source[-1, 0, 0], source[-1, -1, 0])
                assert source[:top].max() <= edge_level
                assert source[bottom:].max() <= edge_level
            else:
                assert np.count_nonzero(rendered[..., 3]) == np.count_nonzero(source[..., 3])
                bands = Image.fromarray(rendered[..., 3])
                bands = bands.crop(bands.getbbox())
                bands = np.asarray(bands.resize(
                    (bands.width * 2, bands.height * 2), Image.Resampling.NEAREST
                )) > 0
                registered_source = registered_sources[option_id.split("-", maxsplit=1)[0]]
                labels = np.asarray(Image.open(
                    REPO_ROOT / "figure_sources" / registered_source["labelImage"]["assetPath"]
                ).convert("RGB"))
                registered = np.any(labels > 0, axis=-1)
                offset_x, offset_y = registered_crop_offsets[option_id]
                aligned = registered[
                    offset_y:offset_y + bands.shape[0], offset_x:offset_x + bands.shape[1]
                ]
                assert aligned.sum() == registered.sum()
                assert np.all(bands[aligned])
                assert np.count_nonzero(np.fliplr(bands) & aligned) < registered.sum() / 4
    assert "#D9DEDC" not in svg
    assert "scale-card" not in svg
    assert "playback" not in svg.lower()
    assert "event onset" not in svg.lower()


def test_publication_table_data() -> None:
    data = load_publication_table_data()

    animals = data["tables"]["animals"]
    sessions = data["tables"]["sessions"]
    with SESSION_RECORDS_PATH.open(newline="", encoding="utf-8") as stream:
        source_sessions = list(csv.DictReader(stream))
    expected_session_ids = {
        row["source_session_id"]
        for row in source_sessions
        if row["qc"].strip().casefold() == "pass"
        and row["source_session_id"].strip() not in {"", "aborted"}
    }
    assert len(animals["rows"]) == 39
    assert len({row["values"][0] for row in animals["rows"]}) == 39
    assert {row["values"][0] for row in sessions["rows"]} == expected_session_ids
    assert {row["qc"] for row in sessions["rows"]} == {"pass"}
    assert sessions["headers"] == ["Session ID", "Mouse ID", "Date", "Modality", "Context"]
    failed_mouse = next(row for row in animals["rows"] if row["values"][0] == "841193")
    assert failed_mouse["values"][3] == "FAILED"
    assert failed_mouse["qc"] == "failed"


def test_animal_record_provenance() -> None:
    provenance = json.loads(
        ANIMAL_RECORDS_PROVENANCE_PATH.read_text(encoding="utf-8")
    )

    assert len(provenance["source_sha256"]) == 64
    assert provenance["vendored_sha256"] == hashlib.sha256(
        ANIMAL_RECORDS_PATH.read_bytes()
    ).hexdigest()


def test_ecephys_qc_svg_image_ids_are_platform_independent() -> None:
    import base64
    import io
    import xml.etree.ElementTree as ET

    from PIL import Image

    from openscope_p3_publication.ecephys_qc_figure import _canonicalize_svg_embedded_pngs

    outputs = []
    for compression, image_id in ((1, "image-windows"), (9, "image-linux")):
        buffer = io.BytesIO()
        Image.new("RGBA", (3, 3), (20, 30, 40, 255)).save(
            buffer, format="PNG", compress_level=compression
        )
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" '
            'xmlns:xlink="http://www.w3.org/1999/xlink">'
            f'<image id="{image_id}" xlink:href="data:image/png;base64,{encoded}"/>'
            f'<use xlink:href="#{image_id}"/><path d="M 0 0 L 1 1"/>'
            '</svg>'
        )
        outputs.append(_canonicalize_svg_embedded_pngs(svg))

    assert outputs[0] == outputs[1]
    root = ET.fromstring(outputs[0])
    image = root.find("{http://www.w3.org/2000/svg}image")
    reference = root.find("{http://www.w3.org/2000/svg}use")
    assert reference.get("{http://www.w3.org/1999/xlink}href") == f"#{image.get('id')}"
    assert root.find("{http://www.w3.org/2000/svg}path").get("d") == "M 0 0 L 1 1"


def test_ecephys_qc_dashboard_snapshot_and_outputs(tmp_path: Path) -> None:
    import matplotlib as mpl

    from openscope_p3_publication.ecephys_qc_figure import (
        DATA_JSON_PATH,
        OUT_HTML_PATH,
        OUT_SVG_PATH,
        PROVENANCE_JSON_PATH,
        write_ecephys_qc_html,
        write_ecephys_qc_svg,
    )

    assert DATA_JSON_PATH.exists()
    assert PROVENANCE_JSON_PATH.exists()
    assert DATA_JSON_PATH.stat().st_size < 35 * 1024 * 1024

    provenance = json.loads(PROVENANCE_JSON_PATH.read_text(encoding="utf-8"))
    assert provenance["snapshot"] == "ecephys-qc-dashboard.json.gz"
    assert (
        provenance["snapshot_sha256"]
        == hashlib.sha256(DATA_JSON_PATH.read_bytes()).hexdigest()
    )

    synthetic_gz = tmp_path / "synthetic.json.gz"
    import gzip

    synthetic_payload = {
        "units": {
            "mouse_id": ["820454", "820454"],
            "session_stage": ["First", "Last"],
            "isi_violations_ratio": [0.001, 0.002],
            "presence_ratio": [0.99, 0.98],
            "amplitude_cutoff": [0.01, 0.02],
            "snr": [8.5, 6.2],
            "drift_ptp": [12.0, 18.0],
            "depth_from_cortex_um": [150.0, 450.0],
            "area": ["VISp2/3", "VISp5"],
        },
        "boundaries": [],
        "csd": [],
        "psd": [],
    }
    with gzip.open(synthetic_gz, "wt", encoding="utf-8") as gz_file:
        json.dump(synthetic_payload, gz_file)

    svg_1 = tmp_path / "out1.svg"
    svg_2 = tmp_path / "out2.svg"
    write_ecephys_qc_svg(svg_1, synthetic_gz)
    with mpl.rc_context({"xtick.major.width": 0.6, "ytick.major.width": 0.6}):
        write_ecephys_qc_svg(svg_2, synthetic_gz)
        assert mpl.rcParams["xtick.major.width"] == 0.6
        assert mpl.rcParams["ytick.major.width"] == 0.6
    assert svg_1.read_bytes() == svg_2.read_bytes()
    svg_text = svg_1.read_text(encoding="utf-8")
    assert "Neuropixels Unit Quality Control and Stability" not in svg_text
    assert 'id="panel-D-unit-yield"' in svg_text
    assert 'id="unit-yield-daily-mean"' in svg_text
    assert "Unit yield across days" in svg_text
    assert "Yield (% of day 1)" in svg_text
    root = ElementTree.fromstring(svg_text)
    namespace = {"svg": "http://www.w3.org/2000/svg"}
    assert root.get("data-metric-guide") == "recorded-isi-snr-and-unit-location-drift"
    assert root.get("data-trace-unit") == "201"
    assert root.get("data-panel-layout") == "A/BCD/EFG"
    assert float(root.get("height").removesuffix("pt")) < 0.83 * float(
        root.get("width").removesuffix("pt")
    )
    assert not list(root.iter("{http://www.w3.org/2000/svg}image"))
    assert root.find(".//svg:g[@id='panel-G-snr-depth-cells']/svg:path", namespace) is not None
    for gid in ("panel-A-ordinary-isi", "panel-A-violating-isi", "panel-A-measured-snr",
                "saved-noise-band", "panel-E-measured-drift", "recorded-snr-voltage",
                "recorded-spike-amplitude"):
        assert root.find(f".//svg:g[@id='{gid}']", namespace) is not None
    assert "panel-A-metric-guide-" not in svg_text
    assert "2.77 ms" in svg_text and "0.67 ms" in svg_text
    texts = ["".join(node.itertext()) for node in root.findall(".//svg:text", namespace)]
    assert "Recorded spikes, refractory intervals and measured signal-to-noise" not in texts
    yield_title = next(
        node for node in root.findall(".//svg:text", namespace)
        if "".join(node.itertext()) == "Unit yield across days"
    )
    assert "font-weight:700" in yield_title.get("style").replace(" ", "")
    assert not any("13.40" in text for text in texts)
    assert not any("unit 201" in text.lower() or "cluster 60" in text.lower() for text in texts)
    assert not any("ProbeA" in text or "AP192" in text for text in texts)
    assert "SNR: amplitude / noise" in texts and "Amplitude" in texts
    assert "Measure unit drift" in texts and "Individual mice" in texts
    assert "20 × 500 ms" not in texts and "31.09 µm" not in texts
    assert "panel-A-mean-waveform" not in svg_text
    band = root.find(".//svg:g[@id='saved-noise-band']/svg:path", namespace)
    assert "fill: #d3d3d3" in band.get("style").lower()
    assert root.find(".//svg:g[@id='panel-A-raw-trace']", namespace) is not None
    trace_path = root.find(".//svg:g[@id='recorded-raw-voltage']/svg:path", namespace)
    assert trace_path is not None
    assert root.find(".//svg:g[@id='recorded-unit-spikes']", namespace) is not None
    assert "Time (ms)" in svg_text and "Voltage (µV)" in svg_text
    assert "Recorded AP voltage; triangles = assigned spikes" not in svg_text
    spike_label = root.find(".//svg:g[@id='assigned-spikes-label']/svg:text", namespace)
    first_marker = root.find(".//svg:g[@id='recorded-unit-spikes']//svg:use", namespace)
    assert "".join(spike_label.itertext()) == "assigned spikes"
    assert "fill: #0072b2" in spike_label.get("style").lower()
    assert "fill: #0072b2" in first_marker.get("style").lower()
    assert float(spike_label.get("x")) == pytest.approx(float(first_marker.get("x")))
    assert float(spike_label.get("y")) < float(first_marker.get("y"))
    assert "illustrative-raw-voltage" not in svg_text
    from openscope_p3_publication.ecephys_qc_figure import (
        load_ecephys_qc_unit_yield,
        load_ecephys_unit_trace,
    )
    trace = load_ecephys_unit_trace()
    snr_path = root.find(".//svg:g[@id='recorded-snr-voltage']/svg:path", namespace)
    snr_points = re.findall(r"[ML]\s+([-0-9.]+)\s+([-0-9.]+)", snr_path.get("d"))
    assert len(snr_points) == 600
    center = round(trace["unit_spike_times_ms"][1] * trace["sample_rate_hz"] / 1000)
    snr_voltage = trace["diagnostics"]["snr"]["recording"]["voltage_uv"][
        center - 300:center + 300
    ]
    peak, trough = int(np.argmax(snr_voltage)), int(np.argmin(snr_voltage))
    for index, value in enumerate(snr_voltage):
        fraction = (value - min(snr_voltage)) / (max(snr_voltage) - min(snr_voltage))
        expected = float(snr_points[trough][1]) + fraction * (
            float(snr_points[peak][1]) - float(snr_points[trough][1])
        )
        assert float(snr_points[index][1]) == pytest.approx(expected, abs=1e-5)
    band_y = [
        float(y) for _, y in re.findall(r"[ML]\s+([-0-9.]+)\s+([-0-9.]+)", band.get("d"))
    ]
    for level, actual_y in (
        (trace["diagnostics"]["snr"]["noise_sigma_uv"], min(band_y)),
        (-trace["diagnostics"]["snr"]["noise_sigma_uv"], max(band_y)),
    ):
        fraction = (level - min(snr_voltage)) / (max(snr_voltage) - min(snr_voltage))
        expected = float(snr_points[trough][1]) + fraction * (
            float(snr_points[peak][1]) - float(snr_points[trough][1])
        )
        assert actual_y == pytest.approx(expected, abs=1e-5)
    start_ms = (center - 300) * 1000 / trace["sample_rate_hz"]
    assert sum(start_ms <= t < start_ms + 20 for t in trace["unit_spike_times_ms"]) == 1
    drift_path = root.find(".//svg:g[@id='recorded-unit-drift']/svg:path", namespace)
    assert drift_path is not None
    assert "stroke: #000000" in drift_path.get("style")
    assert "stroke-dasharray" not in drift_path.get("style")
    for letter in "BCF":
        panel = root.find(f".//svg:g[@id='panel-{letter}-metrics']", namespace)
        assert "stroke-dasharray" not in ElementTree.tostring(panel, encoding="unicode")
    depths = np.asarray(trace["diagnostics"]["drift"]["median_depth_um"], dtype=float)
    assert len(re.findall(r"[ML]\s+", drift_path.get("d"))) == np.isfinite(depths).sum()
    # Each missing-bin run must split the line, not join adjacent valid observations.
    expected_segments = np.sum(np.isfinite(depths) & ~np.r_[False, np.isfinite(depths[:-1])])
    assert drift_path.get("d").count("M") == expected_segments
    trace_points = re.findall(r"[ML]\s+([-0-9.]+)\s+([-0-9.]+)", trace_path.get("d"))
    assert len(trace_points) == len(trace["raw_adc"]) == 6000
    voltage = [
        sample * trace["gain_to_uv"] + trace["offset_to_uv"] for sample in trace["raw_adc"]
    ]
    peak = voltage.index(max(voltage))
    trough = voltage.index(min(voltage))
    y_peak, y_trough = float(trace_points[peak][1]), float(trace_points[trough][1])
    for index in range(0, len(voltage), 37):
        expected = y_trough + (voltage[index] - min(voltage)) / (
            max(voltage) - min(voltage)
        ) * (y_peak - y_trough)
        assert float(trace_points[index][1]) == pytest.approx(expected, abs=1e-5)
    def panel_bounds(label: str) -> tuple[float, float, float, float]:
        panel = root.find(f".//svg:g[@id='panel-{label}-metrics']", namespace)
        if label == "D":
            panel = root.find(".//svg:g[@id='panel-D-unit-yield']", namespace)
        elif label == "E":
            panel = root.find(".//svg:g[@id='panel-E-measured-drift']", namespace)
        elif label == "A":
            panel = root.find(".//svg:g[@id='panel-A-ordinary-isi']", namespace)
        vertices = re.findall(
            r"[ML]\s+([-0-9.]+)\s+([-0-9.]+)", panel.find("svg:g/svg:path", namespace).get("d")
        )
        xs, ys = zip(*[(float(x), float(y)) for x, y in vertices], strict=True)
        return min(xs), min(ys), max(xs), max(ys)
    b, c, d, e, f, g = [panel_bounds(label) for label in "BCDEFG"]
    assert b[2] < c[0] < c[2] < d[0]
    assert b[1] == c[1] == d[1] and b[3] == c[3] == d[3]
    assert e[2] < f[0] < f[2] < g[0]
    assert e[1] == f[1] == g[1] and e[3] == f[3] == g[3]
    assert b[3] < e[1]
    assert 51 < b[1] - panel_bounds("A")[3] < 60
    assert 51 < e[1] - b[3] < 60
    assert f[2] - f[0] >= 1.19 * (e[2] - e[0])
    assert f[0] - e[2] < 65
    for letter in "BCDF":
        panel_id = f"panel-{letter}-metrics" if letter != "D" else "panel-D-unit-yield"
        panel = root.find(f".//svg:g[@id='{panel_id}']", namespace)
        legend = next(
            node for node in panel.iter("{http://www.w3.org/2000/svg}g")
            if node.get("id", "").startswith("legend_")
        )
        assert not any(
            node.get("id", "").startswith("patch_")
            for node in legend.iter("{http://www.w3.org/2000/svg}g")
        )
        labels = legend.findall(".//svg:text", namespace)
        assert len(labels) == 2
        assert all(re.search(r"font-size:\s*10px", label.get("style")) for label in labels)
        if letter == "F":
            assert all(float(label.get("x")) > (f[0] + f[2]) / 2 for label in labels)
            assert all(float(label.get("y")) > (f[1] + f[3]) / 2 for label in labels)
    assert b[2] - b[0] < g[2] - g[0]
    for record in load_ecephys_qc_unit_yield()["summary"]:
        count = root.find(
            f".//svg:g[@id='yield-session-count-day-{record['day']}']/svg:text", namespace
        )
        assert d[0] + 13 < float(count.get("x")) < d[2] - 13
    mean_path = root.find(".//svg:g[@id='unit-yield-daily-mean']/svg:path", namespace)
    points = [tuple(map(float, pair)) for pair in re.findall(
        r"[ML]\s+([-0-9.]+)\s+([-0-9.]+)", mean_path.get("d")
    )]
    summary = load_ecephys_qc_unit_yield()["summary"]
    assert len(points) == len(summary)
    for point, record in zip(points, summary, strict=True):
        day_fraction = (record["day"] - summary[0]["day"]) / (
            summary[-1]["day"] - summary[0]["day"]
        )
        assert point[0] == pytest.approx(
            points[0][0] + day_fraction * (points[-1][0] - points[0][0]), abs=1e-5
        )
        value_fraction = (record["meanPercent"] - summary[0]["meanPercent"]) / (
            summary[-1]["meanPercent"] - summary[0]["meanPercent"]
        )
        assert point[1] == pytest.approx(
            points[0][1] + value_fraction * (points[-1][1] - points[0][1]), abs=1e-5
        )
    assert "<dc:date>" not in svg_text

    html_out = tmp_path / "dashboard.html"
    write_ecephys_qc_html(html_out, synthetic_gz)
    html_text = html_out.read_text(encoding="utf-8")
    assert "ecephys-qc-dashboard.json.gz" in html_text
    assert "DecompressionStream" in html_text
    assert OUT_SVG_PATH.exists()
    assert OUT_HTML_PATH.exists()