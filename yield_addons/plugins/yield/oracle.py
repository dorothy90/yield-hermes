"""Oracle connection for the Yield tools (replaces common.get_oracle_connection).

Settings come from the process environment. If ``YIELD_ORACLE_ENV_FILE`` names a file, its
``ORACLE_*`` keys fill in whatever the environment does not already set; no other key in that
file is read into the process and nothing is written back to ``os.environ``. Values are never logged.
"""
from __future__ import annotations

import os
import threading
from contextvars import ContextVar
from typing import Mapping

ENV_FILE_VAR = "YIELD_ORACLE_ENV_FILE"
REQUIRED = ("ORACLE_USER", "ORACLE_PASSWORD", "ORACLE_DSN")

_pool = None
_pool_lock = threading.Lock()


def oracle_settings(environ: Mapping[str, str] | None = None) -> dict[str, str]:
    environ = os.environ if environ is None else environ
    settings: dict[str, str] = {}
    env_file = environ.get(ENV_FILE_VAR)
    if env_file:
        from dotenv import dotenv_values

        settings.update({key: value for key, value in dotenv_values(env_file).items()
                         if key.startswith("ORACLE_") and value is not None})
    settings.update({key: value for key, value in environ.items() if key.startswith("ORACLE_")})
    return settings


def _get_pool(settings):
    global _pool
    if _pool is None:
        with _pool_lock:
            if _pool is None:
                missing = [key for key in REQUIRED if not settings.get(key)]
                if missing:
                    raise RuntimeError("Oracle settings missing: " + ", ".join(missing)
                                       + f" (set them in the environment or in the file named by {ENV_FILE_VAR})")
                import oracledb

                _pool = oracledb.create_pool(
                    user=settings["ORACLE_USER"], password=settings["ORACLE_PASSWORD"], dsn=settings["ORACLE_DSN"],
                    min=2, max=10, increment=1, tcp_connect_timeout=5,
                )
    return _pool


def _acquire():
    settings = oracle_settings()
    connection = _get_pool(settings).acquire()
    connection.call_timeout = int(settings.get("ORACLE_CALL_TIMEOUT_MS", "30000"))
    return connection


class OracleCalls:
    """Connections one tool invocation holds, so an interrupt can cancel their in-flight calls.

    A connection is marked closing before it goes back to the pool and is untracked only once closed,
    so a cancel never reaches a pooled connection and idle() means every close has finished."""

    def __init__(self):
        self._lock = threading.Lock()
        self._open: set = set()
        self._closing: set = set()
        self.cancelled = False

    def check(self):
        if self.cancelled:
            raise RuntimeError(CANCELLED_ERROR)

    def track(self, connection):
        with self._lock:
            if not self.cancelled:
                self._open.add(connection)
                return _TrackedConnection(connection, self)
        connection.close()
        raise RuntimeError(CANCELLED_ERROR)

    def cancel(self, connection=None):
        """Cancel the in-flight call of ``connection`` (default: all, and refuse new ones); errors ignored."""
        with self._lock:
            if connection is None:
                self.cancelled = True
            for open_connection in list(self._open) if connection is None else [connection]:
                if open_connection in self._open - self._closing:
                    try:
                        open_connection.cancel()
                    except Exception:
                        pass

    def close(self, connection):
        with self._lock:
            self._closing.add(connection)
        try:
            connection.close()
        finally:
            with self._lock:
                self._open.discard(connection)
                self._closing.discard(connection)

    def idle(self) -> bool:
        """No connection is open, so no worker thread is inside an Oracle call."""
        with self._lock:
            return not self._open


class _Tracked:
    """Forwards attribute reads and writes to the wrapped oracledb object."""

    def __init__(self, target, calls):
        object.__setattr__(self, "_target", target)
        object.__setattr__(self, "_calls", calls)

    def __getattr__(self, name):
        return getattr(self._target, name)

    def __setattr__(self, name, value):
        setattr(self._target, name, value)


class _TrackedConnection(_Tracked):
    """close() and cancel() go through OracleCalls; its cursors refuse work once it is cancelled."""

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def close(self):
        self._calls.close(self._target)

    def cancel(self):
        self._calls.cancel(self._target)

    def cursor(self, *args, **kwargs):
        return _TrackedCursor(self._target.cursor(*args, **kwargs), self._calls)


class _TrackedCursor(_Tracked):
    """A cancelled invocation must not run its next statement on a cursor it already holds."""

    def __getattr__(self, name):
        if name in _CALL_METHODS:
            self._calls.check()
        return getattr(self._target, name)

    def __enter__(self):
        self._target.__enter__()
        return self

    def __exit__(self, *exc):
        return self._target.__exit__(*exc)

    def __iter__(self):
        return self

    def __next__(self):
        self._calls.check()
        return next(self._target)


CANCELLED_ERROR = "Oracle 조회가 사용자 중단으로 취소됨"
_CALL_METHODS = frozenset({"execute", "executemany", "fetchone", "fetchmany", "fetchall", "callproc", "callfunc"})


# Set by YieldPlugin.invoke for a chat call; asyncio.to_thread copies it into the worker threads.
CALLS: ContextVar[OracleCalls | None] = ContextVar("yield_oracle_calls", default=None)


def get_oracle_connection():
    calls = CALLS.get()
    return _acquire() if calls is None else calls.track(_acquire())
