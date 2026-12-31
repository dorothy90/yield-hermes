"""Yield tools as an original Hermes user plugin.

register(ctx) adds the Oracle yield tools to the ``yield`` toolset, the behaviour, files and
background-run (run_tool.py) notes as system-prompt sections, and the core domain notes + current plant time as per-turn
``pre_llm_call`` context. Table details are plugin skills (skills/*/SKILL.md) that the core notes name.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import shlex
import sys
import threading
import uuid
from datetime import datetime, time, timedelta
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from .tools.types import PLANT_TIME_RULE, PLANT_TIMEZONE as TIMEZONE

TOOLSET = "yield"
_HERE = Path(__file__).parent

FILES_NOTE = (
    "Yield tool results are saved in yield_results/<result_id>/ (result_dir in each response; under the "
    "dashboard this is the employee workspace, not the current directory). "
    "Each table in a tool response carries csv_path, the absolute path of the complete table; previews hold "
    "only the first rows. read_result is not available here: read csv_path with read_file or with "
    "execute_code (pd.read_csv). To show a map or report, copy the artifact_refs markdown line into the answer."
)
RUNNER = _HERE / "run_tool.py"
ORACLE_TIMEOUT_MARKERS = ("DPY-4024", "DPI-1067")  # python-oracledb thin / thick call timeout
INTERRUPT_POLL_SECONDS = 0.2
STOP_WAIT_SECONDS = 5  # an interrupted tool waits this long for its Oracle threads to close
CANCELLED_MESSAGE = ("사용자 중단으로 Oracle 조회가 취소됨. 같은 호출을 다시 하지 말고 사용자의 다음 지시를 기다린다.")


def runner_command(tool: str, args_json: str = "<JSON 인자>") -> str:
    """One bash command line (the terminal tool runs bash, Git Bash on Windows) that carries its own arguments: a
    file name could match a file another conversation left, and Hermes holds an interpreter heredoc for approval."""
    return shlex.join([sys.executable, str(RUNNER), tool, "--args", args_json])


def background_hint(tool: str, args: dict) -> str:
    return ("시간 제한으로 중단됐다. 포그라운드로 다시 호출하지 말고 terminal(background=true, notify=true)의 "
            "command로 다음 한 줄을 그대로 실행하라. 이 호출의 인자가 모두 들어 있다:\n"
            + runner_command(tool, json.dumps(args, ensure_ascii=False)))


def background_note() -> str:
    return (
        "## 오래 걸리는 Yield 도구 호출 (백그라운드)\n"
        "load_wafer_maps 요청이 오래 걸릴 것 같거나(많은 lot·wafer, all_time·긴 기간, 큰 누적·matrix 맵) "
        "앞선 호출이 시간 제한으로 실패했다면 포그라운드로 다시 호출하지 않는다.\n"
        "1. terminal(background=true, notify=true)의 command로 다음 한 줄을 쓴다. "
        "<JSON 인자>만 도구 호출과 같은 인자의 한 줄 JSON으로 바꾼다. 바깥 작은따옴표는 그대로 두고, "
        "JSON 안의 작은따옴표(')는 '\"'\"'로 쓴다:\n"
        f"{runner_command('load_wafer_maps')}\n"
        "2. 사용자에게 백그라운드로 시작했다고 알리고 다른 메시지에 계속 답한다. "
        "sleep 대기, 반복 확인, 재실행은 하지 않는다.\n"
        "3. 완료 알림이 오면 보고서의 artifacts markdown 줄(맵 PNG)을 그대로 답변에 넣고 표 핵심 수치를 설명한다. "
        "알림이 잘렸으면 result_dir의 background_report.txt를 read_file로 읽는다."
    )


def turn_time_note(now: datetime) -> str:
    """Every time in the note is KST wall time without an offset: the same form the tools read as KST."""
    wall = now.replace(tzinfo=None, microsecond=0)
    day = datetime.combine(wall.date(), time.min)
    return ("## Current turn time (KST, Asia/Seoul, UTC+09:00)\n"
            f"Now: {wall.isoformat()}. Today: start_time={day.isoformat()}, "
            f"end_time={(day + timedelta(days=1)).isoformat()} (exclusive).\n"
            f"{PLANT_TIME_RULE} Tools with start_time/end_time period arguments take these times as written, "
            "without an offset. query_db filters follow the column's type: DATE and TIMESTAMP take this KST "
            "wall time without an offset; TIMESTAMP WITH (LOCAL) TIME ZONE requires an offset (+09:00 for KST). "
            "Use the requested period and cutoff when the user specifies them.")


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
    def __init__(self, registry=None, workdir: Path | None = None):
        """``workdir`` is fixed only by the background runner; chat calls resolve the session cwd per call."""
        from .tools.registry import yield_registry

        self.registry = registry or yield_registry()
        self.workdir = workdir
        self.zone = ZoneInfo(TIMEZONE)
        self.domain_notes = _note("domain-notes.md")
        self._turns: dict[str, tuple[str, str]] = {}
        self._lock = threading.Lock()

    def pre_llm_call(self, session_id="", turn_id="", **_):
        now = datetime.now(self.zone)
        with self._lock:
            self._turns[session_id] = (turn_id or uuid.uuid4().hex, now.isoformat())
        return {"context": f"{self.domain_notes}\n\n{turn_time_note(now)}"}

    def _context(self, session_id: str, task_id: str | None, result_id: str):
        from .results import LocalResultStore, results_root

        with self._lock:
            turn = self._turns.get(session_id)
        turn_id, created_at = turn or (session_id or "local", datetime.now(self.zone).isoformat())
        store = LocalResultStore(results_root(task_id, self.workdir))
        run = {"run_id": f"{session_id}:{turn_id}", "principal_id": "local", "session_id": session_id,
               "created_at": created_at, "request_context": {"timezone": TIMEZONE}}
        return SimpleNamespace(run=run, settings=SimpleNamespace(timezone=TIMEZONE), store=store,
                               invocation_id=result_id)

    async def invoke(self, name, args, task_id=None, session_id=None, interrupt_tid=None, **_):
        from .oracle import TOOL
        from .results import publish
        from .tools.domain_process import safe_error_message

        session_id = session_id or ""
        result_id = uuid.uuid4().hex
        tool = TOOL.set(name)
        try:
            ctx = self._context(session_id, task_id, result_id)
            result = await self._run(name, args, ctx, interrupt_tid)
            if result is None:
                return json.dumps({"status": "cancelled", "message": CANCELLED_MESSAGE}, ensure_ascii=False)
            payload = publish(ctx.store, session_id=session_id, run_id=ctx.run["run_id"], tool_name=name,
                              result=result, result_id=result_id)
        except Exception as exc:
            payload = {"status": "error", "error_type": type(exc).__name__, "error": safe_error_message(exc)}
        finally:
            TOOL.reset(tool)
        if name == "load_wafer_maps" and self.workdir is None:
            self._add_background_hint(name, payload, args)
        return json.dumps(payload, ensure_ascii=False, default=str)

    async def _run(self, name, args, ctx, interrupt_tid):
        """Run the tool; None when the Hermes interrupt bit of ``interrupt_tid`` (the tool worker thread,
        see tools/interrupt.py) cancelled it. Oracle calls run in other threads, so the bit is polled here
        and their in-flight calls are cancelled through oracle.OracleCalls."""
        if interrupt_tid is None:  # background run_tool.py: /stop does not reach it
            return await self.registry.invoke(name, args, ctx)
        from tools.interrupt import acting_for_tid, is_thread_interrupted

        from .oracle import CALLS, OracleCalls

        tids = (interrupt_tid, acting_for_tid.get())
        calls = OracleCalls()
        token = CALLS.set(calls)
        try:
            work = asyncio.ensure_future(self.registry.invoke(name, args, ctx))
        finally:
            CALLS.reset(token)
        def interrupted():
            return any(map(is_thread_interrupted, tids))

        try:
            while not (await asyncio.wait({work}, timeout=INTERRUPT_POLL_SECONDS))[0] and not interrupted():
                pass
        finally:  # also when this coroutine itself is cancelled from outside
            if not work.done() or interrupted():
                await _stop(calls, work)
        if interrupted():  # the bit wins over a result that finished at the same moment
            _close_unpublished(work)
            return None
        return work.result()

    @staticmethod
    def _add_background_hint(name: str, payload: dict, args: dict) -> None:
        """A foreground Oracle call timeout fails the first page, or ends a later page as a partial result."""
        if payload["status"] == "error":
            if any(marker in payload["error"] for marker in ORACLE_TIMEOUT_MARKERS):
                payload["error"] += "\n" + background_hint(name, args)
            return
        scan_error = payload.get("scope", {}).get("wafer_maps", {}).get("scan_error") or ""
        if any(marker in scan_error for marker in ORACLE_TIMEOUT_MARKERS):
            payload["background_hint"] = background_hint(name, args)


async def _stop(calls, work):
    """Cancel the Oracle calls, wait (bounded) until their worker threads closed every connection, and
    only then cancel the tool coroutine: its finally blocks remove spool/temp files those threads use."""
    calls.cancel()
    deadline = asyncio.get_running_loop().time() + STOP_WAIT_SECONDS
    while not calls.idle() and asyncio.get_running_loop().time() < deadline:
        await asyncio.sleep(0.02)
    work.cancel()
    await asyncio.gather(work, return_exceptions=True)


def _close_unpublished(work):
    from .tools.types import StreamedResultTable

    if not work.cancelled() and work.exception() is None:
        for table in getattr(work.result(), "tables", ()):
            if isinstance(table, StreamedResultTable):
                table.source.close()


def _handler(plugin, name, args, **kwargs):
    """Called on the Hermes tool worker thread, which carries the interrupt bit; the coroutine body may
    run on another thread (model_tools._run_async under a running loop), so capture the id here."""
    return plugin.invoke(name, args, interrupt_tid=threading.get_ident(), **kwargs)


def _register_skills(ctx):
    """Without ``description=`` Hermes cuts the listed description to 60 characters."""
    from agent.skill_utils import parse_frontmatter

    for path in sorted((_HERE / "skills").glob("*/SKILL.md")):
        frontmatter, _ = parse_frontmatter(path.read_text(encoding="utf-8"))
        ctx.register_skill(path.parent.name, path, description=frontmatter["description"])


def register(ctx):
    plugin = YieldPlugin()
    for tool in plugin.registry.model_tools():
        schema = tool["function"]
        ctx.register_tool(name=schema["name"], toolset=TOOLSET, schema=schema,
                          handler=partial(_handler, plugin, schema["name"]), is_async=True,
                          description=schema["description"])
    if ctx.has_capability("tools.override"):  # the screen's card needs the kanban_create/kanban_comment names
        from .wafer_items import register as register_wafer_items

        register_wafer_items(ctx, TOOLSET)
    else:
        logging.getLogger(__name__).warning(
            "yield: saved wafer items are off; set plugins.entries.yield.allow_tool_override: true in config.yaml")
    ctx.register_hook("pre_llm_call", plugin.pre_llm_call)
    from .code_images import register as register_code_images
    from .learning_guard import register as register_learning_guard

    register_learning_guard(ctx)
    register_code_images(ctx)
    ctx.register_system_prompt_section("yield.behavior", _note("behavior.md"))
    ctx.register_system_prompt_section("yield.files", FILES_NOTE)
    ctx.register_system_prompt_section("yield.background", background_note())
    _register_skills(ctx)
    return plugin
