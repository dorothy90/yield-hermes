"""Alias candidates stay many-to-many, one comparison never mixes tests, query_db times follow the column type,
and an empty LOT history selection still states its period."""
import re
import sqlite3

import pytest

from conftest import FakeOracle, plugin_module
from test_map_selection_scope import COUNTS, PT1H, TODAY, _comparison, _drawn, split_lot_maps
from test_yield_plugin import call, registered


def _counts(result):
    selection = result["scope"]["wafer_maps"]["wafer_selection"]
    return {key: selection[key] for key in COUNTS}


def test_two_split_children_pointing_at_one_parent_wafer_keep_both_relations(registered, workdir, split_lot_maps):
    groups = [{"label": "today", "lot_id": "C1", "wf_ids": [3], "alias_lot_id": "PARENT"},
              {"label": "today", "lot_id": "C2", "wf_ids": [3], "alias_lot_id": "PARENT"}]
    result = call(registered, "load_wafer_maps", oper=PT1H, wafer_groups=groups, **TODAY)

    candidates = {row for row in _comparison(result) if row[0] == "alias_candidate"}
    assert candidates == {("alias_candidate", "C1", "3", "PARENT"), ("alias_candidate", "C2", "3", "PARENT")}
    counts = _counts(result)
    assert (counts["alias_candidates"], counts["requested_with_candidate"], counts["candidate_map_wafers"],
            counts["unmatched_requested"]) == (2, 2, 1, 0)
    preview = result["scope"]["wafer_maps"]["wafer_selection"]["alias_candidate_preview"]
    assert sorted(item["requested"][0] for item in preview) == ["C1", "C2"]
    assert "후보가 있는 요청 2, 후보 관계 2, 후보 맵 wafer 1" in result["summary"]


def test_candidate_is_shown_even_when_the_parent_wafer_was_requested_too(registered, workdir, split_lot_maps):
    groups = [{"label": "today", "lot_id": "PARENT", "wf_ids": [1, 2, 3]},
              {"label": "today", "lot_id": "CHILD", "wf_ids": [3], "alias_lot_id": "PARENT"}]
    result = call(registered, "load_wafer_maps", oper=PT1H, wafer_groups=groups, **TODAY)

    rows = _comparison(result)
    assert ("matched", "PARENT", "3", "") in rows
    assert ("alias_candidate", "CHILD", "3", "PARENT") in rows
    counts = _counts(result)
    assert sum(row[0] == "alias_candidate" for row in rows) == counts["alias_candidates"] == 1
    assert (counts["requested_with_candidate"], counts["unmatched_requested"]) == (1, 0)
    assert _drawn(result) == {("PARENT", 1), ("PARENT", 2), ("PARENT", 3)}  # CHILD #3 is never drawn as PARENT #3


def test_without_oper_a_comparison_over_several_tests_is_refused(registered, workdir, split_lot_maps, tmp_path):
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.execute("INSERT INTO DF_BIN_JSON SELECT lot_id, wf_id, lot_cd, 'PT1C TEST', start_tm, end_tm, map_val_json "
                   "FROM DF_BIN_JSON WHERE lot_id = 'PARENT'")
    groups = [{"label": "today", "lot_id": "CHILD", "wf_ids": [3], "alias_lot_id": "PARENT"}]
    result = call(registered, "load_wafer_maps", wafer_groups=groups, **TODAY)

    assert result["status"] == "error", result
    assert "PT1C TEST" in result["error"] and PT1H in result["error"] and "oper" in result["error"]


def test_without_oper_a_single_test_comparison_names_that_test(registered, workdir, split_lot_maps):
    groups = [{"label": "today", "lot_id": "CHILD", "wf_ids": [3], "alias_lot_id": "PARENT"}]
    result = call(registered, "load_wafer_maps", wafer_groups=groups, **TODAY)

    assert result["scope"]["wafer_maps"]["wafer_selection"]["test"] == PT1H
    assert f"검사 {PT1H}" in result["summary"]
    assert ("alias_candidate", "CHILD", "3", "PARENT") in _comparison(result)


@pytest.fixture
def tz_events(registered, tmp_path, monkeypatch):
    path = tmp_path / "oracle.db"
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE EVENTS (LOT_ID, EVENT_TM)")
        db.execute("INSERT INTO EVENTS VALUES ('LOTA', '2026-12-06T09:00:00+09:00')")
        db.execute("INSERT INTO USER_TABLES VALUES ('EVENTS')")
        db.executemany("INSERT INTO USER_TAB_COLUMNS VALUES (?, ?, ?, ?)", [
            ("EVENTS", "LOT_ID", "VARCHAR2", 1), ("EVENTS", "EVENT_TM", "TIMESTAMP(6) WITH TIME ZONE", 2)])

    def connect():
        connection = sqlite3.connect(path, factory=FakeOracle)
        connection.create_function("TO_TIMESTAMP_TZ", 2, lambda value, _mask: value)
        return connection

    monkeypatch.setattr(plugin_module("oracle"), "get_oracle_connection", connect)


def test_turn_note_sends_query_db_time_zone_columns_an_offset(registered, workdir, tz_events):
    context = registered.hooks["pre_llm_call"](session_id="s1", turn_id="t1")["context"]
    note = context[context.index("## Current turn time"):]
    start = re.search(r"start_time=(\S+?),", note).group(1)
    assert "query_db" in note and "+09:00" in note

    naive = call(registered, "query_db", table="EVENTS", filters=[{"column": "EVENT_TM", "op": "ge", "value": start}])
    assert naive["status"] == "error" and f"'{start}+09:00'" in naive["error"]
    fixed = call(registered, "query_db", table="EVENTS",
                 filters=[{"column": "EVENT_TM", "op": "ge", "value": "2026-12-06T00:00:00+09:00"}])
    assert fixed["status"] == "success", fixed


@pytest.mark.parametrize("given, expected", [
    ("2026-12-05T15:00:00.1234567Z", "2026-12-06T00:00:00.1234567"),
    ("2026-12-06T00:00:00.12345678+09:00", "2026-12-06T00:00:00.12345678"),
    ("2026-12-05T23:59:59.123456789-01:00", "2026-12-06T09:59:59.123456789"),
])
def test_offset_hint_for_a_naive_timestamp_keeps_every_fraction_digit(
        registered, workdir, tmp_path, monkeypatch, given, expected):
    path = tmp_path / "oracle.db"
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE FINE (LOT_ID, EVENT_TM)")
        db.execute(f"INSERT INTO FINE VALUES ('LOTA', '{expected}')")
        db.execute("INSERT INTO USER_TABLES VALUES ('FINE')")
        db.executemany("INSERT INTO USER_TAB_COLUMNS VALUES (?, ?, ?, ?)", [
            ("FINE", "LOT_ID", "VARCHAR2", 1), ("FINE", "EVENT_TM", "TIMESTAMP(9)", 2)])

    def connect():
        connection = sqlite3.connect(path, factory=FakeOracle)
        connection.create_function("TO_TIMESTAMP", 2, lambda value, _mask: value)
        return connection

    monkeypatch.setattr(plugin_module("oracle"), "get_oracle_connection", connect)
    rejected = call(registered, "query_db", table="FINE", filters=[{"column": "EVENT_TM", "value": given}])
    assert rejected["status"] == "error" and f"'{expected}'" in rejected["error"], rejected

    retried = call(registered, "query_db", table="FINE", filters=[{"column": "EVENT_TM", "value": expected}])
    assert retried["status"] == "success" and retried["scope"]["query_db"]["row_count"] == 1, retried


def _empty_history(registered):
    history = call(registered, "query_lot_history", categories=["fdc_alarm"],
                   start_time="2025-01-01T00:00:00", end_time="2025-01-02T00:00:00")  # no event in this period
    assert history["status"] == "empty", history
    return history["result_id"]


def test_empty_lot_history_selection_states_the_requested_period(registered, workdir):
    result = call(registered, "load_wafer_maps", lot_result_id=_empty_history(registered), oper=PT1H, **TODAY)

    assert result["status"] == "empty", result
    assert result["summary"].startswith("기간: DF_BIN_JSON.END_TM [2026-12-06T00:00:00, 2026-12-07T00:00:00) KST")
    assert "DF_BIN_JSON 조회를 생략" in result["summary"]
    assert result["scope"]["wafer_maps"]["period"].startswith("DF_BIN_JSON.END_TM [2026-12-06T00:00:00")


def test_empty_lot_history_selection_without_period_says_unbounded(registered, workdir):
    result = call(registered, "load_wafer_maps", lot_result_id=_empty_history(registered))

    assert result["summary"].startswith("기간: 기간 제한 없음")
    assert "선정 LOT 0개" in result["summary"]
