"""Every Oracle statement leaves one log line: tool, tag, time, rows. Never a literal or a bind value."""
import asyncio
import json
import logging
import re
import sqlite3

import pytest

from conftest import FakeOracle, plugin_module

oracle = plugin_module("oracle")
REAL_GET_CONNECTION = oracle.get_oracle_connection
LINE = re.compile(r"oracle_sql tool=(\S+) tag=(.+) execute_ms=(\d+) total_ms=(\d+) rows=(\d+) error=(\S+)")


@pytest.fixture
def statement_log(fake_db, tmp_path, monkeypatch, caplog):
    """The real get_oracle_connection over the sqlite stand-in; returns the parsed log lines so far."""
    monkeypatch.setattr(oracle, "get_oracle_connection", REAL_GET_CONNECTION)
    monkeypatch.setattr(oracle, "_acquire", lambda: sqlite3.connect(tmp_path / "oracle.db", factory=FakeOracle))
    caplog.set_level(logging.INFO, logger=oracle.logger.name)

    def lines():
        found = [LINE.fullmatch(record.getMessage()) for record in caplog.records if record.name == oracle.logger.name]
        return [dict(zip(("tool", "tag", "execute_ms", "total_ms", "rows", "error"), match.groups())) for match in found]

    lines.text = lambda: caplog.text
    return lines


def test_statement_outside_a_chat_call_is_wrapped_and_logged(statement_log):
    assert oracle.CALLS.get() is None
    with oracle.get_oracle_connection() as connection, connection.cursor() as cursor:
        cursor.execute("SELECT NAME FROM PRODUCTS WHERE LOT_CD = :lot AND NAME <> 'literal-secret'", {"lot": "bind-secret"})
        assert cursor.fetchall() == []
        assert statement_log() == []        # a statement is logged when it ends
        assert cursor.execute("SELECT NAME FROM PRODUCTS ORDER BY NAME").fetchone() == ("alpha",)
    first, second = statement_log()
    assert first == {**first, "tool": "-", "tag": "SELECT PRODUCTS", "rows": "0", "error": "-"}
    assert second == {**second, "tag": "SELECT PRODUCTS", "rows": "1"}
    assert int(first["total_ms"]) >= int(first["execute_ms"])
    assert "secret" not in statement_log.text()


def test_rows_are_counted_for_every_way_of_fetching(statement_log):
    with oracle.get_oracle_connection() as connection:
        cursor = connection.cursor()
        for fetch in (lambda c: c.fetchall(), lambda c: c.fetchmany(1), lambda c: [c.fetchone(), c.fetchone(), c.fetchone()],
                      list, lambda c: list(c.execute("SELECT NAME FROM PRODUCTS"))):
            cursor.execute("SELECT NAME FROM PRODUCTS")
            fetch(cursor)
        cursor.close()
    assert [line["rows"] for line in statement_log()] == ["2", "1", "2", "2", "0", "2"]


def test_failed_statement_logs_the_error_type_and_still_raises(statement_log):
    with oracle.get_oracle_connection() as connection, connection.cursor() as cursor:
        with pytest.raises(sqlite3.OperationalError):
            cursor.execute("SELECT * FROM NO_SUCH_TABLE WHERE X = 'literal-secret'")
    assert statement_log() == [{**statement_log()[0], "tag": "SELECT NO_SUCH_TABLE", "error": "OperationalError"}]
    assert "secret" not in statement_log.text()


def test_background_run_logs_under_its_tool_name(statement_log, workdir):
    """run_tool.py calls invoke without an interrupt thread id, so no OracleCalls is in the context."""
    runner = plugin_module("__init__").YieldPlugin(workdir=workdir)
    payload = json.loads(asyncio.run(runner.invoke("list_tables", {})))
    assert payload["status"] == "success", payload
    assert statement_log() and {line["tool"] for line in statement_log()} == {"list_tables"}
    assert oracle.TOOL.get() is None


def test_private_calls_still_close_and_cancel_their_connection(statement_log, monkeypatch):
    events = []

    class Recording(FakeOracle):
        def cancel(self):
            events.append("cancel")

        def close(self):
            events.append("close")
            super().close()

    monkeypatch.setattr(oracle, "_acquire", lambda: sqlite3.connect(":memory:", factory=Recording))
    connection = oracle.get_oracle_connection()
    connection.cancel()
    connection.close()
    assert events == ["cancel", "close"]


@pytest.mark.parametrize("sql, tag", [
    ("SELECT a FROM T1 x JOIN owner.T2 y ON x.k = y.k WHERE a = 'x from HIDDEN'", "SELECT T1 OWNER.T2"),
    ("/* report_values */ SELECT 1 FROM DF_WF_ALL_PRB_V2 p WHERE EXISTS (SELECT 1 FROM DF_ALL_PARA_PRB m)",
     "report_values SELECT DF_WF_ALL_PRB_V2 DF_ALL_PARA_PRB"),
    ("  with q as (select * from (select 1 from dual)) select * from q", "WITH DUAL Q"),
    ("INSERT INTO T VALUES ('it''s from SECRET', :v)", "INSERT T"),
])
def test_sql_tag_names_verb_and_tables_only(sql, tag):
    assert oracle.sql_tag(sql) == tag
