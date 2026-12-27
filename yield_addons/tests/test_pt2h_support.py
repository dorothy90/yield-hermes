"""PT2H TEST is the third report test; a product that does not display it keeps its PT1H/PT1C report."""
import re
import sqlite3
from datetime import datetime
from pathlib import Path

import pytest
from pydantic import ValidationError

from conftest import measurement, plugin_module
from test_yield_plugin import RecordingContext, call

data = plugin_module("tools.yield_report_data")
analysis = plugin_module("tools.report_analysis")
maps = plugin_module("tools.load_wafer_maps")
H, C, P = "PT1H TEST", "PT1C TEST", "PT2H TEST"
SIZES = dict(months=1, weeks=2, days=3, parameters_per_direction=1, bins_per_test=1)
WEEKS = {"kind": "weeks", "weeks": ["2026-46", "2026-47"]}


@pytest.fixture(autouse=True)
def hermes_home(tmp_path, monkeypatch):
    monkeypatch.setenv("HERMES_HOME", str(tmp_path / "hermes_home"))


@pytest.fixture
def db(report_db):
    """9PP displays PT2H, stored under its bare name; 4SS lists it only as hidden."""
    for lot_cd in ("9PP", "4SS"):
        report_db.insert("DF_ALL_PARA_PRB", [
            (lot_cd, "ETC", "OTHER", 1, "I", "x"),
            (lot_cd, "PT2H", "BIN9", 2, "B", "o" if lot_cd == "9PP" else "x"),
            (lot_cd, "PT2H", "PT2H", 1, "B", "o" if lot_cd == "9PP" else "x"),
            (lot_cd, "PT1C", "PT1C", 1, "B", "o"), (lot_cd, "PT1H", "PT1H", 1, "B", "o")])
        for start, value in (("2026-11-10 08:00:00", 0.5), ("2026-11-17 08:00:00", 0.75)):
            tests = [(H, "PT1H", value), (C, "PT1C", value)]
            if lot_cd == "9PP":
                tests += [("PT2H", "PT2H", value + 0.125), ("PT2H", "BIN9", 0.25)]
            report_db.insert("DF_WF_ALL_PRB_V2", [
                measurement(lot_cd, f"LOT{start[8:10]}", "1", process, param, number, start)
                for process, param, number in tests])
    return report_db


@pytest.fixture
def ctx(db, workdir):
    context = RecordingContext()
    plugin_module("__init__").register(context)
    return context


def spec(**changes):
    return analysis.ReportAnalysis(**{**SIZES, **changes})


def test_analysis_accepts_up_to_the_three_tests():
    assert spec(tests=["PT1H", "PT1C", "PT2H"]).tests == [H, C, P]
    assert spec(tests=[P]).tests == [P]
    with pytest.raises(ValidationError, match="at most 3"):
        spec(tests=[H, C, P, P])


def test_period_report_reads_pt2h_by_default_and_lists_it_after_pt1c(db):
    report = data.fetch_period_report("9PP", data.ExplicitWeeks(**WEEKS))
    assert [(data.canonical_process(row[0]), row[1]) for row in report.metadata] == [
        (H, "PT1H"), (C, "PT1C"), (P, "PT2H"), (P, "BIN9"), ("ETC", "OTHER")]
    assert {row["bucket"]: row["value"] for row in report.yield_long
            if (row["process"], row["param"]) == (P, "PT2H")} == {"2026-46": 0.625, "2026-47": 0.875}


def rendered(ctx, lot_cd):
    result = call(ctx, "render_yield_table", lot_cd=lot_cd, period=WEEKS)
    assert result["status"] == "success", result
    html = (Path(result["result_dir"]) / result["artifact_refs"][0]["filename"]).read_text(encoding="utf-8")
    groups = re.findall(r'<th colspan="(\d+)" class="th-section (th-section-\w+)">(\w+)</th>', html)
    return result["scope"], html, groups


def test_table_shows_a_pt2h_group_with_its_delta(ctx):
    scope, html, groups = rendered(ctx, "9PP")
    assert groups == [("1", "th-section-pt1h", "pt1h"), ("1", "th-section-pt1c", "pt1c"),
                      ("2", "th-section-pt2h", "pt2h"), ("5", "th-section-gms", "gms")]
    assert scope["displayed_columns"][:6] == ["lot", "wf", "PT1H TEST/PT1H", "PT1C TEST/PT1C",
                                              "PT2H TEST/PT2H", "PT2H TEST/BIN9"]
    shown = {row["row"]: row["values"] for row in scope["report_summary"]["displayed_rows"]}
    assert [shown[row]["PT2H TEST/PT2H"] for row in ("2026-46", "2026-47", "Δ")] == ["62.5", "87.5", "+25.0"]
    assert shown["Δ"]["PT2H TEST/BIN9"] == "0.0"
    delta = html[html.index('<tr class="delta">'):]
    assert '<td class="td-pt2h-sep">+25.0</td><td>0.0</td><td class="td-gms-sep">' in delta
    colors = re.findall(r"th\.th-section-(\w+)\s*\{[^}]*background: (#\w+)", html)
    assert [test for test, _ in colors] == ["pt1h", "pt1c", "pt2h", "gms"]
    assert len({color for _, color in colors}) == 4


def test_table_without_displayed_pt2h_keeps_its_columns(ctx):
    scope, html, groups = rendered(ctx, "4SS")
    assert [label for *_, label in groups] == ["pt1h", "pt1c", "gms"]
    assert not any("PT2H" in column for column in scope["displayed_columns"])
    assert "pt2h" not in html[html.index("<body>"):]


@pytest.mark.parametrize("lot_cd, tests", [("9PP", [H, C, P]), ("4SS", [H, C])])
def test_default_analysis_covers_the_tests_the_product_displays(db, monkeypatch, lot_cd, tests):
    db.insert("DF_PARAM_META", [("wafer_parameter", lot_cd, "PT1H", "PT1H", "fraction", "higher")])
    monkeypatch.setattr(plugin_module("tools.report_bin_maps"), "report_bin_maps",
                        lambda _, asked, *__, **___: ([{"title": test} for test in asked], {}))
    result = analysis.build_report_analysis(lot_cd, spec(as_of="2026-11-17", weeks=2, days=1))
    assert result.scope["tests"] == tests
    assert len([a for a in result.artifacts if a["title"] in (H, C, P)]) == len(tests)
    assert analysis.analysis_scope(lot_cd, spec(tests=[P], as_of="2026-11-17"))[0] == [P]


def test_latest_measurement_tool_accepts_pt2h(ctx):
    out = call(ctx, "get_latest_measurement", lot_cd="9PP", test=P)
    row, = out["tables"][0]["preview_rows"]
    assert (row["test"], row["measurement_date"]) == (P, "2026-11-17")
    assert data.latest_measurement("9PP", P) == datetime(2026, 11, 17, 8)


def test_wafer_map_fail_colors_and_short_name_cover_pt2h():
    assert maps.FAIL_COLOR_TESTS[P] == "PT2H"
    with sqlite3.connect(":memory:") as connection:
        connection.execute("CREATE TABLE DF_BIN_SYMBOL_CD_REGEXP (LOT_CD, OPER_DESC, PRMT_NM, PRMT_SEQ, PRB_PRMT_SYM_CD)")
        connection.execute("INSERT INTO DF_BIN_SYMBOL_CD_REGEXP VALUES ('9PP', 'PT2H', 'FAIL(A)', 1, 'AB')")
        colors = maps._load_fail_colors(connection.cursor(), {("9PP", P)})
    assert colors["status"] == "applied" and colors["codes"] == {f"9PP|{P}": {"AB": "FAIL(A)"}}
