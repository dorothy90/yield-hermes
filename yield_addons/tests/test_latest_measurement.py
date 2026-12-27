"""One cached latest-measurement lookup serves the tool and the reports; products come from the small table."""
from datetime import datetime

import pytest

from conftest import measurement, plugin_module
from test_yield_plugin import RecordingContext, call

data = plugin_module("tools.yield_report_data")
H, C = "PT1H TEST", "PT1C TEST"


@pytest.fixture
def db(report_db):
    report_db.insert("DF_WF_ALL_PRB_V2", [
        measurement("4SS", "LOTA", "1", H, "PT1H", 0.5, "2026-11-03 08:00:00"),
        measurement("4SS", "LOTA", "1", H, "PT1H", 0.5, "2026-11-20 21:30:00"),
        measurement("4SS", "LOTA", "1", C, "PT1C", 0.5, "2026-11-25 10:00:00"),
        measurement("5TT", "LOTZ", "1", H, "PT1H", 0.5, "2026-12-01 00:00:00"),
        measurement(" 7VV ", "LOTV", "1", H, "PT1H", 0.5, "2026-12-01 00:00:00"),
    ])
    return report_db


def wafer_table_statements(db):
    return sum("DF_WF_ALL_PRB_V2" in sql for sql in db.statements)


def test_latest_measurement_is_cached_per_product_and_test_until_it_expires(db, monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(data.LATEST_MEASUREMENTS, "clock", lambda: now[0])
    assert data.latest_measurement("4SS", H) == datetime(2026, 11, 20, 21, 30)
    assert data.latest_measurement("4SS", H) == datetime(2026, 11, 20, 21, 30)
    assert wafer_table_statements(db) == 1
    assert data.latest_measurement("4SS", C) == datetime(2026, 11, 25, 10)
    assert data.latest_measurement("NONE", H) is None
    assert wafer_table_statements(db) == 3
    db.insert("DF_WF_ALL_PRB_V2", [measurement("4SS", "LOTB", "1", H, "PT1H", 0.5, "2026-11-22 09:00:00")])
    now[0] += data.LATEST_MEASUREMENTS.seconds - 1
    assert data.latest_measurement("4SS", H) == datetime(2026, 11, 20, 21, 30)
    now[0] += 1
    assert data.latest_measurement("4SS", H) == datetime(2026, 11, 22, 9)
    assert wafer_table_statements(db) == 4


def test_failed_lookup_is_not_cached(db, monkeypatch):
    working = data._report_cursor

    def down():
        raise RuntimeError("down")

    monkeypatch.setattr(data, "_report_cursor", down)
    with pytest.raises(RuntimeError):
        data.latest_measurement("4SS", H)
    monkeypatch.setattr(data, "_report_cursor", working)
    assert data.latest_measurement("4SS", H) == datetime(2026, 11, 20, 21, 30)


@pytest.fixture
def registered(db):
    ctx = RecordingContext()
    plugin_module("__init__").register(ctx)
    return ctx


def rows(payload):
    return [{key: row[key] for key in ("lot_cd", "test", "latest_measurement", "measurement_date")}
            for row in payload["tables"][0]["preview_rows"]]


def test_get_latest_measurement_tool_reports_each_test(registered, workdir, db):
    out = call(registered, "get_latest_measurement", lot_cd=" 4SS ")
    assert out["status"] == "success", out
    assert rows(out) == [
        dict(lot_cd="4SS", test=H, latest_measurement="2026-11-20T21:30:00", measurement_date="2026-11-20"),
        dict(lot_cd="4SS", test=C, latest_measurement="2026-11-25T10:00:00", measurement_date="2026-11-25"),
        dict(lot_cd="4SS", test="PT2H TEST", latest_measurement=None, measurement_date=None)]
    assert "PT1H TEST 2026-11-20" in out["summary"] and "PT1C TEST 2026-11-25" in out["summary"]
    one = call(registered, "get_latest_measurement", lot_cd="4SS", test=C)
    assert [row["test"] for row in rows(one)] == [C]
    assert wafer_table_statements(db) == 3      # the second call is answered from the cache


def test_get_latest_measurement_tool_without_data_and_with_bad_arguments(registered, workdir):
    out = call(registered, "get_latest_measurement", lot_cd="NONE", test=H)
    assert out["status"] == "empty" and "측정 기록 없음" in out["summary"]
    assert rows(out) == [dict(lot_cd="NONE", test=H, latest_measurement=None, measurement_date=None)]
    assert call(registered, "get_latest_measurement", lot_cd="4SS", test="PT9 TEST")["status"] == "error"
    assert call(registered, "get_latest_measurement")["status"] == "error"


def test_recent_report_and_tool_share_the_base_date_lookup(registered, workdir, db):
    call(registered, "get_latest_measurement", lot_cd="4SS", test=H)
    report = data.fetch_period_report("4SS", data.RecentPeriod(kind="recent", days=3))
    assert report.window["base_date"] == "2026-11-20"
    assert wafer_table_statements(db) == 1 + 2


def test_product_codes_come_from_the_parameter_list_and_are_cached(db, monkeypatch):
    now = [0.0]
    monkeypatch.setattr(data.PRODUCT_CODES, "clock", lambda: now[0])
    db.insert("DF_ALL_PARA_PRB", [("5TT", "PT1H", "PT1H", 1, "B", "o"), (" 4SS ", "PT1H", "PT1H", 1, "B", "o"),
                                  ("4SS", "PT1C", "PT1C", 1, "B", "x"), (None, "PT1H", "X", 2, "B", "o")])
    assert data.fetch_product_codes() == ["4SS", "5TT"]
    assert data.fetch_product_codes() == ["4SS", "5TT"]
    assert len(db.statements) == 1 and wafer_table_statements(db) == 0
    db.insert("DF_ALL_PARA_PRB", [("6UU", "PT1H", "PT1H", 1, "B", "o")])
    now[0] += data.PRODUCT_CODES.seconds
    assert data.fetch_product_codes() == ["4SS", "5TT", "6UU"]
    assert len(db.statements) == 2 and wafer_table_statements(db) == 0


def test_product_codes_fall_back_to_the_wafer_table_while_the_parameter_list_is_empty(db, caplog):
    assert data.fetch_product_codes() == ["4SS", "5TT", "7VV"]
    assert wafer_table_statements(db) == 1 and "No product in DF_ALL_PARA_PRB" in caplog.text


def test_product_codes_are_empty_when_both_tables_are(report_db):
    assert data.fetch_product_codes() == []
