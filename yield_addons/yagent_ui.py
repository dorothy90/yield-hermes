"""The Y-Agent screen (yagent_frontend/harness_console) behind router.py.

router.py serves this screen at ``/``; it is the only screen (the older one was removed on 2026-12-27). The screen was
built against taeuk8's yagent_server.py, so it asks for a few ``/harness/*`` shapes the original
dashboard spells differently. This module answers those after router.handle has checked the
``lastuser`` cookie and the Origin, on the employee's own dashboard:

- static files of the dist at their absolute paths (/assets, /fonts, /icons, /workflow-studio, ...)
- /harness/skills*     -> /api/skills, /api/skills/content, /api/skills/toggle
- /harness/mcp/servers* -> /api/mcp/servers*; an edit (PUT .../{name}) merges into the raw map and
  saves it with PUT /api/mcp/servers, keeping secrets the screen only saw redacted
- /harness/workflows/*  MOCK answers for the Workflow Studio, as in yagent_server.py: no agent runs
"""
from __future__ import annotations

import asyncio
import mimetypes
import re
from collections import defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import quote, unquote

from aiohttp import web
from yarl import URL

DIST = Path(__file__).resolve().parent / "yagent_frontend" / "harness_console" / "dist"
MOCK = "[모의] "
# What the original API shows for an MCP env value (agent/redact.py mask_secret): "***" or "abcd...wxyz".
MASKED = re.compile(r"\*\*\*|.{4}\.\.\..{4}", re.DOTALL)
# One MCP write at a time per employee: an edit reads the whole map and writes it back, so an add, delete or
# toggle that lands in between would be undone.
MCP_WRITE_LOCKS: defaultdict[str, asyncio.Lock] = defaultdict(asyncio.Lock)


class StaleEdit(ValueError):
    """The screen sent back a masked value that no longer masks the stored one."""


def static_asset(path: str, dist: Path) -> web.FileResponse | None:
    """The dist file at ``path`` (never its root index.html, which router serves with the employee marker)."""
    relative = path.lstrip("/")
    if not relative or relative == "index.html" or relative.startswith(("api/", "harness/")) or "\\" in relative or any(
            part in {"", ".", ".."} for part in relative.split("/")):
        return None
    root = dist.resolve()
    asset = (root / relative).resolve()
    if not asset.is_relative_to(root) or not asset.is_file():
        return None
    content_type = mimetypes.guess_type(asset.name)[0] or "application/octet-stream"
    hashed = relative.startswith(("assets/", "workflow-studio/assets/"))
    return web.FileResponse(asset, headers={"Content-Type": content_type,
                                            "Cache-Control": "public, max-age=31536000, immutable" if hashed else "no-cache"})


async def _call(request: web.Request, backend, method: str, path: str, body: Any = None) -> tuple[int, Any]:
    url = URL(f"http://127.0.0.1:{backend.port}{path}", encoded=True)  # keeps %2F inside a name
    async with request.app["client"].request(method, url, json=body,
                                             headers={"X-Hermes-Session-Token": backend.token}) as resp:
        text = await resp.text()
        try:
            return resp.status, (await resp.json(content_type=None)) if text else None
        except ValueError:
            return resp.status, {"detail": text}


def _reply(status: int, data: Any) -> web.Response:
    return web.json_response(data, status=status)


async def _skills(request: web.Request, backend) -> web.Response:
    if request.path == "/harness/skills" and request.method == "GET":
        status, raw = await _call(request, backend, "GET", "/api/skills")
        if status != 200 or not isinstance(raw, list):
            return _reply(status, raw)

        async def content(name: str) -> str:
            code, data = await _call(request, backend, "GET", "/api/skills/content?name=" + quote(name, safe=""))
            return str(data.get("content") or "") if code == 200 and isinstance(data, dict) else ""

        bodies = await asyncio.gather(*(content(str(item.get("name") or "")) for item in raw))
        return web.json_response({"skills": [{
            "name": str(item.get("name") or ""),
            "title": str(item.get("title") or item.get("name") or ""),
            "description": str(item.get("description") or ""),
            "category": str(item.get("category") or item.get("provenance") or "general"),
            "artwork": "wafer" if any(t in str(item.get("name", "")).lower() for t in ("yield", "wafer")) else "layers",
            "enabled": bool(item.get("enabled", True)),
            "content": body or str(item.get("description") or ""),
        } for item, body in zip(raw, bodies)]})
    match = re.fullmatch(r"/harness/skills/([^/]+)/enabled", request.rel_url.raw_path)
    if match and request.method == "PUT":
        enabled = (await request.json()).get("enabled")
        return _reply(*await _call(request, backend, "PUT", "/api/skills/toggle",
                                   {"name": unquote(match.group(1)), "enabled": enabled is not False}))
    return _reply(404, {"detail": "unsupported skills route"})


def merge_mcp_edit(current: dict[str, Any], redacted_env: dict[str, str], edit: dict[str, Any]) -> dict[str, Any]:
    """``current`` (the raw config entry) with the screen's edit applied. The screen only ever sees masked env
    values: one sent back equal to the current mask keeps the stored value, a key it drops is removed, and a
    mask-shaped value for a stored key that no longer matches its mask (changed elsewhere since the screen read
    it) raises ``StaleEdit``; a new key keeps whatever it is given."""
    stored = dict(current.get("env") or {})
    env = {}
    for key, value in (edit.get("env") or {}).items():
        if key in stored and redacted_env.get(key) == value:
            env[key] = stored[key]
        elif key in stored and isinstance(value, str) and MASKED.fullmatch(value):
            raise StaleEdit(key)
        else:
            env[key] = value
    return {**current, "command": edit.get("command", current.get("command")),
            "args": list(edit.get("args", current.get("args") or [])), "env": env}


async def _mcp_edit(request: web.Request, backend, name: str) -> web.Response:
    edit = await request.json()
    if not isinstance(edit, dict):
        return _reply(400, {"detail": "expected a JSON object"})
    status, config = await _call(request, backend, "GET", "/api/config?include_defaults=false")
    if status != 200:
        return _reply(status, config)
    servers = dict((config or {}).get("mcp_servers") or {})
    if name not in servers:
        return _reply(404, {"detail": f"Server '{name}' not found"})
    status, listed = await _call(request, backend, "GET", "/api/mcp/servers")
    if status != 200:
        return _reply(status, listed)
    redacted = next((s.get("env") or {} for s in listed.get("servers", []) if s.get("name") == name), {})
    try:
        servers[name] = merge_mcp_edit(servers[name], redacted, edit)
    except StaleEdit as stale:
        return _reply(409, {"detail": f"환경 변수 {stale}가 다른 곳에서 바뀌었어요. 창을 닫고 다시 열어 주세요."})
    return _reply(*await _call(request, backend, "PUT", "/api/mcp/servers", {"servers": servers}))


async def _mcp(request: web.Request, backend, employee: str) -> web.Response:
    sub = request.rel_url.raw_path.removeprefix("/harness/mcp")
    if request.method == "GET":
        return _reply(*await _call(request, backend, "GET", "/api/mcp" + sub))
    async with MCP_WRITE_LOCKS[employee]:
        match = re.fullmatch(r"/servers/([^/]+)", sub)
        if match and request.method == "PUT":
            return await _mcp_edit(request, backend, unquote(match.group(1)))
        body = await request.json() if request.body_exists else None
        return _reply(*await _call(request, backend, request.method, "/api/mcp" + sub, body))


WORKFLOW_AGENTS = [
    {"id": agent_id, "name": name, "description": MOCK + description, "provider": "y-agent",
     "model": "yield-hermes", "avatarHue": hue}
    for agent_id, name, description, hue in [
        ("yagent-anomaly", "이상감지 에이전트", "최신 LOT·웨이퍼 수율 및 BIN 추이 이상 여부 판정", 320),
        ("yagent-good-bad", "Good/Bad 자재 선별 에이전트", "수율·BIN 기준으로 Good / Bad 자재 분리", 185),
        ("yagent-mining", "마이닝 에이전트", "Good/Bad 자재의 공정 이력 비교로 공통 원인 도출", 245),
        ("yagent-general", "Y-Agent 수율 분석", "Yield 플러그인과 MCP/스킬 활용", 150),
    ]
]
# Canned agent answers, copied from taeuk8's yagent_server.py.
AGENT_ANSWERS = {
    "yagent-anomaly": ("이상 감지됨: LOT DEMO-001 · 수율 92.4% (기준 95% 미만)",
                       {"anomaly": True, "lot_id": "DEMO-001", "yield_pct": 92.4}),
    "yagent-good-bad": ("Bad 3매(WF01, WF04, WF07) / Good 3매(WF12, WF15, WF19)",
                        {"bad_wafers": ["WF01", "WF04", "WF07"], "good_wafers": ["WF12", "WF15", "WF19"]}),
    "yagent-mining": ("의심 설비 1순위: ETCH-04 / CH-B (Bad 일치율 100%, Good 0%)",
                      {"top_equipment": "ETCH-04", "top_chamber": "CH-B"}),
}


def mock_step(payload: dict[str, Any]) -> dict[str, Any]:
    """One Workflow Studio step, answered without running anything."""
    kind = str(payload.get("kind") or "")
    fields = payload.get("fields") if isinstance(payload.get("fields"), dict) else {}
    upstream = str(payload.get("input") or "")
    output, structured, branch = f"{kind} 단계 완료", None, None
    if kind == "trigger":
        output = "워크플로 실행이 시작되었습니다."
    elif kind == "agent":
        output, structured = AGENT_ANSWERS.get(str(payload.get("agent_id") or ""), (
            f"Y-Agent 분석 완료: {fields.get('task') or '요청 처리됨'}", {"upstream_length": len(upstream)}))
    elif kind == "condition":
        matched = "이상 감지됨" in upstream or "true" in str(fields.get("rule") or "").lower()
        output, structured, branch = f"조건 평가 결과: {'예(yes)' if matched else '아니요(no)'}", {"matched": matched}, (
            "yes" if matched else "no")
    elif kind in {"llm", "prompt", "output"}:
        output = str(fields.get("prompt") or fields.get("message") or upstream or "처리 완료")
    return {"status": "done", "output": MOCK + output, "branch": branch, "structured": structured, "error": None}


async def _workflows(request: web.Request) -> web.Response:
    if request.path == "/harness/workflows/agents" and request.method == "GET":
        return web.json_response({"agents": WORKFLOW_AGENTS, "mock": True})
    if request.path == "/harness/workflows/execute-step" and request.method == "POST":
        payload = await request.json()
        return web.json_response(mock_step(payload if isinstance(payload, dict) else {}))
    return _reply(501, {"detail": MOCK + "이 워크플로 기능은 백엔드가 없습니다"})


def owns(path: str) -> bool:
    return path.startswith(("/harness/skills", "/harness/mcp/", "/harness/workflows/", "/harness/workflow-demo/"))


async def handle(request: web.Request, router, employee: str) -> web.Response:
    """A request for which ``owns(request.path)`` holds, already authenticated and Origin-checked."""
    if request.path.startswith(("/harness/workflows/", "/harness/workflow-demo/")):
        return await _workflows(request)
    backend = await router.backend(employee)
    if request.path.startswith("/harness/skills"):
        return await _skills(request, backend)
    return await _mcp(request, backend, employee)
