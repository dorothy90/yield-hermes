"""Blocking domain calls for the vendored tools (from harness/runtime/domain_process.py).

The harness ran each call in a spawned, killable process. A spawned child re-imports the
function by module name, and Hermes loads this plugin under a dynamic ``hermes_plugins.*``
package that a fresh interpreter cannot import, so calls run in a worker thread instead.
"""
import asyncio
import os
from contextlib import redirect_stdout


def safe_error_message(exc):
    message = str(exc)
    for key, value in os.environ.items():
        if value and any(part in key.upper() for part in ('PASSWORD', 'SECRET', 'TOKEN', 'API_KEY', 'DSN', 'MONGO_URI')):
            message = message.replace(value, '[redacted]')
    return message[:1000]


def _quiet(function, args, kwargs):
    # Legacy helpers print SQL; it must not reach the CLI or the model.
    with open(os.devnull, "w") as sink, redirect_stdout(sink):
        return function(*args, **kwargs)


async def run_blocking(function, *args, **kwargs):
    return await asyncio.to_thread(_quiet, function, args, kwargs)
