"""A test's process name is stored as 'PT1H' or 'PT1H TEST'; every tool reads the two as one test."""
import csv
import json
import sqlite3
from datetime import datetime, timedelta

import pytest

from conftest import measurement, plugin_module
from test_period_report import GMS, METADATA, PARAM_META, PERIODS, edge_rows, outcome, recent
from test_yield_plugin import RecordingContext, call, registered  # registered is a fixture

names = plugin_module("tools.process_names")
data = plugin_module("tools.yield_report_data")
analysis = plugin_module("tools.report_analysis")
scatter = plugin_module("tools.report_scatter")
maps = plugin_module("tools.load_wafer_maps")
H, C = "PT1H TEST", "PT1C TEST"


@pytest.mark.parametrize("test", names.TESTS)
def test_both_spellings_name_one_test(test):
    for written in (test, f"{test} TEST", f" {test.lower()}  test "):
        assert names.canonical_process(written) == f"{test} TEST"
        assert names.process_spellings(written) == (test, f"{test} TEST")


@pytest.mark.parametrize("other", ["ETCH STEP", "PT1H TEST 2", ""])
def test_any_other_process_name_is_kept_as_written(other):
    assert names.canonical_process(other) == other
    assert names.process_spellings(other) == (other,)


def test_spelling_binds_cover_every_spelling_once():
    binds = names.spelling_binds("t", ["PT1H", "PT1H TEST", "PT2H TEST", "ETCH"])
    assert list(binds.values()) == ["PT1H", "PT1H TEST", "PT2H", "PT2H TEST", "ETCH"]
    assert names.bind_slots(binds) == ":t0, :t1, :t2, :t3, :t4"


def test_canonical_sql_reads_both_spellings_as_one_name(tmp_path):
    with sqlite3.connect(tmp_path / "names.db") as db:
        db.execute("CREATE TABLE T (P)")
        db.executemany("INSERT INTO T VALUES (?)", [("PT1H",), ("PT1H TEST",), ("PT2H",), ("ETCH STEP",), (None,)])
        found = db.execute(f"SELECT DISTINCT {names.canonical_process_sql('P')} FROM T ORDER BY 1").fetchall()
    assert [name for name, in found] == [None, "ETCH STEP", "PT1H TEST", "PT2H TEST"]


# ---- latest measurement ------------------------------------------------------------------------------------

@pytest.fixture
def mixed_latest(report_db):
    report_db.insert("DF_WF_ALL_PRB_V2", [
        measurement("4SS", "LOTA", "1", "PT1H TEST", "PT1H", 0.5, "2026-11-20 21:30:00"),
        measurement("4SS", "LOTA", "2", "PT1H", "PT1H", 0.5, "2026-11-22 09:00:00"),
        measurement("4SS", "LOTA", "1", "PT1C", "PT1C", 0.5, "2026-11-10 10:00:00"),
        measurement("4SS", "LOTA", "2", "PT1C TEST", "PT1C", 0.5, "2026-11-25 10:00:00"),
        measurement("4SS", "LOTA", "3", "PT2H", "PT2H", 0.5, "2026-11-28 10:00:00"),
    ])
    return report_db


def test_latest_measurement_is_the_newest_of_both_spellings(mixed_latest):
    assert data.latest_measurement("4SS", "PT1H") == datetime(2026, 11, 22, 9)
    assert data.latest_measurement("4SS", "PT1C") == datetime(2026, 11, 25, 10)
    assert data.latest_measurement("4SS", "PT2H TEST") == datetime(2026, 11, 28, 10)


def test_latest_measurement_binds_both_spellings_and_caches_them_as_one(mixed_latest):
    data.latest_measurement("4SS", "PT1H")
    data.latest_measurement("4SS", "PT1H TEST")
    assert len(mixed_latest.statements) == 1
    assert "PROCESS IN (:process0, :process1)" in mixed_latest.statements[0]


def test_latest_measurement_tool_accepts_the_bare_name(mixed_latest, workdir):
    context = RecordingContext()
    plugin_module("__init__").register(context)
    out = call(context, "get_latest_measurement", lot_cd="4SS", test="PT1H")
    assert out["status"] == "success", out
    assert [(row["test"], row["measurement_date"]) for row in out["tables"][0]["preview_rows"]] == [(H, "2026-11-22")]


# ---- period report, analysis scope, scatter ----------------------------------------------------------------

RESPELL = {
    # Odd measurement days lose ' TEST': a wafer's retests end up under different names.
    "by_test": "UPDATE DF_WF_ALL_PRB_V2 SET PROCESS=REPLACE(PROCESS, ' TEST', '') "
               "WHERE CAST(SUBSTR(MEASURETIME_START, 9, 2) AS INTEGER) % 2 = 1",
    # Every other row: even the parameter rows of one test disagree.
    "by_row": "UPDATE DF_WF_ALL_PRB_V2 SET PROCESS=REPLACE(PROCESS, ' TEST', '') WHERE rowid % 2 = 0",
    "all_bare": "UPDATE DF_WF_ALL_PRB_V2 SET PROCESS=REPLACE(PROCESS, ' TEST', '')",
}
RESPELL_SMALL_TABLES = [
    "UPDATE DF_ALL_PARA_PRB SET PROC_GBN_CD=PROC_GBN_CD||' TEST' WHERE PARAM_NM='BIN1'",
    "UPDATE DF_PARAM_META SET PROCESS=PROCESS||' TEST' WHERE PARAM_NM='BIN1'",
]


def respell(tmp_path, how):
    with sqlite3.connect(tmp_path / "report.db") as db:
        changed = db.execute(RESPELL[how]).rowcount
        for statement in RESPELL_SMALL_TABLES:
            db.execute(statement)
        spellings = {name for name, in db.execute("SELECT DISTINCT PROCESS FROM DF_WF_ALL_PRB_V2")}
    assert changed and "PT1H" in spellings and (how == "all_bare") != ("PT1H TEST" in spellings)
    data.LATEST_MEASUREMENTS.clear()


def load(report_db, rows):
    report_db.insert("DF_WF_ALL_PRB_V2", rows)
    report_db.insert("DF_ALL_PARA_PRB", METADATA)
    report_db.insert("DF_PARAM_META", PARAM_META)
    for table, gms in GMS.items():
        report_db.insert(table, gms)


def reports(lot_cd, periods):
    """Every report; its metadata rows are DF_ALL_PARA_PRB as stored, so only their PROC_GBN_CD is renamed."""
    found = [outcome(data.fetch_period_report, lot_cd, period, report_tests=tests)
             for period in periods for tests in (None, [H], [C], [H, C])]
    for report in found:
        if isinstance(report, dict):
            report["metadata"] = [(names.canonical_process(row[0]), *row[1:]) for row in report["metadata"]]
    return found


@pytest.mark.parametrize("how", RESPELL)
def test_period_report_is_the_same_however_the_process_is_spelled(report_db, tmp_path, how):
    load(report_db, edge_rows())
    expected = reports("4SS", PERIODS)
    assert {row["process"] for report in expected if isinstance(report, dict) for row in report["yield_long"]} == {H, C}
    respell(tmp_path, how)
    assert reports("4SS", PERIODS) == expected


@pytest.mark.parametrize("how", ["by_test", "all_bare"])
def test_analysis_scope_and_scatter_are_the_same_however_the_process_is_spelled(report_db, tmp_path, how):
    load(report_db, edge_rows())
    spec = analysis.ReportAnalysis(months=1, weeks=1, days=1, parameters_per_direction=1, bins_per_test=1,
                                   tests=["PT1H", "PT1C TEST"])
    assert spec.tests == [H, C]
    bounds = datetime(2026, 11, 2), datetime(2026, 11, 9), datetime(2026, 11, 16)

    def observed():
        return analysis.analysis_scope("4SS", spec), sorted(scatter._scatter_rows("4SS", [H, C], *bounds, 3), key=repr)

    expected = observed()
    assert expected[1] and {row[0] for row in expected[1]} <= {H, C}
    respell(tmp_path, how)
    assert observed() == expected


def test_parameter_listed_under_both_spellings_is_one_parameter(report_db, tmp_path):
    load(report_db, edge_rows())
    periods = [recent(weeks=3, grains=["week"])]
    bounds = datetime(2026, 11, 2), datetime(2026, 11, 9), datetime(2026, 11, 16)
    expected = reports("4SS", periods), sorted(scatter._scatter_rows("4SS", [H, C], *bounds, 3), key=repr)
    with sqlite3.connect(tmp_path / "report.db") as db:
        db.execute("INSERT INTO DF_ALL_PARA_PRB SELECT LOT_CD, PROC_GBN_CD||' TEST', PARAM_NM, PARAM_SEQNO, "
                   "PARAM_KIND_CD, YIELD_TABLE FROM DF_ALL_PARA_PRB")
        db.execute("INSERT INTO DF_PARAM_META SELECT SOURCE_ID, LOT_CD, PROCESS||' TEST', PARAM_NM, UNIT, BETTER_WHEN "
                   "FROM DF_PARAM_META")
    assert reports("4SS", periods) == expected[0]
    assert sorted(scatter._scatter_rows("4SS", [H, C], *bounds, 3), key=repr) == expected[1]
    assert len(data.fetch_parameter_metadata("4SS")) == len(expected[0][0]["metadata"]) == 5


def test_report_statements_bind_both_spellings_on_a_bare_column(report_db):
    load(report_db, edge_rows())
    data.fetch_period_report("4SS", recent(weeks=3), report_tests=[H])
    scatter._scatter_rows("4SS", [H], datetime(2026, 11, 2), datetime(2026, 11, 9), datetime(2026, 11, 16), 3)
    wafer = [sql for sql in report_db.statements if "DF_WF_ALL_PRB_V2" in sql and "MAX(" not in sql]
    assert len(wafer) == 3
    for sql in wafer:
        where = sql[sql.index("WHERE LOT_CD=:lot"):]
        assert "AND PROCESS IN (:" in where and ", :" in where
        assert "PROCESS||" not in where.split("AND (MEASURETIME_START")[0]


# ---- wafer maps --------------------------------------------------------------------------------------------

@pytest.fixture
def mixed_maps(registered, workdir, tmp_path):
    """LOTA/1 and LOTB/1 stay 'PT1H TEST'; LOTA/2 and its bin definition are stored as 'PT1H'."""
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.execute("UPDATE DF_BIN_JSON SET oper_det_desc='PT1H' WHERE lot_id='LOTA' AND wf_id=2")
        db.execute("INSERT INTO DF_SYMBOL_BIN VALUES ('4SS', 'PT1H', 'AB', 'AB')")
    return registered


def _dies(result):
    table = next(t for t in result["tables"] if t["table_id"] == "wafer_map_dies")
    with open(table["csv_path"], newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


@pytest.mark.parametrize("oper", ["PT1H", None])
def test_bin_maps_of_mixed_spellings_come_back_as_one_test(mixed_maps, oper):
    args = {"oper": oper} if oper else {}
    result = call(mixed_maps, "load_wafer_maps", wafer_groups=[{"label": "A", "lot_id": "LOTA", "wf_ids": [1, 2]}], **args)
    assert result["status"] == "success", result
    dies = _dies(result)
    assert {die["oper"] for die in dies} == {H} and {die["wf_id"] for die in dies} == {"1", "2"}
    assert {die["fail_bin_name"] for die in dies if die["bin"] == "AB"} == {"AB"}   # the 'PT1H' definition applies to both


def test_fail_colors_match_either_spelling(mixed_maps, tmp_path):
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.execute("CREATE TABLE DF_BIN_SYMBOL_CD_REGEXP (fab, lot_cd, oper_desc, prmt_nm, prmt_seq, prb_prmt_sym_cd)")
        db.executemany("INSERT INTO DF_BIN_SYMBOL_CD_REGEXP VALUES (?, ?, ?, ?, ?, ?)",
                       [("M14", "4SS", "PT1H TEST", "LATE(A)", 9, "AB"), ("M14", "4SS", "PT1H", "EARLY(B)", 3, "AB")])
    result = call(mixed_maps, "load_wafer_maps", oper="PT1H",
                  wafer_groups=[{"label": "A", "lot_id": "LOTA", "wf_ids": [1, 2]}])
    colors = result["scope"]["bin_fail_colors"]
    assert colors["status"] == "applied" and colors["die_counts"] == {"EARLY(B)": 3}


def test_cumulative_map_counts_both_spellings_and_groups_them_as_one_test(mixed_maps):
    population = dict(lot_cd="4SS", oper="PT1H", all_time=True)
    combined = call(mixed_maps, "load_wafer_maps", **population, aggregate={})
    assert combined["status"] == "success", combined
    assert combined["scope"]["map_aggregate"]["measurement_count"] == 3
    by_test = call(mixed_maps, "load_wafer_maps", **population,
                   aggregate={"matrix": {"rows": {"source": "map", "field": "OPER_DET_DESC"}}})
    groups = next(t for t in by_test["tables"] if t["table_id"] == "wafer_map_groups")["preview_rows"]
    assert [(g["group_id"], g["measurement_count"], g["fail_count"]) for g in groups] == [(H, 3, 3)]


def test_recent_map_window_anchors_on_the_newest_of_both_spellings(mixed_maps, tmp_path, monkeypatch):
    path = tmp_path / "oracle.db"
    with sqlite3.connect(path) as db:
        db.execute("UPDATE DF_BIN_JSON SET end_tm='2026-11-12 01:00:00' WHERE oper_det_desc='PT1H'")

    def connect():
        connection = plugin_module("oracle").get_oracle_connection()
        connection.create_function("TRUNC", 1, lambda text: text and text[:10] + " 00:00:00")
        connection.row_factory = lambda _, row: tuple(
            datetime.fromisoformat(value) if isinstance(value, str) else value for value in row)
        return connection

    monkeypatch.setattr(maps, "_connection", connect)
    for oper in ("PT1H", "PT1H TEST"):
        start, end = maps.recent_map_window("4SS", oper, 1)
        assert (start, end) == (datetime(2026, 11, 9), datetime(2026, 11, 13))


def test_weekly_bin_comparison_counts_both_spellings_under_one_test(mixed_maps):
    bins = plugin_module("tools.report_bin_maps")
    start = datetime(2026, 10, 26)
    artifacts, facts = bins.report_bin_maps("4SS", [H], start, start + timedelta(weeks=2), start + timedelta(weeks=3))
    assert list(facts) == [H] and facts[H]["measurements"] == [3, 0] and facts[H]["occurrences"] == {"AB": 3}
    assert facts[H]["unclassified"] == [0, 0]
    assert [artifact["kind"] for artifact in artifacts] == ["wafer-map"]   # what puts them in the session gallery


def test_saved_wafer_item_keeps_one_test_under_either_spelling(mixed_maps, tmp_path, monkeypatch):
    monkeypatch.setenv("HERMES_HOME", str(tmp_path / "employee" / ".hermes"))
    group = [{"lot_id": "LOTA", "wf_ids": [1]}]
    create = lambda **item: json.loads(mixed_maps.tools["kanban_create"]["handler"](
        dict(wafer_groups=group, **item), task_id=None, session_id="s1"))
    assert create(title="옛 항목", oper="PT1H")["status"] == "success"
    items = plugin_module("wafer_items")
    conn = items._connect()   # an item saved before the names were unified
    conn.execute("UPDATE items SET oper='PT1H'")
    conn.commit()
    conn.close()
    assert create(title="옛 항목", oper="PT1H TEST")["status"] == "success"
    assert create(title="옛 항목", oper="PT1C")["status"] == "error"
    for oper in ("PT1H", "PT1H TEST", "pt1h"):
        saved = json.loads(mixed_maps.tools["kanban_create"]["handler"](
            dict(title="불량", wafer_groups=group, oper=oper), task_id=None, session_id="s1"))
        assert saved["status"] == "success" and saved["wafer_item"]["oper"] == H, saved


# ---- query_db ----------------------------------------------------------------------------------------------

@pytest.fixture
def runs(registered, workdir, tmp_path):
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.execute("CREATE TABLE RUNS (ID, PROCESS, PARAM_NM)")
        db.executemany("INSERT INTO RUNS VALUES (?, ?, ?)", [
            (1, "PT1H TEST", "PT1H"), (2, "PT1H", "PT1H"), (3, "PT1C", "PT1C"), (4, "PT1C TEST", "PT1H TEST"),
            (5, "ETCH", "X"), (6, None, "X")])
        db.execute("INSERT INTO USER_TABLES VALUES ('RUNS')")
        db.executemany("INSERT INTO USER_TAB_COLUMNS VALUES ('RUNS', ?, ?, ?)",
                       [("ID", "NUMBER", 1), ("PROCESS", "VARCHAR2", 2), ("PARAM_NM", "VARCHAR2", 3)])
    return registered


def ids(ctx, *filters):
    out = call(ctx, "query_db", table="RUNS", columns=["ID"], filters=list(filters),
               order_by=[{"column": "ID"}])
    assert out["status"] in ("success", "empty"), out
    return [row["ID"] for row in out["tables"][0]["preview_rows"]]


@pytest.mark.parametrize("asked", ["PT1H", "PT1H TEST"])
def test_query_db_process_filter_finds_both_spellings(runs, asked):
    assert ids(runs, {"column": "process", "op": "eq", "value": asked}) == [1, 2]
    assert ids(runs, {"column": "PROCESS", "op": "ne", "value": asked}) == [3, 4, 5]
    assert ids(runs, {"column": "PROCESS", "op": "in", "value": [asked, "ETCH"]}) == [1, 2, 5]


def test_query_db_expands_only_process_columns_and_known_tests(runs):
    assert ids(runs, {"column": "PARAM_NM", "value": "PT1H"}) == [1, 2]            # bin category: exact
    assert ids(runs, {"column": "PARAM_NM", "op": "in", "value": ["PT1H"]}) == [1, 2]
    assert ids(runs, {"column": "PROCESS", "value": "ETCH"}) == [5]
    assert ids(runs, {"column": "PROCESS", "op": "gt", "value": "PT1H"}) == [1]    # ordering ops stay literal


def test_query_db_in_takes_a_list_and_other_ops_a_scalar(runs):
    assert ids(runs, {"column": "ID", "op": "in", "value": [1, 3, 9]}) == [1, 3]
    for bad in ({"column": "ID", "op": "in", "value": 1}, {"column": "ID", "op": "in", "value": []},
                {"column": "ID", "op": "eq", "value": [1]}, {"column": "ID", "op": "in", "value": [None]}):
        assert call(runs, "query_db", table="RUNS", filters=[bad])["status"] == "error"
