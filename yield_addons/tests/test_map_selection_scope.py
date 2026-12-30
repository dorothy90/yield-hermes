"""Wafers chosen by an earlier lookup reach the map with their period, and the result says what it did and did not show.

The fake DF_BIN_JSON stores a split child's wafers under the parent LOT ID, as the real source does: a wafer the
selection calls CHILD #3 is in DF_BIN_JSON as PARENT #3.
"""
import csv
import json
import re
import sqlite3
from pathlib import Path

import pytest

from conftest import _map_json
from test_yield_plugin import call, registered

TODAY = {"start_time": "2026-12-06T00:00:00", "end_time": "2026-12-07T00:00:00"}
PT1H = "PT1H TEST"


@pytest.fixture
def split_lot_maps(tmp_path):
    rows = [(lot, wf, "4SS", PT1H, f"{day} 09:00:00", f"{day} 10:00:00", _map_json(set()))
            for lot, wf, day in [("PARENT", 1, "2026-12-06"), ("PARENT", 2, "2026-12-06"),
                                 ("PARENT", 3, "2026-12-06"), ("PARENT", 4, "2026-12-06"),
                                 ("PARENT", 5, "2026-12-05"),   # measured yesterday
                                 ("OTHER", 3, "2026-12-06")]]  # same wafer number, same time, unrelated LOT
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.executemany("INSERT INTO DF_BIN_JSON VALUES (?, ?, ?, ?, ?, ?, ?)", rows)


def _selection(alias=True):
    child = {"label": "today", "lot_id": "CHILD", "wf_ids": [3, 4]}
    if alias:
        child["alias_lot_id"] = "PARENT"
    return [{"label": "today", "lot_id": "PARENT", "wf_ids": [1, 2]}, child]


def _table(result, table_id):
    table = next(t for t in result["tables"] if t["table_id"] == table_id)
    with open(table["csv_path"], newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


COUNTS = ("requested", "matched", "missing", "added", "alias_candidates", "requested_with_candidate",
          "candidate_map_wafers", "unmatched_requested", "unmatched_map")


def _comparison(result):
    return {(r["status"], r["lot_id"], r["wf_id"], r["candidate_lot_id"])
            for r in _table(result, "wafer_selection_comparison")}


def _drawn(result):
    return {(row["lot_id"], int(row["wf_id"])) for row in _table(result, "wafer_map_dies")}


def test_split_child_wafers_are_alias_candidates_and_never_merged(registered, workdir, split_lot_maps):
    result = call(registered, "load_wafer_maps", oper=PT1H, wafer_groups=_selection(), **TODAY)

    assert result["status"] == "partial", result
    assert _drawn(result) == {("PARENT", 1), ("PARENT", 2)}
    selection = result["scope"]["wafer_maps"]["wafer_selection"]
    assert {key: selection[key] for key in COUNTS} == {
        "requested": 4, "matched": 2, "missing": 2, "added": 2, "alias_candidates": 2,
        "requested_with_candidate": 2, "candidate_map_wafers": 2, "unmatched_requested": 0, "unmatched_map": 0}
    assert _comparison(result) == {("matched", "PARENT", "1", ""), ("matched", "PARENT", "2", ""),
                                   ("missing", "CHILD", "3", ""), ("missing", "CHILD", "4", ""),
                                   ("added", "PARENT", "3", ""), ("added", "PARENT", "4", ""),
                                   ("alias_candidate", "CHILD", "3", "PARENT"),
                                   ("alias_candidate", "CHILD", "4", "PARENT")}
    assert result["scope"]["wafer_maps"]["missing_requests"]["lot_wafers"] == [["CHILD", 3], ["CHILD", 4]]


def test_without_alias_the_gap_stays_unmatched(registered, workdir, split_lot_maps):
    result = call(registered, "load_wafer_maps", oper=PT1H, wafer_groups=_selection(alias=False), **TODAY)

    selection = result["scope"]["wafer_maps"]["wafer_selection"]
    assert (selection["alias_candidates"], selection["unmatched_requested"], selection["unmatched_map"]) == (0, 2, 2)


def test_period_and_lot_bound_the_comparison_and_time_never_links_wafers(registered, workdir, split_lot_maps):
    groups = _selection()
    groups[0]["wf_ids"] = [1, 2, 5]
    result = call(registered, "load_wafer_maps", oper=PT1H, wafer_groups=groups, **TODAY)

    rows = {(r["status"], r["lot_id"], r["wf_id"]) for r in _table(result, "wafer_selection_comparison")}
    assert ("missing", "PARENT", "5") in rows  # measured outside the requested period
    assert not any(lot == "OTHER" for _, lot, _ in rows)
    assert ("PARENT", 5) not in _drawn(result)


def test_summary_states_period_selection_and_partial_reasons(registered, workdir, split_lot_maps):
    summary = call(registered, "load_wafer_maps", oper=PT1H, wafer_groups=_selection(), **TODAY)["summary"]

    assert summary.startswith("기간: DF_BIN_JSON.END_TM [2026-12-06T00:00:00, 2026-12-07T00:00:00) KST")
    assert "요청 4 중 맵 일치 2" in summary and "맵 없는 LOT/wafer 2" in summary


def test_unbounded_map_says_so(registered, workdir):
    result = call(registered, "load_wafer_maps", oper=PT1H, lot_ids=["LOTA"])

    assert result["status"] == "success", result
    assert result["summary"].startswith("기간: 기간 제한 없음")


def test_lot_ids_summary_does_not_present_map_wafers_as_selected_wafers(registered, workdir):
    summary = call(registered, "load_wafer_maps", oper=PT1H, lot_ids=["LOTA"])["summary"]

    assert "맵 wafer 수는 선정 wafer 수가 아님" in summary


def test_filters_and_gaps_come_before_bin_counts_in_the_payload(registered, workdir, split_lot_maps):
    result = call(registered, "load_wafer_maps", oper=PT1H, wafer_groups=_selection(), **TODAY)

    text = json.dumps(result, ensure_ascii=False)
    assert text.index('"missing_requests"') < text.index('"bin_value_counts"')
    assert text.index('"filters"') < text.index('"bin_value_counts"')
    assert result["scope"]["bin_value_counts"] == {"??": 50}  # two drawn wafers x 25 pass dies


def test_offset_bound_mixed_with_naive_bound_is_read_as_kst(registered, workdir, split_lot_maps):
    naive = call(registered, "load_wafer_maps", oper=PT1H, wafer_groups=_selection(), **TODAY)
    mixed = call(registered, "load_wafer_maps", oper=PT1H, wafer_groups=_selection(),
                 start_time="2026-12-06T00:00:00", end_time="2026-12-06T15:00:00Z")

    assert mixed["status"] == naive["status"] == "partial", mixed
    assert mixed["scope"]["wafer_maps"]["period"] == naive["scope"]["wafer_maps"]["period"]
    assert _drawn(mixed) == _drawn(naive)


def test_reversed_period_error_names_values_and_gives_a_corrected_call(registered, workdir):
    result = call(registered, "load_wafer_maps", oper=PT1H, lot_ids=["LOTA"],
                  start_time="2026-12-06T09:00:00", end_time="2026-12-06T00:00:00+09:00")

    assert result["status"] == "error"
    error = result["error"]
    assert "2026-12-06T09:00:00" in error and "2026-12-06T00:00:00" in error
    assert "start_time='2026-12-06T00:00:00', end_time='2026-12-07T00:00:00'" in error
    assert "keep every other argument" in error


def test_lot_history_reads_a_mixed_period_as_kst(registered, workdir):
    # Fixture event: LOTA at 2026-11-01 03:00:00 local; 2026-11-01T00:00:00Z is 09:00 KST.
    result = call(registered, "query_lot_history", categories=["fdc_alarm"],
                  start_time="2026-11-01T00:00:00", end_time="2026-11-01T00:00:00Z")

    assert result["status"] == "success", result
    summary = next(t for t in result["tables"] if t["table_id"] == "lot_summary")
    assert [row["lot_id"] for row in summary["preview_rows"]] == ["LOTA"]


def test_cumulative_map_states_its_period(registered, workdir, tmp_path):
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.execute("INSERT INTO DF_SYMBOL_BIN VALUES ('4SS', ?, 'AB', 'AB')", (PT1H,))
    result = call(registered, "load_wafer_maps", lot_cd="4SS", oper=PT1H, all_time=True, aggregate={})

    assert result["status"] == "success", result
    assert result["summary"].startswith("기간: 전체 기간(all_time 명시)")


def test_turn_context_gives_kst_times_in_the_form_tools_read(registered):
    context = registered.hooks["pre_llm_call"](session_id="s1", turn_id="t1")["context"]
    section = context[context.index("## Current turn time"):]

    stamps = re.findall(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\S*", section)
    assert len(stamps) == 3 and all(re.fullmatch(r"[\d\-T:]+[.,]?", s) for s in stamps), stamps
    assert re.search(r"start_time=\d{4}-\d{2}-\d{2}T00:00:00", section)


def _map_panels(result):
    """Subplot titles of the interactive map, in panel order, and its (group, member count) manifest rows."""
    html = next(ref for ref in result["artifact_refs"] if ref["mime"] == "text/html")
    page = (Path(result["result_dir"]) / html["filename"]).read_text(encoding="utf-8")
    start = page.index('"annotations":') + len('"annotations":')
    titles = [note["text"] for note in json.JSONDecoder().raw_decode(page[start:].lstrip())[0]]
    return titles, [(row["group_id"], row["member_count"]) for row in _table(result, "wafer_map_manifest")]


def test_maps_of_several_lots_are_one_sequence_unless_groups_are_named(registered, workdir):
    plain = call(registered, "load_wafer_maps", oper=PT1H, lot_ids=["LOTB", "LOTA"], render_maps=True)
    assert _map_panels(plain) == (["LOTA / WF 1", "LOTA / WF 2", "LOTB / WF 1"], [("all", "3")])
    named = call(registered, "load_wafer_maps", oper=PT1H, wafer_groups=[
        {"label": "good", "lot_id": "LOTB", "wf_ids": [1]}, {"label": "bad", "lot_id": "LOTA", "wf_ids": [1, 2]}])
    assert _map_panels(named) == (["good · LOTB #1", "bad · LOTA #1", "bad · LOTA #2"], [("good", "1"), ("bad", "2")])
    data = call(registered, "load_wafer_maps", oper=PT1H, lot_ids=["LOTA"])
    assert not [ref for ref in data["artifact_refs"] if ref["mime"] == "text/html"]
