"""Oracle connection for the Yield tools (replaces common.get_oracle_connection).

Settings come from the process environment. If ``YIELD_ORACLE_ENV_FILE`` names a file, its
``ORACLE_*`` keys fill in whatever the environment does not already set; no other key in that
file is read into the process and nothing is written back to ``os.environ``. Values are never logged.
"""
from __future__ import annotations

import os
import threading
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


def get_oracle_connection():
    settings = oracle_settings()
    connection = _get_pool(settings).acquire()
    connection.call_timeout = int(settings.get("ORACLE_CALL_TIMEOUT_MS", "30000"))
    return connection
