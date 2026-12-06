"""A wafer measured by more than one DF_BIN_JSON test never comes back as one mixed bin map."""
import csv
import sqlite3

from conftest import _map_json
from test_yield_plugin import call, registered  # registered is a fixture


def _add_second_test(tmp_path):
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.execute("INSERT INTO DF_BIN_JSON VALUES (?, ?, ?, ?, ?, ?, ?)",
                   ("LOTA", 1, "4SS", "PT1C TEST", "2026-11-01 00:00:00", "2026-11-01 01:00:00",
                    _map_json({(3, 3)})))


def _die_tests(result):
    dies = next(t for t in result["tables"] if t["table_id"] == "wafer_map_dies")
    with open(dies["csv_path"], newline="", encoding="utf-8") as handle:
        return {row["oper"] for row in csv.DictReader(handle)}


def test_requested_test_returns_only_that_test(registered, workdir, tmp_path):
    _add_second_test(tmp_path)
    result = call(registered, "load_wafer_maps", oper="PT1H TEST",
                  wafer_groups=[{"label": "A1", "lot_id": "LOTA", "wf_ids": [1]}])
    assert result["status"] == "success", result
    assert _die_tests(result) == {"PT1H TEST"}


def test_unnamed_test_over_mixed_tests_is_refused_with_choices(registered, workdir, tmp_path):
    _add_second_test(tmp_path)
    result = call(registered, "load_wafer_maps",
                  wafer_groups=[{"label": "A1", "lot_id": "LOTA", "wf_ids": [1]}])
    assert result["status"] == "error", result
    assert "PT1C TEST" in result["error"] and "PT1H TEST" in result["error"]


def test_unknown_test_lists_exact_choices_for_any_selection(registered, workdir, tmp_path):
    result = call(registered, "load_wafer_maps", oper="PT1H",
                  wafer_groups=[{"label": "A1", "lot_id": "LOTA", "wf_ids": [1]}])
    assert result["status"] == "error", result
    assert "PT1H TEST" in result["error"]
