"""The router's /harness/* allowlist: real HTTP through router.handle to fake employee dashboards."""
import asyncio
import sys
from pathlib import Path

import pytest
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import router
from shared_runtime import Runtime

RID = "0123456789abcdef0123456789abcdef"


@pytest.mark.parametrize("method, path, target", [
    ("GET", "/harness/products", "/api/plugins/yield/products"),
    ("GET", "/harness/sessions/20261206_144522_108db5", "/api/plugins/yield/sessions/20261206_144522_108db5"),
    ("GET", f"/harness/results/{RID}", f"/api/plugins/yield/results/{RID}"),
    ("GET", f"/harness/artifacts/{RID}.01", f"/api/plugins/yield/artifacts/{RID}.01"),
    ("HEAD", f"/harness/artifacts/{RID}.01", f"/api/plugins/yield/artifacts/{RID}.01"),
    ("GET", f"/harness/artifacts/{RID}.02/matrix-panels", f"/api/plugins/yield/artifacts/{RID}.02/matrix-panels"),
    # not allowlisted: reaches the dashboard unchanged
    ("HEAD", "/harness/products", "/harness/products"),
    ("POST", "/harness/products", "/harness/products"),
    ("GET", "/harness/mcp/servers", "/harness/mcp/servers"),
    ("GET", "/harness/skills", "/harness/skills"),
    ("GET", f"/harness/results/{RID}/extra", f"/harness/results/{RID}/extra"),
    ("GET", "/harness/sessions/", "/harness/sessions/"),
    ("GET", "/api/config", "/api/config"),
])
def test_alias_allowlist(method, path, target):
    assert router.upstream_target(method, path) == target


def _dashboard(name, seen):
    """A fake employee dashboard: records each request and answers like the plugin API would."""
    async def any_request(request):
        seen.append(dict(employee=name, method=request.method, path=request.raw_path,
                         token=request.headers.get("X-Hermes-Session-Token"), cookie=request.headers.get("Cookie")))
        body = f"{name}:{request.path}".encode()
        headers = {"Content-Disposition": "inline; filename*=UTF-8''x.png", "X-Content-Type-Options": "nosniff",
                   "Cache-Control": "private, no-store"}
        if request.path.endswith("/missing"):
            return web.json_response({"detail": "Not found"}, status=404)
        if request.method == "HEAD":
            return web.Response(headers={**headers, "Content-Length": str(len(body))}, content_type="image/png")
        return web.Response(body=body, headers=headers, content_type="image/png")

    app = web.Application()
    app.router.add_route("*", "/{tail:.*}", any_request)
    return app


async def _through_router(tmp_path, requests):
    """Runs ``requests`` (method, path, headers) through the real router app; returns responses and upstream log."""
    seen = []
    upstreams = {name: TestServer(_dashboard(name, seen)) for name in ("T9000001", "T9000002")}
    for server in upstreams.values():
        await server.start_server()
    runtime = Runtime(tools_dir=tmp_path / "tools", tui_dir=tmp_path / "tui", node=tmp_path / "tools" / "node")
    proxy = router.Router(users_root=tmp_path / "SYLDAIX", ports=[1], allowed_origins=frozenset(), sandbox="none",
                          runtime=runtime)
    backends = {name: router.Backend(server.port, f"token-{name}", process=None) for name, server in upstreams.items()}

    async def backend(employee):
        return backends[employee]

    proxy.backend = backend
    app = web.Application()
    app["router"] = proxy

    async def client_session(app):
        import aiohttp
        app["client"] = aiohttp.ClientSession(auto_decompress=False)
        yield
        await app["client"].close()

    app.cleanup_ctx.append(client_session)
    app.router.add_route("*", "/{tail:.*}", router.handle)
    results = []
    async with TestClient(TestServer(app)) as client:
        for method, path, headers in requests:
            async with client.request(method, path, headers=headers) as response:
                results.append((response.status, dict(response.headers), await response.read()))
    for server in upstreams.values():
        await server.close()
    return results, seen


def test_aliases_forward_method_query_and_headers_per_employee(tmp_path):
    a = {"Cookie": "lastuser=T9000001"}
    b = {"Cookie": "lastuser=T9000002"}
    query = "?session_id=20261206_144522_108db5&offset=0&length=7"
    responses, seen = asyncio.run(_through_router(tmp_path, [
        ("GET", f"/harness/artifacts/{RID}.01{query}", a),
        ("HEAD", f"/harness/artifacts/{RID}.01{query}", a),
        ("GET", f"/harness/artifacts/{RID}.02/matrix-panels{query}", b),
        ("GET", "/harness/results/missing?session_id=x%20y", a),
        ("GET", "/harness/products", {}),
        ("POST", "/harness/products", {**a, "Origin": "http://evil.example"}),
    ]))
    got, head, _matrix, missing, anonymous, foreign = responses
    canonical = f"/api/plugins/yield/artifacts/{RID}.01"
    assert seen[0] == dict(employee="T9000001", method="GET", path=canonical + query, token="token-T9000001",
                           cookie=None)
    assert got[0] == 200 and got[2] == f"T9000001:{canonical}".encode()
    assert got[1]["Content-Disposition"] == "inline; filename*=UTF-8''x.png"
    assert got[1]["Cache-Control"] == "private, no-store" and got[1]["X-Content-Type-Options"] == "nosniff"
    assert seen[1]["method"] == "HEAD" and seen[1]["path"] == canonical + query
    assert head[0] == 200 and head[2] == b"" and head[1]["Content-Length"] == got[1]["Content-Length"]
    # The cookie picks the employee's own dashboard.
    assert seen[2]["employee"] == "T9000002" and seen[2]["token"] == "token-T9000002"
    assert seen[2]["path"] == f"/api/plugins/yield/artifacts/{RID}.02/matrix-panels{query}"
    assert missing[0] == 404 and seen[3]["path"] == "/api/plugins/yield/results/missing?session_id=x%20y"
    # Cookie (401) and origin (403) checks run before any forwarding.
    assert anonymous[0] == 401 and foreign[0] == 403
    assert len(seen) == 4
