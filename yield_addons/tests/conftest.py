"""Load the plugin the way Hermes does (``hermes_plugins.<key>`` from its directory) and fake Oracle with sqlite."""
import importlib.util
import json
import re
import sqlite3
import sys
import types
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parents[2]
PLUGIN_DIR = REPO / "yield_addons" / "plugins" / "yield"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))


def plugin_module(name):
    load_plugin()
    return importlib.import_module(f"hermes_plugins.yield.{name}")


def load_plugin():
    name = "hermes_plugins.yield"
    if name in sys.modules:
        return sys.modules[name]
    if "hermes_plugins" not in sys.modules:
        ns = types.ModuleType("hermes_plugins")
        ns.__path__ = []
        sys.modules["hermes_plugins"] = ns
    spec = importlib.util.spec_from_file_location(name, PLUGIN_DIR / "__init__.py",
                                                  submodule_search_locations=[str(PLUGIN_DIR)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class FakeCursor(sqlite3.Cursor):
    def execute(self, sql, binds=()):
        if sql.upper().startswith("SET TRANSACTION READ ONLY"):
            return super().execute("BEGIN")
        return super().execute(sql, binds)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


class FakeOracle(sqlite3.Connection):
    """Accepts the attributes and calls the tools make on an oracledb connection."""

    def cursor(self):
        return super().cursor(FakeCursor)

    def cancel(self):
        pass


HISTORY = {
    "DF_FDC_ALARM": "LOT_CD LOT_ID TRANSFER_TM OPER_ID EQP_ID ITEM_NM ALARM_LEVEL_CD RSLT_VAL SPEC_MIN_VAL SPEC_MAX_VAL",
    "DF_QTIME_OVER": "LOT_CD LOT_ID FROM_OPER TO_OPER CONTROL_LIMIT Q_TIME BAL EVENT_TM",
    "DF_TROUBLE_LOT": "LOT_CD LOT_ID HOLD_TIME STEP_DESC CAUSE_EQ DELAY_TIME CONTENTS H_CODE",
    "DF_FUTURE_ACTION": "LOT_ID ACTION_TIME ACTION_STEP ACTION_COMMENT ACTION_FLAG REASON_AREA",
    "DF_SAMPLE_SPLIT": "LOT_ID EVENT STEP OPER_DESC SAMPLE_SLOT SAMPLE_SPLIT_ID QTY",
}


def _map_json(fail_cells):
    cells = [f"{r},{c},{'A,B' if (r, c) in fail_cells else '?,?'}" for r in range(1, 6) for c in range(1, 6)]
    return json.dumps({"MAP": cells})


@pytest.fixture(autouse=True)
def fresh_report_caches():
    data = plugin_module("tools.yield_report_data")
    data.LATEST_MEASUREMENTS.clear()
    data.PRODUCT_CODES.clear()


@pytest.fixture
def fake_db(tmp_path, monkeypatch):
    path = tmp_path / "oracle.db"
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE USER_TABLES (table_name)")
        db.execute("CREATE TABLE USER_TAB_COLUMNS (table_name, column_name, data_type, column_id)")
        db.execute("CREATE TABLE PRODUCTS (LOT_CD, NAME, QTY)")
        db.executemany("INSERT INTO PRODUCTS VALUES (?, ?, ?)", [("4SS", "alpha", 3), ("5TT", "beta", 7)])
        db.execute("CREATE TABLE DF_BIN_JSON (lot_id, wf_id, lot_cd, oper_det_desc, start_tm, end_tm, map_val_json)")
        db.execute("CREATE TABLE DF_SYMBOL_BIN (lot_cd, process, param_nm, regex_pattern)")
        db.executemany("INSERT INTO DF_BIN_JSON VALUES (?, ?, ?, ?, ?, ?, ?)", [
            ("LOTA", 1, "4SS", "PT1H TEST", "2026-11-01 00:00:00", "2026-11-01 01:00:00", _map_json({(1, 1), (2, 3)})),
            ("LOTA", 2, "4SS", "PT1H TEST", "2026-11-01 00:00:00", "2026-11-01 01:00:00", _map_json({(5, 5)})),
            ("LOTB", 1, "4SS", "PT1H TEST", "2026-11-02 00:00:00", "2026-11-02 01:00:00", _map_json(set())),
        ])
        for table, columns in HISTORY.items():
            db.execute(f"CREATE TABLE {table} ({', '.join(columns.split())})")
        db.execute("INSERT INTO DF_FDC_ALARM (LOT_CD, LOT_ID, TRANSFER_TM, OPER_ID, EQP_ID, ITEM_NM) "
                   "VALUES ('4SS', 'LOTA', '2026-11-01 03:00:00', 'OP1', 'EQ1', 'TEMP')")
        db.execute("INSERT INTO DF_TROUBLE_LOT (LOT_CD, LOT_ID, HOLD_TIME, STEP_DESC) "
                   "VALUES ('4SS', 'LOTB', '2026-11-02 05:00:00', 'ETCH')")
        tables = ["PRODUCTS", "DF_BIN_JSON", *HISTORY]
        db.executemany("INSERT INTO USER_TABLES VALUES (?)", [(t,) for t in tables])
        for table in tables:
            columns = [row[1] for row in db.execute(f"PRAGMA table_info({table})")]
            db.executemany("INSERT INTO USER_TAB_COLUMNS VALUES (?, ?, ?, ?)",
                           [(table, col.upper(), "NUMBER" if col == "QTY" else "VARCHAR2", i)
                            for i, col in enumerate(columns, 1)])
    plugin = load_plugin()
    oracle = plugin_module("oracle")
    monkeypatch.setattr(oracle, "get_oracle_connection", lambda: sqlite3.connect(path, factory=FakeOracle))
    return plugin


@pytest.fixture
def workdir(tmp_path, monkeypatch):
    directory = tmp_path / "session"
    directory.mkdir()
    monkeypatch.setenv("TERMINAL_CWD", str(directory))
    return directory


@pytest.fixture
def fake_runtime(tmp_path):
    """A prepared shared runtime outside the repository: store with facts.json and node."""
    release = tmp_path.resolve() / "release"
    store = release / "tools"
    windows = sys.platform == "win32"
    node = store / "node-x" / "bin" / ("node.cmd" if windows else "node")
    for path in (node, store / "facts.json"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}")
    node.write_text("@echo v0.0.0\r\n" if windows else "#!/bin/sh\necho v0.0.0\n")  # answers `node --version`
    node.chmod(0o755)
    return {"tools_dir": store, "node": node}


REPORT_TABLES = {
    "DF_WF_ALL_PRB_V2": "LOT_CD LOT_ID WFID GORUPKEY PROCESS PARAM_NM VALUE MEASURETIME_START MEASURETIME_END "
                        "YEAR MONTH DAY WEEK_HYNIX",
    "DF_ALL_PARA_PRB": "LOT_CD PROC_GBN_CD PARAM_NM PARAM_SEQNO PARAM_KIND_CD YIELD_TABLE",
    "DF_PARAM_META": "SOURCE_ID LOT_CD PROCESS PARAM_NM UNIT BETTER_WHEN",
    **{f"DF_GMS_YIELD_{unit}": "LOTCODE PERIOD_DATE FAB_YIELD PRB_YIELD CUM0_YIELD"
       for unit in ("WEEKLY", "MONTHLY", "DAILY")},
}
ORACLE_DATE = re.compile(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d")


def _to_date(text, mask):
    if text is None:
        return None
    return (text if mask == "YYYY-MM-DD" else f"{text[:4]}-{text[4:6]}-{text[6:]}") + " 00:00:00"


class OracleLikeCursor(FakeCursor):
    """Records each statement and, like Oracle, refuses binds that do not match its placeholders."""

    def execute(self, sql, binds=()):
        self.connection.statements.append(sql)
        named = set(re.findall(r":(\w+)", re.sub(r"'[^']*'", "''", sql)))
        assert named == set(binds), f"binds {sorted(binds)} do not match placeholders {sorted(named)}"
        return super().execute(sql, {name: value.isoformat(" ") if isinstance(value, datetime) else value
                                     for name, value in dict(binds).items()})


class OracleLike(FakeOracle):
    def cursor(self):
        return sqlite3.Connection.cursor(self, OracleLikeCursor)


@pytest.fixture
def report_db(tmp_path, monkeypatch):
    """The report tables in sqlite with Oracle's LPAD/TO_DATE; DATE values are 'YYYY-MM-DD HH:MM:SS' text
    in the file and datetime in fetched rows. ``insert(table, rows)`` loads rows; ``statements`` lists
    every executed SQL text."""
    path = tmp_path / "report.db"
    statements = []

    def connect():
        connection = sqlite3.connect(path, factory=OracleLike)
        connection.statements = statements
        connection.create_function("LPAD", 3, lambda value, width, pad: None if value is None
                                   else str(value).rjust(width, pad)[:width])
        connection.create_function("TO_DATE", 2, _to_date)
        connection.row_factory = lambda _, row: tuple(
            datetime.fromisoformat(value) if isinstance(value, str) and ORACLE_DATE.fullmatch(value) else value
            for value in row)
        return connection

    def insert(table, rows):
        with sqlite3.connect(path) as db:
            db.executemany(f"INSERT INTO {table} VALUES ({', '.join('?' * len(REPORT_TABLES[table].split()))})", rows)

    with sqlite3.connect(path) as db:
        for table, columns in REPORT_TABLES.items():
            db.execute(f"CREATE TABLE {table} ({', '.join(columns.split())})")
    load_plugin()
    monkeypatch.setattr(plugin_module("oracle"), "get_oracle_connection", connect)
    return SimpleNamespace(insert=insert, statements=statements)


def measurement(lot_cd, lot_id, wafer, process, param, value, start, end="same", week="iso", gorupkey="made"):
    """One DF_WF_ALL_PRB_V2 row whose YEAR/MONTH/DAY/WEEK_HYNIX follow MEASURETIME_START, as in the plant."""
    day = datetime.fromisoformat(start) if start else None
    if week == "iso":
        week = "{:04d}-{:02d}".format(*day.isocalendar()[:2]) if day else None
    if gorupkey == "made":
        gorupkey = f"{lot_id}.{int(wafer):02d}" if lot_id and wafer else None
    return (lot_cd, lot_id, wafer, gorupkey, process, param, value, start, start if end == "same" else end,
            day and day.year, day and day.month, day and day.day, week)
