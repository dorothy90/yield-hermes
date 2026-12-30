"""The Y-Agent screen behind the router: real HTTP through router.handle to a fake employee dashboard."""
import asyncio
import functools
import re
import sys
from pathlib import Path

import aiohttp
import pytest
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import router
import yagent_ui
from shared_runtime import Runtime

SECRET = "real-secret-value"


def run(test):
    """Run an async test body on its own loop (the suite has no asyncio plugin)."""
    @functools.wraps(test)
    def sync(*args, **kwargs):
        return asyncio.run(test(*args, **kwargs))
    return sync


def _dashboard(seen, config):
    """A fake original dashboard with the /api routes the bridges call."""
    async def skills(request):
        return web.json_response([{"name": "yield-maps", "description": "maps", "category": "yield", "enabled": True},
                                  {"name": "notes", "description": "plain", "enabled": False}])

    async def skill_content(request):
        if request.query["name"] == "notes":
            return web.json_response({"detail": "no SKILL.md"}, status=404)
        return web.json_response({"name": request.query["name"], "content": "# Yield maps\n## Use\nDraw maps."})

    async def record(request):
        seen.append((request.method, request.path_qs, await request.json() if request.body_exists else None,
                     request.headers.get("X-Hermes-Session-Token")))
        return web.json_response({"ok": True})

    async def get_config(request):
        return web.json_response(config)

    async def model_info(request):
        return web.json_response({"provider": "openrouter", "model": "glm", "capabilities": {}})

    async def list_mcp(request):
        return web.json_response({"servers": [
            {"name": name, "env": {key: "***" for key in cfg.get("env", {})}} for name, cfg in config["mcp_servers"].items()]})

    app = web.Application()
    app.router.add_get("/api/skills", skills)
    app.router.add_get("/api/skills/content", skill_content)
    app.router.add_get("/api/config", get_config)
    app.router.add_get("/api/model/info", model_info)
    app.router.add_get("/api/mcp/servers", list_mcp)
    app.router.add_route("*", "/{tail:.*}", record)
    return app


@pytest.fixture
def screens(tmp_path, monkeypatch):
    yagent = tmp_path / "yagent"
    (yagent / "assets").mkdir(parents=True)
    (yagent / "index.html").write_text("<html><head></head><body>Y-Agent screen</body></html>")
    (yagent / "fonts").mkdir()
    (yagent / "fonts" / "Pretendard.woff2").write_bytes(b"font")
    (yagent / "assets" / "index-abcd.js").write_text("export {}")
    monkeypatch.setattr(yagent_ui, "DIST", yagent)
    return tmp_path


async def _client(tmp_path, config=None):
    seen = []
    upstream = TestServer(_dashboard(seen, config or {"mcp_servers": {}}))
    await upstream.start_server()
    runtime = Runtime(tools_dir=tmp_path / "tools", node=tmp_path / "tools" / "node")
    proxy = router.Router(users_root=tmp_path / "SYLDAIX", ports=[1], allowed_origins=frozenset(), sandbox="none",
                          runtime=runtime)
    started = []

    async def backend(employee):
        started.append(employee)
        return router.Backend(upstream.port, "token-A", process=None)

    proxy.backend = backend
    app = web.Application()
    app["router"] = proxy

    async def sessions(app):
        app["client"] = aiohttp.ClientSession(auto_decompress=False)
        yield
        await app["client"].close()

    app.cleanup_ctx.append(sessions)
    app.router.add_route("*", "/{tail:.*}", router.handle)
    client = TestClient(TestServer(app))
    await client.start_server()
    return client, upstream, seen, started


@run
async def test_yagent_screen_at_root_with_the_employee_marker(screens):
    client, upstream, _, started = await _client(screens)
    try:
        assert (await client.get("/")).status == 401
        cookies = {"lastuser": "E1"}
        root = await client.get("/", cookies=cookies)
        assert root.status == 200 and "Y-Agent screen" in await root.text()
        assert "Y-Agent screen" in await (await client.get("/index.html", cookies=cookies)).text()
        assert re.search(r'name="yield-employee" content="[a-f0-9]{16}"', await root.text())
        font = await client.get("/fonts/Pretendard.woff2", cookies=cookies)
        assert font.status == 200 and await font.read() == b"font"
        script = await client.get("/assets/index-abcd.js", cookies=cookies)
        assert "immutable" in script.headers["Cache-Control"] and "javascript" in script.content_type
        assert (await client.get("/fonts/Pretendard.woff2")).status == 401
        assert started == []
    finally:
        await client.close()
        await upstream.close()


@run
async def test_skills_bridge_reshapes_the_original_api_with_skill_text(screens):
    client, upstream, seen, _ = await _client(screens)
    try:
        body = await (await client.get("/harness/skills", cookies={"lastuser": "E1"})).json()
        assert body["skills"] == [
            {"name": "yield-maps", "title": "yield-maps", "description": "maps", "category": "yield",
             "artwork": "wafer", "enabled": True, "content": "# Yield maps\n## Use\nDraw maps."},
            {"name": "notes", "title": "notes", "description": "plain", "category": "general",
             "artwork": "layers", "enabled": False, "content": "plain"},
        ]
        await client.put("/harness/skills/notes/enabled", json={"enabled": True}, cookies={"lastuser": "E1"})
        assert seen == [("PUT", "/api/skills/toggle", {"name": "notes", "enabled": True}, "token-A")]
    finally:
        await client.close()
        await upstream.close()


@run
async def test_mcp_edit_keeps_secrets_the_screen_only_saw_redacted(screens):
    config = {"mcp_servers": {"db": {"command": "old", "args": ["a"], "env": {"TOKEN": SECRET, "DROP": "x"},
                                     "enabled": False}, "other": {"command": "keep"}}}
    client, upstream, seen, _ = await _client(screens, config=config)
    try:
        edit = {"command": "new", "args": ["b"], "env": {"TOKEN": "***", "NEW": "1", "PATTERN": "***"}}
        assert (await client.put("/harness/mcp/servers/db", json=edit, cookies={"lastuser": "E1"})).status == 200
        assert seen == [("PUT", "/api/mcp/servers", {"servers": {
            "db": {"command": "new", "args": ["b"], "env": {"TOKEN": SECRET, "NEW": "1", "PATTERN": "***"}, "enabled": False},
            "other": {"command": "keep"}}}, "token-A")]
        seen.clear()
        await client.put("/harness/mcp/servers/db/enabled", json={"enabled": True}, cookies={"lastuser": "E1"})
        await client.post("/harness/mcp/servers/db/test", cookies={"lastuser": "E1"})
        assert [(m, p, b) for m, p, b, _ in seen] == [("PUT", "/api/mcp/servers/db/enabled", {"enabled": True}),
                                                      ("POST", "/api/mcp/servers/db/test", None)]
        missing = await client.put("/harness/mcp/servers/gone", json=edit, cookies={"lastuser": "E1"})
        assert missing.status == 404
        seen.clear()
        stale = await client.put("/harness/mcp/servers/db", cookies={"lastuser": "E1"},
                                 json={"command": "x", "args": [], "env": {"TOKEN": "sk-o...1234"}})
        assert stale.status == 409 and seen == []
    finally:
        await client.close()
        await upstream.close()


@run
async def test_bridge_writes_need_a_same_origin_browser(screens):
    client, upstream, seen, started = await _client(screens)
    try:
        response = await client.put("/harness/mcp/servers/db", json={}, cookies={"lastuser": "E1"},
                                    headers={"Origin": "https://evil.example"})
        assert response.status == 403
        assert seen == [] and started == []
    finally:
        await client.close()
        await upstream.close()


@run
async def test_workflow_studio_answers_are_marked_mock_and_start_no_dashboard(screens):
    client, upstream, _, started = await _client(screens)
    try:
        cookies = {"lastuser": "E1"}
        agents = await (await client.get("/harness/workflows/agents", cookies=cookies)).json()
        assert agents["mock"] is True and all(a["description"].startswith("[모의]") for a in agents["agents"])
        step = await (await client.post("/harness/workflows/execute-step", cookies=cookies,
                                        json={"kind": "agent", "agent_id": "yagent-anomaly"})).json()
        assert step["output"].startswith("[모의]") and step["structured"]["anomaly"] is True
        assert (await client.post("/harness/workflow-demo/mock-yield", cookies=cookies)).status == 501
        assert started == []
    finally:
        await client.close()
        await upstream.close()


@run
async def test_path_shaped_names_reach_the_original_api_intact(screens):
    """find_all_skills names a duplicate skill by its relative path, e.g. team/notes."""
    client, upstream, seen, _ = await _client(screens)
    try:
        cookies = {"lastuser": "E1"}
        await client.put("/harness/skills/team%2Fnotes/enabled", json={"enabled": False}, cookies=cookies)
        await client.post("/harness/mcp/servers/a%2Fb/test", cookies=cookies)
        assert [(m, p, b) for m, p, b, _ in seen] == [
            ("PUT", "/api/skills/toggle", {"name": "team/notes", "enabled": False}),
            ("POST", "/api/mcp/servers/a%2Fb/test", None)]
    finally:
        await client.close()
        await upstream.close()


MODELS = "/harness/settings/models"
GLM, KIMI, QWEN = ({"provider": "openrouter", "model": name} for name in ("glm", "kimi", "qwen"))
LOCAL = {"provider": "custom", "model": "local", "base_url": "http://llm.internal/v1"}


@run
async def test_models_without_an_allowlist_offer_only_the_current_one(screens, monkeypatch):
    client, upstream, _, _ = await _client(screens)
    try:
        # The shipped file, then one an operator broke: both leave the current model alone.
        broken = screens / "broken.yaml"
        broken.write_text("- provider: [")
        for path in (yagent_ui.MODEL_CHOICES, broken):
            monkeypatch.setattr(yagent_ui, "MODEL_CHOICES", path)
            body = await (await client.get(MODELS, cookies={"lastuser": "E1"})).json()
            assert body == {"current": GLM, "fallbacks": [], "choices": [GLM]}
    finally:
        await client.close()
        await upstream.close()


@run
async def test_models_outside_the_allowlist_are_refused_and_nothing_is_written(screens, monkeypatch):
    allowlist = screens / "models.yaml"
    allowlist.write_text("- {provider: openrouter, model: kimi, label: Kimi}\n- {provider: openrouter, model: qwen}\n")
    monkeypatch.setattr(yagent_ui, "MODEL_CHOICES", allowlist)
    client, upstream, seen, _ = await _client(screens, config={"fallback_providers": [LOCAL]})
    try:
        cookies = {"lastuser": "E1"}
        body = await (await client.get(MODELS, cookies=cookies)).json()
        assert body["choices"] == [GLM, {**KIMI, "label": "Kimi"}, QWEN]
        assert body["fallbacks"] == [{"provider": "custom", "model": "local"}]
        other = {"provider": "openrouter", "model": "opus"}
        for refused in ({"main": other}, {"main": "kimi"}, {"main": KIMI, "fallbacks": [other]}, {"fallbacks": [GLM]},
                        {"fallbacks": [KIMI, KIMI]}, {"fallbacks": [KIMI, QWEN, LOCAL]}, {"fallbacks": None}, {}):
            assert (await client.put(MODELS, json=refused, cookies=cookies)).status == 400, refused
        assert seen == []
    finally:
        await client.close()
        await upstream.close()


@run
async def test_model_choices_are_saved_through_the_original_api(screens, monkeypatch):
    allowlist = screens / "models.yaml"
    allowlist.write_text("- {provider: openrouter, model: kimi}\n- {provider: openrouter, model: qwen}\n")
    monkeypatch.setattr(yagent_ui, "MODEL_CHOICES", allowlist)
    client, upstream, seen, _ = await _client(screens, config={"fallback_providers": [KIMI, LOCAL]})
    try:
        cookies = {"lastuser": "E1"}
        # A stored fallback outside the allowlist stays, with the fields the screen never saw.
        kept = {"provider": "custom", "model": "local"}
        assert (await client.put(MODELS, json={"fallbacks": [kept, QWEN]}, cookies=cookies)).status == 200
        assert [call[:3] for call in seen] == [("PUT", "/api/config", {"config": {"fallback_providers": [LOCAL, QWEN]}})]
        seen.clear()
        # The new main model may not stay its own fallback.
        assert (await client.put(MODELS, json={"main": KIMI}, cookies=cookies)).status == 200
        assert [call[:3] for call in seen] == [
            ("POST", "/api/model/set", {"scope": "main", **KIMI, "confirm_expensive_model": True}),
            ("PUT", "/api/config", {"config": {"fallback_providers": [LOCAL]}})]
    finally:
        await client.close()
        await upstream.close()
