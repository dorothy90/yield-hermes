"""Blocking domain calls for the vendored tools (from harness/runtime/domain_process.py).

The harness ran each call in a spawned, killable process. A spawned child re-imports the
function by module name, and Hermes loads this plugin under a dynamic ``hermes_plugins.*``
package that a fresh interpreter cannot import, so calls run in a worker thread instead.
"""
import asyncio
import os
from contextlib import redirect_stdout

from pydantic import ValidationError

MAX_ERROR_CHARS = 1000
RESEND_RULE = ("\nCorrect only the named arguments and resend every other argument unchanged. "
               "Do not drop an argument to get past this error.")


def _validation_message(exc):
    """One '<argument>: <reason>' per error, without pydantic's URL and type tags."""
    parts = []
    for error in exc.errors(include_url=False, include_context=False):
        name = ".".join(map(str, error["loc"]))
        text = error["msg"].removeprefix("Value error, ")
        value = error["input"]
        if isinstance(value, (str, int, float)) and repr(value) not in text:
            text += f" (got {value!r})"
        parts.append(f"{name}: {text}" if name else text)
    return "Invalid arguments, nothing was run. " + " ; ".join(parts)


def safe_error_message(exc):
    message, closing = (_validation_message(exc), RESEND_RULE) if isinstance(exc, ValidationError) else (str(exc), "")
    for key, value in os.environ.items():
        if value and any(part in key.upper() for part in ('PASSWORD', 'SECRET', 'TOKEN', 'API_KEY', 'DSN', 'MONGO_URI')):
            message = message.replace(value, '[redacted]')
    return message[:MAX_ERROR_CHARS - len(closing)] + closing


def _quiet(function, args, kwargs):
    # Legacy helpers print SQL; it must not reach the CLI or the model.
    with open(os.devnull, "w") as sink, redirect_stdout(sink):
        return function(*args, **kwargs)


async def run_blocking(function, *args, **kwargs):
    return await asyncio.to_thread(_quiet, function, args, kwargs)
