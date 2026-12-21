"""One aggregate.matrix contract: rows alone draws one map per value, rows × columns draws a grid."""
import csv
from pathlib import Path
import sqlite3

import pytest

from conftest import FakeOracle, _map_json, plugin_module
from test_yield_plugin import call, registered

PT1H = "PT1H TEST"
POPULATION = dict(lot_cd="4SS", oper=PT1H, all_time=True)
LEGEND = [("4SS", "LOTA", "1", "OP1", "ETCH STEP", "EQ1", "CH1"),
          ("4SS", "LOTA", "2", "OP1", "ETCH STEP", "EQ2", "CH1"),
          ("4SS", "LOTB", "1", "OP1", "ETCH STEP", "EQ1", "CH2")]


def _connect(path):
    connection = sqlite3.connect(path, factory=FakeOracle)
    # Oracle builtins the legend join uses.
    connection.create_function("TO_CHAR", 1, str)
    connection.create_function("NVL", 2, lambda value, default: default if value is None else value)
    return connection


@pytest.fixture
def maps_db(registered, workdir, tmp_path, monkeypatch):
    path = tmp_path / "oracle.db"
    with sqlite3.connect(path) as db:
        db.execute("INSERT INTO DF_SYMBOL_BIN VALUES ('4SS', ?, 'AB', 'AB')", (PT1H,))
        db.execute("CREATE TABLE DF_WF_LEGEND (LOT_CD, LOT_ID, WF_ID, OPER_ID, OPER_DET_DESC, EQP_ID, EQP_CH)")
        db.executemany("INSERT INTO DF_WF_LEGEND VALUES (?, ?, ?, ?, ?, ?, ?)", LEGEND)
        db.executemany("INSERT INTO USER_TAB_COLUMNS VALUES ('DF_WF_LEGEND', ?, 'VARCHAR2', ?)",
                       [(name, i) for i, name in enumerate(
                           ["LOT_CD", "LOT_ID", "WF_ID", "OPER_ID", "OPER_DET_DESC", "EQP_ID", "EQP_CH"], 1)])
    monkeypatch.setattr(plugin_module("oracle"), "get_oracle_connection", lambda: _connect(path))
    return path


def _rows(result, table_id):
    table = next(t for t in result["tables"] if t["table_id"] == table_id)
    with open(table["csv_path"], newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _legend(field):
    return {"source": "legend", "field": field, "operation": "etch step"}


def test_rows_alone_gives_one_map_per_process_history_value(registered, maps_db):
    result = call(registered, "load_wafer_maps", **POPULATION, aggregate={"matrix": {"rows": _legend("EQP_ID")}})

    assert result["status"] == "success", result
    facts = result["scope"]["map_aggregate"]
    assert facts["matrix"]["rows"]["operation"] == "OP1" and "columns" not in facts["matrix"]
    groups = {g["group_id"]: g for g in _rows(result, "wafer_map_groups")}
    assert {key: (g["wafer_count"], g["fail_count"], g["observation_count"]) for key, g in groups.items()} == {
        "EQ1": ("2", "2", "50"), "EQ2": ("1", "1", "25")}
    assert [ref["kind"] for ref in result["artifact_refs"] if ref["mime"] == "text/html"] == ["wafer-map"]


def test_rows_alone_reports_a_wafer_with_two_history_values_as_ambiguous(registered, maps_db):
    with sqlite3.connect(maps_db) as db:
        db.execute("INSERT INTO DF_WF_LEGEND VALUES ('4SS', 'LOTB', '1', 'OP1', 'ETCH STEP', 'EQ3', 'CH2')")
    result = call(registered, "load_wafer_maps", **POPULATION, aggregate={"matrix": {"rows": _legend("EQP_ID")}})

    assert result["status"] == "partial", result
    assert result["scope"]["map_aggregate"]["conflicting_group_measurements"] == 1
    assert {g["group_id"] for g in _rows(result, "wafer_map_groups")} == {"EQ1", "EQ2"}


def test_rows_and_columns_give_a_grid_of_observed_pairs(registered, maps_db):
    matrix = {"rows": _legend("EQP_ID"), "columns": _legend("EQP_CH")}
    result = call(registered, "load_wafer_maps", **POPULATION, aggregate={"matrix": matrix})

    assert result["status"] == "success", result
    pairs = {(g["row_value"], g["column_value"]): g["fail_count"] for g in _rows(result, "wafer_map_groups")}
    assert pairs == {("EQ1", "CH1"): "2", ("EQ2", "CH1"): "1", ("EQ1", "CH2"): "0"}
    assert [ref["kind"] for ref in result["artifact_refs"] if ref["mime"] == "text/html"] == ["matrix"]


def test_more_than_nine_values_switch_one_panel_by_dropdown(registered, maps_db):
    lots = [f"LOT{i:02d}" for i in range(10)]
    with sqlite3.connect(maps_db) as db:
        db.executemany("INSERT INTO DF_BIN_JSON VALUES (?, 1, '4SS', ?, '2026-11-03 00:00:00', '2026-11-03 01:00:00', ?)",
                       [(lot, PT1H, _map_json({(1, 1)})) for lot in lots])
    rows = {"source": "map", "field": "lot_id"}
    result = call(registered, "load_wafer_maps", **POPULATION, aggregate={"matrix": {"rows": rows}})

    assert result["status"] == "success", result
    assert [g["group_id"] for g in _rows(result, "wafer_map_groups")] == sorted(["LOTA", "LOTB", *lots])
    html = next(ref for ref in result["artifact_refs"] if ref["mime"] == "text/html")
    page = (Path(result["result_dir"]) / html["filename"]).read_text(encoding="utf-8")
    assert '"updatemenus"' in page and page.count('"label":"LOT') == 12


def test_rows_alone_works_when_the_history_table_is_not_in_the_dictionary(registered, maps_db):
    # A synonym or view has no USER_TAB_COLUMNS rows; the former group_by fields still group.
    with sqlite3.connect(maps_db) as db:
        db.execute("DELETE FROM USER_TAB_COLUMNS WHERE table_name = 'DF_WF_LEGEND'")
    result = call(registered, "load_wafer_maps", **POPULATION, aggregate={"matrix": {"rows": _legend("EQP_ID")}})

    assert result["status"] == "success", result
    assert {g["group_id"] for g in _rows(result, "wafer_map_groups")} == {"EQ1", "EQ2"}


def test_selected_bins_keep_the_denominator_and_missing_history_is_reported(registered, maps_db):
    with sqlite3.connect(maps_db) as db:
        db.execute("DELETE FROM DF_WF_LEGEND WHERE LOT_ID = 'LOTB'")
    aggregate = {"matrix": {"rows": _legend("EQP_ID")}, "selected_bins": ["ZZ"]}
    result = call(registered, "load_wafer_maps", **POPULATION, aggregate=aggregate)

    assert result["status"] == "partial", result
    assert result["scope"]["map_aggregate"]["missing_group_measurements"] == 1
    groups = {g["group_id"]: (g["fail_count"], g["observation_count"]) for g in _rows(result, "wafer_map_groups")}
    assert groups == {"EQ1": ("0", "25"), "EQ2": ("0", "25")}
