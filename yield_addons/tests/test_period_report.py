"""Report figures worked out by hand from a few rows, and how many statements a report costs on the big wafer table."""
from dataclasses import asdict
from datetime import date, datetime

import pytest

from conftest import measurement, plugin_module

data = plugin_module("tools.yield_report_data")
analysis = plugin_module("tools.report_analysis")
scatter = plugin_module("tools.report_scatter")
H, C = "PT1H TEST", "PT1C TEST"
UNORDERED = ("lot_parameter_stats", "lot_wafer_members", "wafer_parameter_stats")


def parameter_rows(lot_cd, lot_id, wafer, process, start, values, **keys):
    return [measurement(lot_cd, lot_id, wafer, process, param, value, start, **keys)
            for param, value in values.items()]


def edge_rows():
    """2026-11-02 is a Monday (ISO week 45). The newest PT1H test starts on 2026-11-20."""
    rows = []

    def add(*args, **keys):
        rows.extend(parameter_rows(*args, **keys))

    # Retest inside the period: only the 11-12 test of LOTA/1 counts, and it moves to week 46.
    add("4SS", "LOTA", "1", H, "2026-11-03 08:00:00", {"PT1H": 0.5, "BIN1": 0.25, "VTH": 1.5})
    add("4SS", "LOTA", "1", H, "2026-11-12 08:00:00", {"PT1H": 0.75, "BIN1": 0.125})
    add("4SS", "LOTA", "2", H, "2026-11-04 08:00:00", {"PT1H": 0.875, "BIN1": 0.0625, "VTH": 2.0})
    add("4SS", "LOTA", "2", C, "2026-11-05 08:00:00", {"PT1C": 0.5, "BIN1": 0.25})
    # A PT1C retest after the PT1H base date is outside every recent period and still hides 11-05.
    add("4SS", "LOTA", "1", C, "2026-11-05 10:00:00", {"PT1C": 0.625})
    add("4SS", "LOTA", "1", C, "2026-11-25 10:00:00", {"PT1C": 0.25})
    # Same start: the later end wins.
    add("4SS", "LOTB", "1", H, "2026-11-10 08:00:00", {"PT1H": 0.25}, end="2026-11-10 09:00:00")
    add("4SS", "LOTB", "1", H, "2026-11-10 08:00:00", {"PT1H": 0.5}, end="2026-11-10 09:30:00")
    # Same start and end: both tests stay.
    add("4SS", "LOTB", "2", H, "2026-11-10 10:00:00", {"PT1H": 0.5, "BIN1": 0.5}, end="2026-11-10 11:00:00")
    add("4SS", "LOTB", "2", H, "2026-11-10 10:00:00", {"PT1H": 0.75, "BIN1": 0.25}, end="2026-11-10 11:00:00")
    # Same start, one end NULL: Oracle sorts the NULL end newest.
    add("4SS", "LOTB", "3", H, "2026-11-11 08:00:00", {"PT1H": 0.375}, end=None)
    add("4SS", "LOTB", "3", H, "2026-11-11 08:00:00", {"PT1H": 0.875}, end="2026-11-11 09:00:00")
    add("4SS", "LOTB", "4", H, "2026-11-09 08:00:00", {"PT1H": None, "BIN1": None})
    # Older test before the period, newest inside it; October rows for the month grain.
    add("4SS", "LOTC", "1", H, "2026-10-20 08:00:00", {"PT1H": 0.5})
    add("4SS", "LOTC", "1", H, "2026-11-18 08:00:00", {"PT1H": 0.625})
    add("4SS", "LOTC", "2", H, "2026-10-28 08:00:00", {"PT1H": 0.25, "BIN1": 0.75})
    add("4SS", "LOTD", "1", H, "2026-11-20 23:59:59", {"PT1H": 1.0})
    # Exactly on the period bounds: the first instant of 11-02 is inside, the first instant after 11-20 is not.
    add("4SS", "LOTA", "3", H, "2026-11-02 00:00:00", {"PT1H": 0.5})
    add("4SS", "LOTD", "1", C, "2026-11-21 00:00:00", {"PT1C": 0.5})
    # No wafer identity: never deduplicated.
    add("4SS", None, "1", H, "2026-11-06 08:00:00", {"PT1H": 0.5})
    add("4SS", None, "1", H, "2026-11-13 08:00:00", {"PT1H": 0.25})
    add("4SS", "LOTA", None, H, "2026-11-07 08:00:00", {"PT1H": 0.125})
    add("4SS", "LOTA", None, H, "2026-11-14 08:00:00", {"PT1H": 0.0625})
    # A NULL start sorts newest in Oracle and has no date, so LOTE/1 disappears.
    add("4SS", "LOTE", "1", H, None, {"PT1H": 0.5})
    add("4SS", "LOTE", "1", H, "2026-11-16 08:00:00", {"PT1H": 0.75})
    add("4SS", "LOTE", "2", H, "2026-11-16 08:00:00", {"PT1H": 0.25})
    # WEEK_HYNIX is read as stored, not derived from the date.
    add("4SS", "LOTF", "1", H, "2026-11-17 08:00:00", {"PT1H": 0.5}, week="2026-99")
    add("4SS", "LOTF", "2", H, "2026-11-17 08:00:00", {"PT1H": 0.25}, week=None)
    add("4SS", "LOTF", "3", H, "2026-11-17 08:00:00", {"PT1H": 0.125}, gorupkey=None)
    # Another product never hides or joins 4SS rows.
    add("5TT", "LOTA", "1", H, "2026-11-19 08:00:00", {"PT1H": 0.5})
    add("5TT", "LOTD", "1", H, "2026-11-28 08:00:00", {"PT1H": 0.5})
    # 6UU does not display PT1H, so only the lot statistics carry it.
    add("6UU", "LOTU", "1", H, "2026-11-10 08:00:00", {"PT1H": 0.5, "BIN1": 0.25})
    add("6UU", "LOTU", "1", H, "2026-11-12 08:00:00", {"PT1H": 0.75, "BIN1": 0.5})
    add("6UU", "LOTU", "2", C, "2026-11-12 08:00:00", {"PT1C": 0.75})
    return rows


METADATA = [
    ("4SS", "PT1H", "PT1H", 1, "B", "o"), ("4SS", "PT1H", "BIN1", 2, "B", "o "), ("4SS", "PT1H", "VTH", 3, "I", "x"),
    ("4SS", "PT1C", "PT1C", 1, "B", "o"), ("4SS", "PT1C", "BIN1", 2, "B", "o"),
    ("6UU", "PT1H", "BIN1", 1, "B", "o"), ("6UU", "PT1C", "PT1C", 1, "B", "o"),
]
PARAM_META = [("wafer_parameter", "4SS", process, param, "fraction", better)
              for process, param, better in (("PT1H", "PT1H", "higher"), ("PT1H", "BIN1", "lower"),
                                             ("PT1H", "VTH", "none"), ("PT1C", "PT1C", "higher"))]
GMS = {"DF_GMS_YIELD_WEEKLY": [("4SS", "202646", 90, 80, 70), ("4SS", "202647", 91, 81, 71)],
       "DF_GMS_YIELD_MONTHLY": [("4SS", "202611", 92, 82, 72)],
       "DF_GMS_YIELD_DAILY": [("4SS", "20261112", 93, 83, 73)]}


@pytest.fixture
def edge_db(report_db):
    report_db.insert("DF_WF_ALL_PRB_V2", edge_rows())
    report_db.insert("DF_ALL_PARA_PRB", METADATA)
    report_db.insert("DF_PARAM_META", PARAM_META)
    for table, rows in GMS.items():
        report_db.insert(table, rows)
    return report_db


def outcome(fetch, *args, **kwargs):
    """The report as plain data, or the refusal; lists the SQL leaves unordered are sorted."""
    try:
        report = asdict(fetch(*args, **kwargs))
    except ValueError as exc:
        return str(exc)
    for name in UNORDERED:
        report[name] = sorted(report[name], key=lambda row: [(value is not None, str(value)) for value in row.values()])
    return report


def recent(**window):
    return data.RecentPeriod(kind="recent", **window)


PERIODS = [
    recent(weeks=4, grains=["month", "week", "day"]), recent(months=2), recent(days=10),
    data.ExplicitWeeks(kind="weeks", weeks=["2026-45", "2026-47"]),
    data.ExplicitMonths(kind="months", months=["2026-10", "2026-11"]),
    data.ExplicitDays(kind="days", days=["2026-11-10", "2026-11-12", "2026-11-25"]),
]


def test_period_report_counts_each_wafers_newest_test(edge_db):
    """These figures only come out when each named rule is applied."""
    report = data.fetch_period_report("4SS", recent(weeks=3, grains=["week", "day"]))
    assert report.window["base_date"] == "2026-11-20" and report.window["start"] == "2026-11-02"
    wafers = {(row["lot_id"], row["wf_id"]): row for row in report.wafer_parameter_stats
              if row["grain"] == "all" and row["param"] == "PT1H"}
    assert wafers["LOTA", "1"]["value_sum"] == 0.75                      # retest replaces 11-03
    assert wafers["LOTB", "1"]["value_sum"] == 0.5                       # later end wins a start tie
    assert (wafers["LOTB", "2"]["value_sum"], wafers["LOTB", "2"]["value_count"]) == (1.25, 2)  # full tie keeps both
    assert wafers["LOTB", "3"]["value_sum"] == 0.375                     # NULL end is newest
    assert (wafers["LOTB", "4"]["value_sum"], wafers["LOTB", "4"]["value_count"]) == (0.0, 0)   # NULL values
    assert (wafers[None, "1"]["value_count"], wafers["LOTA", None]["value_count"]) == (2, 2)    # no identity: kept
    assert ("LOTE", "1") not in wafers and ("LOTE", "2") in wafers       # NULL start hides LOTE/1
    assert not any(row["process"] == C and row["wf_id"] == "1" for row in report.wafer_parameter_stats)  # 11-25 retest
    weeks = {row["week"]: row for row in report.counts["week"]}
    assert weeks["2026-45"]["wafer_count"] == 2 and weeks["2026-46"]["wafer_count"] == 5
    assert weeks["2026-47"]["wafer_count"] == 3                          # LOTF/1 is in week 2026-99, LOTF/2 in none
    assert report.period_wafer_count == 12 and report.period_lot_count == 6


def test_yield_is_the_mean_over_wafers_in_every_requested_bucket(edge_db):
    def yields(period, grain):
        return {row["bucket"]: row["value"] for row in data.fetch_period_report("4SS", period).yield_long
                if (row["grain"], row["process"], row["param"]) == (grain, H, "PT1H")}

    assert yields(recent(weeks=3), "week")["2026-45"] == (0.875 + 0.5 + 0.5 + 0.125) / 4
    months = yields(recent(months=2), "month")
    assert set(months) == {"2026-10", "2026-11"} and months["2026-10"] == 0.25  # LOTC/1 was retested in November


def test_analysis_base_date_is_the_newest_of_its_tests(edge_db):
    def scope(lot_cd, tests):
        return analysis.analysis_scope(lot_cd, analysis.ReportAnalysis(
            months=1, weeks=1, days=1, parameters_per_direction=1, bins_per_test=1, tests=tests))

    assert scope("4SS", [H]) == ([H], date(2026, 11, 20))
    assert scope("4SS", [H, C]) == ([H, C], date(2026, 11, 25))
    with pytest.raises(ValueError):
        scope("5TT", [C])


def test_scatter_scores_each_parameter_by_its_better_direction(report_db):
    """PT1H (higher is better) and BIN1 (lower is better) both fall from 0.75 to 0.25; the split belongs to the later week."""
    report_db.insert("DF_PARAM_META", PARAM_META)
    report_db.insert("DF_WF_ALL_PRB_V2", [
        *parameter_rows("4SS", "LOTA", "1", H, "2026-11-03 08:00:00", {"PT1H": 0.75, "BIN1": 0.75}),
        *parameter_rows("4SS", "LOTB", "1", H, "2026-11-09 00:00:00", {"PT1H": 0.25, "BIN1": 0.25})])
    _, tables, facts = scatter.build_report_scatter("4SS", [H], *(datetime(2026, 11, day) for day in (2, 9, 16)))
    ranked = {row["parameter"]: (row["direction"], row["score"], row["previous_mean"], row["recent_mean"])
              for row in tables[0].rows}
    assert ranked == {"PT1H": ("deteriorated", -100.0, 0.75, 0.25), "BIN1": ("improved", 100.0, 0.75, 0.25)}
    assert (facts["deteriorated"], facts["improved"], facts["point_count"]) == (1, 1, 4)


def wafer_table_statements(db, fetch, *args, **kwargs):
    del db.statements[:]
    fetch(*args, **kwargs)
    return sum("DF_WF_ALL_PRB_V2" in sql for sql in db.statements)


def test_period_report_reads_the_wafer_table_twice(edge_db):
    one, three = recent(weeks=3), recent(weeks=3, grains=["month", "week", "day"])
    assert wafer_table_statements(edge_db, data.fetch_period_report, "4SS", one) == 3    # base date not cached yet
    assert wafer_table_statements(edge_db, data.fetch_period_report, "4SS", three) == 2
    assert wafer_table_statements(edge_db, data.fetch_period_report, "4SS", one, report_tests=[H, C]) == 2
    assert wafer_table_statements(edge_db, data.fetch_period_report, "4SS",
                                  data.ExplicitWeeks(kind="weeks", weeks=["2026-46"])) == 2
    data.LATEST_MEASUREMENTS.clear()
    assert wafer_table_statements(edge_db, data.fetch_period_report, "4SS", three, base=date(2026, 11, 20)) == 2


def test_analysis_runs_six_period_statements_and_one_scatter(edge_db, monkeypatch):
    """Three period tables at two statements each, the base date per test, and the scatter."""
    spec = analysis.ReportAnalysis(months=2, weeks=3, days=10, parameters_per_direction=3, bins_per_test=3)
    monkeypatch.setattr(plugin_module("tools.report_bin_maps"), "report_bin_maps", lambda *_, **__: ([], {}))
    assert wafer_table_statements(edge_db, analysis.build_report_analysis, "4SS", spec) == 2 + 3 * 2 + 1
