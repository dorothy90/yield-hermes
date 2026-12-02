"""Yield tools as an original Hermes user plugin.

register(ctx) adds the Oracle yield tools to the ``yield`` toolset, the behaviour notes as a
system-prompt section, and the domain notes + current plant time as per-turn ``pre_llm_call``
context (the notes exceed the 4,000-character system-prompt section cap).
"""
from __future__ import annotations

import json
import os
import threading
import uuid
from datetime import datetime, time
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

TOOLSET = "yield"
TIMEZONE = "Asia/Seoul"
_HERE = Path(__file__).parent

FILES_NOTE = (
    "Yield tool results are saved under the session working directory in yield_results/<result_id>/. "
    "Each table in a tool response carries csv_path, the absolute path of the complete table; previews hold "
    "only the first rows. read_result is not available here: read csv_path with read_file or with "
    "execute_code (pd.read_csv). To show a map or report, copy the artifact_refs markdown line into the answer."
)


def _note(name: str) -> str:
    return (_HERE / "instructions" / name).read_text(encoding="utf-8").strip()


def resolve_workdir(task_id: str | None) -> Path:
    """Same order the original file and code tools use: session cwd record, TERMINAL_CWD scope, process cwd."""
    if task_id:
        from tools.terminal_tool import get_session_cwd

        recorded = get_session_cwd(task_id)
        if recorded and os.path.isdir(recorded):
            return Path(recorded)
    from agent.runtime_cwd import scope_terminal_cwd

    raw = scope_terminal_cwd().strip()
    candidate = os.path.expanduser(raw) if raw else ""
    return Path(candidate) if candidate and os.path.isdir(candidate) else Path(os.getcwd())


class YieldPlugin:
    def __init__(self, registry=None):
        from .tools.registry import yield_registry

        self.registry = registry or yield_registry()
        self.zone = ZoneInfo(TIMEZONE)
        self.domain_notes = _note("domain-notes.md")
        self._turns: dict[str, tuple[str, str]] = {}
        self._lock = threading.Lock()

    def pre_llm_call(self, session_id="", turn_id="", **_):
        now = datetime.now(self.zone)
        with self._lock:
            self._turns[session_id] = (turn_id or uuid.uuid4().hex, now.isoformat())
        day_start = datetime.combine(now.date(), time.min)
        return {"context": (f"{self.domain_notes}\n\n## Current turn time\n{now.isoformat()} ({self.zone})\n"
                            f"Local day starts at {day_start.isoformat()}. "
                            "Use the requested period and cutoff when the user specifies them.")}

    def _context(self, session_id: str, task_id: str | None, result_id: str):
        from .results import RESULTS_DIRNAME, LocalResultStore

        with self._lock:
            turn = self._turns.get(session_id)
        turn_id, created_at = turn or (session_id or "local", datetime.now(self.zone).isoformat())
        store = LocalResultStore(resolve_workdir(task_id) / RESULTS_DIRNAME)
        run = {"run_id": f"{session_id}:{turn_id}", "principal_id": "local", "session_id": session_id,
               "created_at": created_at, "request_context": {"timezone": TIMEZONE}}
        return SimpleNamespace(run=run, settings=SimpleNamespace(timezone=TIMEZONE), store=store,
                               invocation_id=result_id)

    async def invoke(self, name, args, task_id=None, session_id=None, **_):
        from .results import publish
        from .tools.domain_process import safe_error_message

        session_id = session_id or ""
        result_id = uuid.uuid4().hex
        try:
            ctx = self._context(session_id, task_id, result_id)
            result = await self.registry.invoke(name, args, ctx)
            payload = publish(ctx.store, session_id=session_id, run_id=ctx.run["run_id"], tool_name=name,
                              result=result, result_id=result_id)
        except Exception as exc:
            payload = {"status": "error", "error_type": type(exc).__name__, "error": safe_error_message(exc)}
        return json.dumps(payload, ensure_ascii=False, default=str)


def register(ctx):
    plugin = YieldPlugin()
    for tool in plugin.registry.model_tools():
        schema = tool["function"]
        ctx.register_tool(name=schema["name"], toolset=TOOLSET, schema=schema,
                          handler=partial(plugin.invoke, schema["name"]), is_async=True,
                          description=schema["description"])
    ctx.register_hook("pre_llm_call", plugin.pre_llm_call)
    ctx.register_system_prompt_section("yield.behavior", _note("behavior.md"))
    ctx.register_system_prompt_section("yield.files", FILES_NOTE)
    return plugin
