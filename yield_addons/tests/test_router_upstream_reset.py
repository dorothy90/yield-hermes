"""The router's proxy when the employee dashboard drops a connection: real sockets, a fake dashboard.

The dashboard is uvicorn, which closes a keep-alive connection after 5 s idle. A request the router
sends on such a socket meets a reset (or a bare close) before any response. A burst of parallel
requests leaves several such sockets in the pool, all closed at once.
"""
import asyncio
import json
import socket
import struct
import sys
from pathlib import Path

import aiohttp
import pytest
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import router
from shared_runtime import Runtime

EMPLOYEE = {"Cookie": "lastuser=T9000001"}
TOKEN = "secret-dashboard-token"


class Dashboard:
    """A raw HTTP/1.1 server. A new connection's requests are answered (keep-alive); once ``kill_reused``
    is "reset" or "close", any request arriving on an already-used connection is dropped that way.
    ``/slow`` answers after a pause, ``/stream`` sends headers and one chunk, then resets."""

    def __init__(self):
        self.kill_reused = None
        self.connections = 0
        self.requests = []  # (method, path)

    async def __aenter__(self):
        self.server = await asyncio.start_server(self._serve, "127.0.0.1", 0)
        self.port = self.server.sockets[0].getsockname()[1]
        return self

    async def __aexit__(self, *exc):
        self.server.close()
        await self.server.wait_closed()

    async def _serve(self, reader, writer):
        self.connections += 1
        served = 0
        try:
            while True:
                head = (await reader.readuntil(b"\r\n\r\n")).decode("latin-1")
                method, path, _ = head.split("\r\n", 1)[0].split(" ")
                self.requests.append((method, path))
                if served and self.kill_reused:
                    return _drop(writer, reset=self.kill_reused == "reset")
                served += 1
                if path == "/slow":
                    await asyncio.sleep(0.2)
                if path == "/stream":
                    writer.write(b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n4\r\npart\r\n")
                    await writer.drain()
                    return _drop(writer, reset=True)
                body = path.encode()
                writer.write(b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: %d\r\n\r\n%s"
                             % (len(body), b"" if method == "HEAD" else body))
                await writer.drain()
        except (asyncio.IncompleteReadError, ConnectionError):
            writer.close()

    def count(self, method, path):
        return self.requests.count((method, path))


def _drop(writer, *, reset):
    if reset:  # SO_LINGER 0: the close sends RST, as a socket closed under unread data does
        writer.get_extra_info("socket").setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
        writer.transport.abort()
    else:
        writer.close()


def _router_app(tmp_path, port):
    runtime = Runtime(tools_dir=tmp_path / "tools", tui_dir=tmp_path / "tui", node=tmp_path / "tools" / "node")
    proxy = router.Router(users_root=tmp_path / "SYLDAIX", ports=[1], allowed_origins=frozenset(), sandbox="none",
                          runtime=runtime)
    backend = router.Backend(port, TOKEN, process=None)

    async def pick(employee):
        return backend

    proxy.backend = pick
    app = web.Application()
    app["router"] = proxy
    # The router's own session lifecycle, as main() installs it: tests see whatever sessions it builds.
    app.cleanup_ctx.append(router.client_sessions)
    app.router.add_route("*", "/{tail:.*}", router.handle)
    return app


async def _call(client, method, path, **kwargs):
    async with client.request(method, path, headers=EMPLOYEE, **kwargs) as response:
        return response.status, response.headers.get("Content-Type", ""), await response.read()


async def _with_stale_pool(tmp_path, kill_reused, scenario):
    """Leaves two idle connections in the router's pool (a parallel burst), marks every reused connection
    dead the way ``kill_reused`` says, then runs ``scenario(client, dashboard)``."""
    async with Dashboard() as dashboard, TestClient(TestServer(_router_app(tmp_path, dashboard.port))) as client:
        await asyncio.gather(_call(client, "GET", "/slow"), _call(client, "GET", "/slow"))
        assert dashboard.connections == 2
        dashboard.kill_reused = kill_reused
        return await scenario(client, dashboard)


def _is_bad_gateway(status, content_type, body):
    detail = json.loads(body)["detail"]
    return (status == 502 and content_type.startswith("application/json") and detail
            and TOKEN not in detail and "127.0.0.1" not in detail and "/api" not in detail)


@pytest.mark.parametrize("kill, method, body", [
    ("reset", "GET", b"/api/mcp/servers"),
    ("reset", "HEAD", b""),
    ("close", "GET", b"/api/mcp/servers"),
])
def test_get_and_head_after_the_dashboard_closed_idle_connections_retry_on_a_new_one(tmp_path, kill, method, body):
    async def scenario(client, dashboard):
        return await _call(client, method, "/api/mcp/servers"), dashboard

    result, dashboard = asyncio.run(_with_stale_pool(tmp_path, kill, scenario))
    assert (result[0], result[2]) == (200, body)
    # One dead pooled connection, then one retry on a new connection: never more.
    assert dashboard.count(method, "/api/mcp/servers") == 2


def test_post_on_a_dead_connection_is_a_json_502_and_never_replayed(tmp_path):
    async def scenario(client, dashboard):
        return await _call(client, "POST", "/api/mcp/servers", data=b'{"name": "x"}'), dashboard

    result, dashboard = asyncio.run(_with_stale_pool(tmp_path, "reset", scenario))
    assert _is_bad_gateway(*result), result
    assert dashboard.count("POST", "/api/mcp/servers") == 1


def test_refused_connection_is_a_json_502(tmp_path):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]  # closed again on exit: nothing listens there

    async def scenario():
        async with TestClient(TestServer(_router_app(tmp_path, port))) as client:
            return await _call(client, "GET", "/api/status")

    result = asyncio.run(scenario())
    assert _is_bad_gateway(*result), result


def test_a_response_that_breaks_while_streaming_is_not_retried(tmp_path):
    async def scenario():
        async with Dashboard() as dashboard, TestClient(TestServer(_router_app(tmp_path, dashboard.port))) as client:
            ok = await _call(client, "GET", "/api/status")
            async with client.get("/stream", headers=EMPLOYEE) as response:
                status = response.status
                try:
                    body = await response.read()
                except aiohttp.ClientPayloadError:
                    body = None
            return ok, status, body, dashboard

    ok, status, body, dashboard = asyncio.run(scenario())
    assert ok[::2] == (200, b"/api/status")
    assert status == 200 and body != b"part"  # the client sees a broken body, not a silent replay
    assert dashboard.count("GET", "/stream") == 1


class StaleRelay:
    """A TCP relay in front of a real dashboard. ``mark_stale()`` dooms every connection open right now:
    the next bytes the router sends on one are answered with RST, as on a socket uvicorn closed idle."""

    def __init__(self, target_port):
        self.target_port = target_port
        self.open = set()
        self.stale = set()

    async def __aenter__(self):
        self.server = await asyncio.start_server(self._serve, "127.0.0.1", 0)
        self.port = self.server.sockets[0].getsockname()[1]
        return self

    async def __aexit__(self, *exc):
        self.server.close()

    def mark_stale(self):
        self.stale |= self.open

    async def _serve(self, reader, writer):
        up_reader, up_writer = await asyncio.open_connection("127.0.0.1", self.target_port)
        self.open.add(writer)

        async def back():
            while data := await up_reader.read(65536):
                writer.write(data)
                await writer.drain()
            writer.close()

        task = asyncio.create_task(back())
        try:
            while data := await reader.read(65536):
                if writer in self.stale:
                    return _drop(writer, reset=True)
                up_writer.write(data)
                await up_writer.drain()
        except ConnectionError:
            pass
        finally:
            self.open.discard(writer)
            task.cancel()
            up_writer.close()


def test_websocket_handshake_survives_a_stale_pooled_http_connection(tmp_path):
    seen = []

    async def ws(request):
        seen.append(request.query.get("token"))
        sock = web.WebSocketResponse()
        await sock.prepare(request)
        async for message in sock:
            await sock.send_str("echo:" + message.data)
        return sock

    async def http(request):
        return web.Response(text=request.path)

    upstream_app = web.Application()
    upstream_app.router.add_get("/api/ws", ws)
    upstream_app.router.add_route("*", "/{tail:.*}", http)

    async def scenario():
        async with TestServer(upstream_app) as upstream, StaleRelay(upstream.port) as relay, \
                TestClient(TestServer(_router_app(tmp_path, relay.port))) as client:
            before = await _call(client, "GET", "/api/status")  # leaves a pooled keep-alive connection
            relay.mark_stale()  # ...which the dashboard has now closed
            async with client.ws_connect("/api/ws", headers=EMPLOYEE) as sock:
                await sock.send_str("hi")
                reply = (await sock.receive()).data
            after = await _call(client, "GET", "/api/after")
            return before, reply, after

    before, reply, after = asyncio.run(scenario())
    assert reply == "echo:hi" and seen == [TOKEN]
    assert before[::2] == (200, b"/api/status") and after[::2] == (200, b"/api/after")


def test_router_drops_idle_connections_before_uvicorn_closes_them_at_5s(tmp_path):
    async def scenario():
        async with Dashboard() as dashboard, TestClient(TestServer(_router_app(tmp_path, dashboard.port))) as client:
            first = await _call(client, "GET", "/a")
            await asyncio.sleep(4.5)  # idle just under uvicorn's 5 s close
            second = await _call(client, "GET", "/b")
            return first, second, dashboard.connections

    first, second, connections = asyncio.run(scenario())
    assert first[0] == second[0] == 200
    assert connections == 2  # the idle socket was dropped by the router, not reused
