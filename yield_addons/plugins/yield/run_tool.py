"""Run one Yield tool outside the chat turn, e.g. under terminal(background=true, notify=true).

    python run_tool.py <tool> (--args-file PATH | --args-json - | --args JSON)
        [--workdir DIR] [--session-id ID] [--oracle-call-timeout-ms N]

Same code path as the chat tool (YieldPlugin.invoke): results land where the chat's do (results.results_root:
the dashboard Files root when HERMES_DASHBOARD_FILES_ROOT is set, else <workdir>/yield_results/<result_id>/)
and result_id references from the chat resolve with the chat's session id. Prints a short report (the
completion notice carries only the tail of the output) and saves it as background_report.txt in the result dir.
"""
from __future__ import annotations

import argparse
import asyncio
import importlib.util
import json
import os
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKAGE = "hermes_plugins.yield"
BACKGROUND_CALL_TIMEOUT_MS = 30 * 60 * 1000
MAX_TABLES = 8


def load_plugin():
    """Import the plugin as a package, like the Hermes loader does (its modules use relative imports)."""
    if PACKAGE in sys.modules:
        return sys.modules[PACKAGE]
    if "hermes_plugins" not in sys.modules:
        namespace = types.ModuleType("hermes_plugins")
        namespace.__path__ = []
        sys.modules["hermes_plugins"] = namespace
    spec = importlib.util.spec_from_file_location(PACKAGE, HERE / "__init__.py", submodule_search_locations=[str(HERE)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[PACKAGE] = module
    spec.loader.exec_module(module)
    return module


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("tool")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--args-file", type=Path)
    source.add_argument("--args-json", choices=["-"], help="read the JSON arguments from stdin")
    source.add_argument("--args", dest="args_text")
    parser.add_argument("--workdir", type=Path, default=Path.cwd())
    parser.add_argument("--session-id", default=os.environ.get("HERMES_SESSION_ID", ""))
    parser.add_argument("--oracle-call-timeout-ms", type=int, default=BACKGROUND_CALL_TIMEOUT_MS)
    return parser.parse_args(argv)


def tool_arguments(options) -> dict:
    if options.args_file is not None:
        text = options.args_file.read_text(encoding="utf-8")
    elif options.args_json:
        text = sys.stdin.read()
    else:
        text = options.args_text
    value = json.loads(text)
    if not isinstance(value, dict):
        raise ValueError("tool arguments must be a JSON object")
    return value


def report(payload: dict) -> str:
    if payload["status"] == "error":
        return f"status: error\nerror: {payload['error_type']}: {payload['error']}"
    lines = [f"status: {payload['status']}", f"tool: {payload['tool_name']}", f"result_id: {payload['result_id']}",
             f"summary: {payload['summary'][:400]}"]
    if payload["artifact_refs"]:
        lines += ["artifacts (paste these markdown lines into the answer):",
                  *(ref["markdown"] for ref in payload["artifact_refs"])]
    tables = payload["tables"]
    if tables:
        lines.append("tables (csv files in result_dir):")
        lines += [f"- {t['title']} ({t['table_id']}): {t['total_rows']} rows, {Path(t['csv_path']).name}"
                  for t in tables[:MAX_TABLES]]
        if len(tables) > MAX_TABLES:
            lines.append(f"- ... {len(tables) - MAX_TABLES} more tables in meta.json")
    # Last line on purpose: a truncated notice keeps the tail, and this is where the full report is.
    lines.append(f"result_dir: {payload['result_dir']}")
    return "\n".join(lines)


def main(argv=None) -> int:
    options = parse_args(argv)
    try:
        arguments = tool_arguments(options)
    except (OSError, ValueError) as exc:
        print(f"status: error\nerror: invalid tool arguments: {exc}")
        return 2
    plugin = load_plugin()
    importlib.import_module(f"{PACKAGE}.tools.load_wafer_maps").ORACLE_CALL_TIMEOUT_MS = options.oracle_call_timeout_ms
    runner = plugin.YieldPlugin(workdir=options.workdir.resolve())
    payload = json.loads(asyncio.run(runner.invoke(options.tool, arguments, session_id=options.session_id)))
    text = report(payload)
    if payload["status"] != "error":
        (Path(payload["result_dir"]) / "background_report.txt").write_text(text + "\n", encoding="utf-8")
    print(text)
    return 1 if payload["status"] == "error" else 0


def utf8_streams(*streams) -> None:
    """Hermes decodes the process pipe as UTF-8; a cp949/cp1252 console default would garble or fail on Korean."""
    for stream in streams:
        stream.reconfigure(encoding="utf-8", errors="replace")


if __name__ == "__main__":
    # Run as a script, the plugin dir is sys.path[0]; its top-level names (tools, results, oracle)
    # must not shadow installed packages.
    if sys.path and Path(sys.path[0] or ".").resolve() == HERE:
        del sys.path[0]
    utf8_streams(sys.stdout, sys.stderr)
    sys.exit(main())
