"""A Hermes interrupt (/stop) on the tool worker thread cancels the plugin's in-flight Oracle call."""
import asyncio
import json
import sqlite3
import threading
import time
from types import SimpleNamespace

import pytest

from conftest import FakeCursor, FakeOracle, plugin_module
from test_yield_plugin import RecordingContext

REAL_GET_CONNECTION = plugin_module("oracle").get_oracle_connection
MAP_ARGS = {"lot_ids": ["LOTA"], "oper": "PT1H TEST"}


class BlockingCursor(FakeCursor):
    def execute(self, sql, binds=()):
        state = self.connection.state
        state.sqls.append(sql)
        if state.block in sql.upper():
            state.entered.set()
            assert state.released.wait(5), "cancel() never reached the connection"
            raise sqlite3.OperationalError("ORA-01013: user requested cancel of current operation")
        return super().execute(sql, binds)


class BlockingOracle(FakeOracle):
    """A blocking execute that only connection.cancel() (from another thread) unblocks."""

    def cursor(self):
        return sqlite3.Connection.cursor(self, BlockingCursor)

    def cancel(self):
        self.state.cancels.append(time.monotonic())
        self.state.released.set()

    def close(self):
        self.state.on_close()
        assert self.state.close_gate.wait(5)
        super().close()
        self.state.closed += 1


@pytest.fixture
def oracle_db(fake_db, tmp_path, monkeypatch):
    """Real get_oracle_connection (with tracking) over a pool stand-in that blocks on ``state.block``."""
    oracle = plugin_module("oracle")
    state = SimpleNamespace(block="\x00", entered=threading.Event(), released=threading.Event(),
                            cancels=[], opened=0, closed=0, sqls=[], close_gate=threading.Event(),
                            on_close=lambda: None)
    state.close_gate.set()

    def acquire():
        connection = sqlite3.connect(tmp_path / "oracle.db", factory=BlockingOracle, check_same_thread=False)
        connection.state = state
        state.opened += 1
        return connection

    monkeypatch.setattr(oracle, "get_oracle_connection", REAL_GET_CONNECTION)
    monkeypatch.setattr(oracle, "_acquire", acquire)
    ctx = RecordingContext()
    plugin_module("__init__").register(ctx)
    return ctx, state


def start_on_worker(ctx, state, name, args, interrupt_after=None, outer_cancel=False, out=None):
    """Mimic the Hermes executor: the handler runs on a worker thread's own loop (model_tools._run_async);
    the agent raises the interrupt bit on that thread (or cancels the task) and the executor clears it on
    exit. What is still open is recorded the moment the handler returns, before the loop closes."""
    from tools.interrupt import set_interrupt

    out = {} if out is None else out
    ready = threading.Event()

    def worker():
        out["tid"] = threading.get_ident()
        loop = asyncio.new_event_loop()
        try:
            out["task"] = loop.create_task(ctx.tools[name]["handler"](args, task_id=None, session_id="s1"))
            out["loop"] = loop
            ready.set()
            try:
                out["result"] = json.loads(loop.run_until_complete(out["task"]))
            except asyncio.CancelledError:
                out["result"] = "cancelled from outside"
            out["returned_at"] = time.monotonic()
            out["open_at_return"] = state.opened - state.closed
            out["leftover_tasks"] = asyncio.all_tasks(loop)
        finally:
            loop.close()
            set_interrupt(False, out["tid"])

    thread = threading.Thread(target=worker)
    thread.start()
    assert ready.wait(5)
    if interrupt_after is not None:
        assert interrupt_after.wait(5)
        out["interrupted_at"] = time.monotonic()
        if outer_cancel:
            out["loop"].call_soon_threadsafe(out["task"].cancel)
        else:
            set_interrupt(True, out["tid"])
    return thread, out


def run_on_worker(ctx, state, name, args, **kwargs):
    thread, out = start_on_worker(ctx, state, name, args, **kwargs)
    thread.join(10)
    assert not thread.is_alive()
    return out


def no_results(workdir):
    return not (workdir / "yield_results").exists() or not any((workdir / "yield_results").iterdir())


@pytest.mark.parametrize("name, args, block", [
    ("query_db", {"table": "products"}, "PRODUCTS"),  # has its own CancelledError -> cancel() path
    ("load_wafer_maps", MAP_ARGS, "FROM DF_BIN_JSON"),  # plain run_blocking
])
def test_interrupt_cancels_in_flight_oracle_call(oracle_db, workdir, name, args, block):
    ctx, state = oracle_db
    state.block = block

    out = run_on_worker(ctx, state, name, args, interrupt_after=state.entered)

    assert out["result"]["status"] == "cancelled" and "취소됨" in out["result"]["message"]
    assert state.cancels and state.cancels[0] - out["interrupted_at"] < 1.0
    assert out["open_at_return"] == 0  # every connection went back before the handler returned
    assert not out["leftover_tasks"]
    assert no_results(workdir)


def test_no_interrupt_no_cancel(oracle_db, workdir):
    ctx, state = oracle_db

    out = run_on_worker(ctx, state, "query_db", {"table": "products"})

    assert out["result"]["status"] == "success" and out["result"]["summary"] == "결과 2건"
    assert state.cancels == [] and out["open_at_return"] == 0 and state.opened == 1
    assert not out["leftover_tasks"]


def test_outer_cancel_cancels_oracle_call(oracle_db, workdir):
    """Hermes cancelling the handler coroutine itself (timeout, shutdown) must not orphan the Oracle call."""
    ctx, state = oracle_db
    state.block = "PRODUCTS"

    out = run_on_worker(ctx, state, "query_db", {"table": "products"}, interrupt_after=state.entered,
                        outer_cancel=True)

    assert out["result"] == "cancelled from outside"
    assert state.cancels and out["open_at_return"] == 0
    assert not out["leftover_tasks"]
    assert no_results(workdir)


def test_cancelled_invocation_runs_no_further_statement(oracle_db, workdir):
    """load_wafer_maps swallows a failed symbol lookup and goes on to the main query on the same cursor."""
    ctx, state = oracle_db
    state.block = "DF_SYMBOL_BIN"

    out = run_on_worker(ctx, state, "load_wafer_maps", MAP_ARGS, interrupt_after=state.entered)

    assert out["result"]["status"] == "cancelled"
    assert state.cancels and out["open_at_return"] == 0
    assert not [sql for sql in state.sqls if "MAP_VAL_JSON" in sql]


@pytest.mark.parametrize("release_close", [True, False])
def test_interrupt_waits_bounded_for_oracle_thread(oracle_db, workdir, monkeypatch, release_close):
    """The handler (and so the tool's temp-file cleanup) waits for the Oracle thread to close its
    connection, but no longer than STOP_WAIT_SECONDS."""
    ctx, state = oracle_db
    state.block = "FROM DF_BIN_JSON"
    state.close_gate.clear()
    monkeypatch.setattr(plugin_module("__init__"), "STOP_WAIT_SECONDS", 1.0)

    thread, out = start_on_worker(ctx, state, "load_wafer_maps", MAP_ARGS, interrupt_after=state.entered)
    try:
        thread.join(0.5 if release_close else 2)
        if release_close:
            assert "result" not in out  # the connection is still closing
            released_at = time.monotonic()
            state.close_gate.set()
            thread.join(2)
            assert out["returned_at"] >= released_at and out["open_at_return"] == 0
        else:
            assert 0.9 < out["returned_at"] - out["interrupted_at"] < 2  # gave up at the bound
    finally:
        state.close_gate.set()
        thread.join(5)
    assert out["result"]["status"] == "cancelled" and not out["leftover_tasks"]


def test_interrupt_at_completion_publishes_nothing(oracle_db, workdir):
    """The bit raised as the tool finishes (here: as its last connection closes) wins over the result."""
    from tools.interrupt import set_interrupt

    ctx, state = oracle_db
    out = {}
    state.on_close = lambda: set_interrupt(True, out["tid"])

    out = run_on_worker(ctx, state, "query_db", {"table": "products"}, out=out)

    assert out["result"]["status"] == "cancelled"
    assert state.cancels == [] and out["open_at_return"] == 0
    assert no_results(workdir)
