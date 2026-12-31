"""Per-employee front door for the original Hermes dashboard.

The company proxy sets the cookie ``lastuser`` to the employee number. This router turns that
cookie into an identity, starts one original ``hermes serve`` (the dashboard backend without its web UI) per employee (its own HOME,
HERMES_HOME, workspace and Files root, bound to 127.0.0.1) inside an OS sandbox, and proxies HTTP
and WebSocket traffic to it unchanged except for the dashboard's own session token.

Hermes is a single-owner agent: its chat socket grants the owner shell.exec, cli.exec and config
writes. Isolation between employees is therefore one process per employee, confined by the OS:
Seatbelt on macOS, pasta + bubblewrap on Linux, when asked for with ``--sandbox``. The default is
``none``: in-house deployments need no isolation between employees, and a pod may have no bwrap.

    python yield_addons/router.py --port 9141 --backend-ports 9142-9149 [--allowed-origin URL ...]
                                  [--sandbox auto|seatbelt|bwrap|none] [--ui yagent]
                                  [--tools-dir DIR] [--node FILE]

Every dashboard shares one node and PM tools store (see shared_runtime.py): the router refuses to start
until ``python yield_addons/prepare_runtime.py`` has filled them, and passes them to each child as
HERMES_RUNTIME_DIR, HERMES_NODE and HERMES_DISABLE_LAZY_INSTALLS=1.

The screen at ``/`` is the Y-Agent screen (yagent_frontend, see yagent_ui.py). ``--ui`` takes only ``yagent``
and stays for deploy scripts that pass it; the older screen it once switched to was removed on 2026-12-27.

Environment: YIELD_TOOLS_DIR, YIELD_NODE (same as the flags), YIELD_USERS_ROOT (default <parent of repo>/SYLDAIX), YIELD_SANDBOX (same values as
--sandbox), YIELD_UI (default of --ui; any other value is logged and read as yagent), YIELD_ORACLE_ENV_FILE (only its ORACLE_* keys are passed on), OPENROUTER_API_KEY and the
rest of the model environment.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import asyncio
import importlib.util
import json
import logging
import os
import re
import secrets
import shutil
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path, PurePath
from urllib.parse import urlsplit

import aiohttp
import yaml
from aiohttp import web

import shared_runtime
import yagent_ui
from shared_runtime import Runtime

ADDONS = Path(__file__).resolve().parent
UI_CHOICES = ("yagent",)  # the screen served at "/"; --ui is kept so deploy scripts passing --ui yagent still start
REPO = ADDONS.parent
COOKIE = "lastuser"
# The template's platform_toolsets lists before memory and delegation were switched on. A home still holding
# exactly this list moves to the template's current one; any other list is the employee's and stays. To switch both
# off for good, an employee uses agent.disabled_toolsets: restoring this exact list would be moved again.
PREVIOUS_TOOLSETS = ["terminal", "file", "code_execution", "clarify", "todo", "skills", "session_search", "yield"]
EMPLOYEE_ID = re.compile(r"[A-Za-z0-9_-]{1,32}")
SANDBOX_EXEC = "/usr/bin/sandbox-exec"
# Sandbox -> the executables it needs. "none", the default, runs every dashboard unconfined.
SANDBOX_TOOLS = {"seatbelt": [SANDBOX_EXEC], "bwrap": ["bwrap", "pasta"], "none": []}
AUTO_SANDBOX = {"darwin": "seatbelt", "linux": "bwrap"}
NO_SANDBOX_WARNING = ("NO SANDBOX: every employee's dashboard runs unconfined as this OS user and can read "
                      "every other employee's folder")
# What a Linux dashboard sees of the host besides the code, the Python install and its workspace.
LINUX_SYSTEM = ["/usr", "/bin", "/sbin", "/lib", "/lib64", "/etc/alternatives", "/etc/ssl", "/etc/pki",
                "/etc/ca-certificates", "/etc/resolv.conf", "/etc/hosts", "/etc/nsswitch.conf", "/etc/passwd",
                "/etc/group", "/etc/localtime"]
log = logging.getLogger("yield.router")
HOP_BY_HOP = {"connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te", "trailers",
              "transfer-encoding", "upgrade", "host", "cookie", "origin", "content-length",
              "x-hermes-session-token", "authorization"}
RESPONSE_FRAMING = {"connection", "keep-alive", "transfer-encoding", "content-length", "upgrade"}
UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
# The dashboard's uvicorn (hermes_cli/web_server.py, default timeout_keep_alive) closes a keep-alive
# connection after 5 s idle; a request sent on it as it closes meets a reset. Drop idle ones sooner.
UPSTREAM_KEEPALIVE_SECONDS = 3.0
# Replayed once, on a new connection, when the connection died before any response. Bodyless only.
RETRY_METHODS = {"GET", "HEAD"}
PLUGIN_API = "/api/plugins/yield"
# Old harness paths of the vendored UI, forwarded to the employee's Yield plugin API: an explicit
# allowlist (path shape + methods); every other /harness/* path reaches the dashboard unchanged.
HARNESS_ALIASES = [(re.compile(pattern), methods) for pattern, methods in [
    (r"/harness/products", {"GET"}),
    (r"/harness/sessions/[^/]+", {"GET"}),
    (r"/harness/results/[^/]+", {"GET"}),
    (r"/harness/artifacts/[^/]+", {"GET", "HEAD"}),
    (r"/harness/artifacts/[^/]+/matrix-panels", {"GET"}),
]]


def employee_id(cookies) -> str | None:
    """The validated employee number from the ``lastuser`` cookie, or None. Other headers are ignored."""
    value = cookies.get(COOKIE, "")
    return value if EMPLOYEE_ID.fullmatch(value) else None


def origin_allowed(origin: str | None, host: str, allowed: frozenset[str]) -> bool:
    """No Origin (non-browser client) passes; a browser Origin must be same-origin or listed."""
    if not origin:
        return True
    if origin in allowed:
        return True
    parts = urlsplit(origin)
    return parts.scheme in {"http", "https"} and parts.netloc.lower() == host.lower()


def sandbox_policy(*, workspace: Path, readable: list[Path], hidden: list[Path], users_root: Path,
                   loopback_ports: list[int]) -> str:
    """Seatbelt profile for one employee's dashboard: read/write only its workspace, read the code and
    the Python install except ``hidden``, no other home, temp or employee folder, and loopback only on
    ``loopback_ports`` (its own port, plus a loopback Oracle tunnel) so it cannot reach another
    employee's dashboard."""
    real = lambda p: os.path.realpath(p)  # Seatbelt matches resolved paths
    ws, roots = real(workspace), [real(p) for p in readable]
    ancestors = sorted({str(a) for p in [ws, *roots] for a in Path(p).parents if str(a) != "/"})
    group = lambda kind, paths: " ".join(f"({kind} {json.dumps(p)})" for p in paths)
    return "\n".join((
        "(version 1)",
        "(allow default)",
        "(deny file-write* (subpath \"/\"))",
        f"(allow file-write* (subpath {json.dumps(ws)}) (subpath \"/dev\"))",
        "(deny file-read* " + group("subpath", ["/Users", "/Volumes", "/private/tmp", "/private/var/folders",
                                                real(users_root)]) + ")",
        f"(allow file-read* {group('subpath', [ws, *roots])})",
        f"(deny file-read* {group('subpath', [real(p) for p in hidden])})" if hidden else "",
        # execute_code's kernel socket: macOS forces it into /tmp (hermes_constants.socket_safe_tmpdir).
        '(allow file-read* file-write* (regex #"^/private/tmp/hermes_rpc_[0-9a-f]+\\.sock$"))',
        f"(allow file-read-metadata {group('literal', ancestors)})",
        '(deny network-outbound (remote ip "localhost:*"))',
        "(allow network-outbound " + " ".join(f'(remote ip "localhost:{p}")' for p in loopback_ports) + ")",
    ))


def bwrap_command(*, workspace: Path, readable: list[Path], hidden: list[Path], port: int,
                  tunnel_ports: list[int]) -> list[str]:
    """Linux confinement for one employee's dashboard, as a command prefix.

    pasta gives it its own network namespace: the router reaches it on host 127.0.0.1:``port``, it
    reaches the internet (model API, a networked Oracle) through pasta's NAT, and of the host loopback
    (the router, every other employee's dashboard) only ``tunnel_ports``. bubblewrap then shows it the
    system files, the code and the Python install read-only and its own workspace read-write, with a
    private /tmp and its own PID namespace; other employees and the repository's parent do not exist."""
    network = ["pasta", "--config-net", "--quiet", "--foreground", "--no-map-gw", "--host-lo-to-ns-lo",
               "-t", f"127.0.0.1/{port}",
               "-u", "none", "-T", ",".join(map(str, tunnel_ports)) or "none", "-U", "none", "--"]
    # Same uid as outside, no capabilities: pasta's namespace would otherwise make it a capable root.
    sandbox = ["bwrap", "--die-with-parent", "--new-session", "--unshare-user", "--unshare-pid",
               "--unshare-ipc", "--unshare-uts", "--unshare-cgroup-try", "--uid", str(os.getuid()),
               "--gid", str(os.getgid()), "--cap-drop", "ALL",
               "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp"]
    for path in [*LINUX_SYSTEM, *map(str, readable)]:
        sandbox += ["--ro-bind-try", path, path]
    sandbox += ["--bind", str(workspace), str(workspace)]
    for path in hidden:
        sandbox += ["--tmpfs", str(path)]
    return [*network, *sandbox, "--"]  # bwrap keeps the caller's cwd (the repository)


def outside(paths, roots: list[Path]) -> list[Path]:
    """The resolved ``paths`` not already under one of ``roots`` (or under an earlier one of themselves)."""
    kept = []
    for path in map(Path, map(os.path.realpath, paths)):
        if not any(path == r or r in path.parents for r in [*map(Path, map(os.path.realpath, roots)), *kept]):
            kept.append(path)
    return kept


def dashboard_command(sandbox: str, *, python: str, port: int, workspace: Path, users_root: Path,
                      tunnel_ports: list[int], shared: Sequence[Path] = ()) -> list[str]:
    """The original ``hermes serve`` command for one employee, wrapped in ``sandbox``; ``shared`` is the
    read-only shared runtime (store, node), added where it lies outside the code and Python."""
    dashboard = [python, "-m", "hermes_cli.main", "serve", "--host", "127.0.0.1", "--port", str(port)]
    readable = [REPO, Path(sys.prefix), Path(sys.base_prefix)]
    readable += outside(shared, readable)
    hidden = [p for p in [REPO / "yield_results"] if p.is_dir()]
    if sandbox == "seatbelt":
        policy = sandbox_policy(workspace=workspace, users_root=users_root, readable=readable, hidden=hidden,
                                loopback_ports=[port, *tunnel_ports])
        return [SANDBOX_EXEC, "-p", policy, *dashboard]
    if sandbox == "bwrap":
        return [*bwrap_command(workspace=workspace, readable=readable, hidden=hidden, port=port,
                               tunnel_ports=tunnel_ports), *dashboard]
    return dashboard


def choose_sandbox(requested: str, platform: str) -> str:
    """``auto`` is Seatbelt on macOS and bwrap on Linux. Anything else, Windows included, has no sandbox,
    so it starts only when ``none`` is asked for by name."""
    if requested == "auto":
        if platform not in AUTO_SANDBOX:
            raise SystemExit(f"no employee sandbox exists for {platform!r}; refusing to start. For a local test "
                             "only, pass --sandbox none (or YIELD_SANDBOX=none): every employee's dashboard then "
                             "runs unconfined, with access to every other employee's folder.")
        return AUTO_SANDBOX[platform]
    if requested not in SANDBOX_TOOLS:
        raise SystemExit(f"unknown sandbox {requested!r}; use one of auto, {', '.join(SANDBOX_TOOLS)}")
    return requested


def default_users_root(environ: dict[str, str], repo: PurePath) -> PurePath:
    """``YIELD_USERS_ROOT``, else ``SYLDAIX`` next to the repository, on every OS."""
    override = environ.get("YIELD_USERS_ROOT")
    return type(repo)(override) if override else repo.parent / "SYLDAIX"


def dsn_loopback_port(dsn: str) -> int | None:
    """The port of an Oracle DSN that points at this machine (an SSH tunnel), else None."""
    descriptor = re.search(r"(?i)\(host\s*=\s*([^)\s]+)\).*?\(port\s*=\s*(\d+)\)", dsn)
    easy = re.match(r"^(?:[a-z]+://)?([^:/\s]+):(\d+)", dsn)
    match = descriptor or easy
    if match and match.group(1).lower() in {"localhost", "127.0.0.1", "::1"}:
        return int(match.group(2))
    return None


def oracle_env() -> dict[str, str]:
    """ORACLE_* settings through the plugin's own reader (YIELD_ORACLE_ENV_FILE, ORACLE_* keys only)."""
    spec = importlib.util.spec_from_file_location("yield_oracle", ADDONS / "plugins" / "yield" / "oracle.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.oracle_settings()


@dataclass
class Backend:
    port: int
    token: str
    process: subprocess.Popen

    @property
    def alive(self) -> bool:
        return self.process.poll() is None


@dataclass
class Router:
    users_root: Path
    ports: list[int]
    allowed_origins: frozenset[str]
    sandbox: str
    runtime: Runtime
    oracle: dict[str, str] = field(default_factory=dict)
    python: str = sys.executable
    backends: dict[str, Backend] = field(default_factory=dict)
    # One lock for every start: two employees starting together must not take the same port.
    spawn_lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    def workspace(self, employee: str) -> Path:
        return self.users_root / employee

    def _prepare_home(self, employee: str) -> tuple[Path, Path]:
        workspace = self.workspace(employee)
        home = workspace / ".hermes"
        (home / "plugins").mkdir(parents=True, exist_ok=True)
        (home / "tmp").mkdir(exist_ok=True)
        # Bundled skills (apple, social media, ...) are not plant work; seed only the essential one.
        (home / ".no-bundled-skills").touch(exist_ok=True)
        config = home / "config.yaml"
        fresh = not config.exists()
        template = yaml.safe_load((ADDONS / "config.yaml.template").read_text(encoding="utf-8"))
        if fresh:
            settings = template
            settings.setdefault("terminal", {})["cwd"] = str(workspace)
        else:
            settings = yaml.safe_load(config.read_text(encoding="utf-8")) or {}

        def section(parent: dict, key: str) -> dict:
            if not isinstance(parent.get(key), dict):
                parent[key] = {}
            return parent[key]

        # Learning needs approval: every skill write is staged, and the curator, which archives skills outside
        # that gate, stays off. A home whose gate is not on predates this policy (its review was forced off) or had
        # the gate switched off; both get the whole policy. After that an employee's own review switch stays.
        review = section(section(settings, "auxiliary"), "background_review")
        curator, skills, memory = (section(settings, key) for key in ("curator", "skills", "memory"))
        adopting = skills.get("write_approval") is not True
        onboarding = section(settings, "onboarding")  # and no Hermes intro/profile offer on a first message
        terminal = section(settings, "terminal")  # and plt.show() in execute_code saves a PNG
        passthrough = terminal.get("env_passthrough")
        passthrough = passthrough if isinstance(passthrough, list) else []
        added = [name for name in template["terminal"]["env_passthrough"] if name not in passthrough]
        toolsets = settings.get("platform_toolsets")
        outdated = [platform for platform in template["platform_toolsets"]
                    if isinstance(toolsets, dict) and toolsets.get(platform) == PREVIOUS_TOOLSETS]
        if (fresh or outdated or added or adopting or curator.get("enabled") is not False
                or onboarding.get("first_contact") != "off"):
            for platform in outdated:
                toolsets[platform] = template["platform_toolsets"][platform]
            if adopting:
                review["enabled"] = True
                skills["write_approval"] = True
                memory.setdefault("write_approval", False)
                memory["nudge_interval"] = 0
            curator["enabled"] = False
            onboarding["first_contact"] = "off"
            terminal["env_passthrough"] = passthrough + added
            temp = home / "config.yaml.tmp"
            temp.write_text(yaml.safe_dump(settings, allow_unicode=True, sort_keys=False), encoding="utf-8")
            os.replace(temp, config)
        link = home / "plugins" / "yield"
        if not os.path.lexists(link):
            if os.name == "nt":
                import _winapi  # a junction needs neither admin nor Developer Mode, unlike a symlink
                _winapi.CreateJunction(str(ADDONS / "plugins" / "yield"), str(link))
            else:
                link.symlink_to(ADDONS / "plugins" / "yield")
        return workspace, home

    def _environment(self, workspace: PurePath, home: PurePath, token: str) -> dict[str, str]:
        # HOME (POSIX) and USERPROFILE (Windows) anchor Path.home(): the profile root and the per-OS-user
        # dashboard lock dir live under it, and XDG_* could point several employees at one shared dir.
        env = {key: value for key, value in os.environ.items()
               if not key.startswith(("HERMES_", "ORACLE_", "YIELD_", "XDG_"))
               and key.upper() not in {"HOME", "USERPROFILE", "TMPDIR", "TEMP", "TMP", "PWD"}}
        env.update(self.oracle)
        env.update(self.runtime.env())
        env.update(HOME=str(workspace), USERPROFILE=str(workspace), HERMES_HOME=str(home),
                   TMPDIR=str(home / "tmp"), TEMP=str(home / "tmp"), TMP=str(home / "tmp"),
                   HERMES_DASHBOARD_SESSION_TOKEN=token, HERMES_DASHBOARD_FILES_ROOT=str(workspace),
                   PATH=os.pathsep.join([str(Path(self.python).parent), env.get("PATH", "/usr/bin:/bin")]),
                   MPLBACKEND="module://yield_mpl_backend",  # plt.show() in execute_code saves a PNG
                   PYTHONPATH=os.pathsep.join(filter(None, [str(ADDONS / "mpl"), env.get("PYTHONPATH")])))
        return env

    def _spawn(self, command: list[str], workspace: Path, home: Path, token: str) -> subprocess.Popen:
        with open(home / "dashboard.log", "ab") as output:
            return subprocess.Popen(command, cwd=REPO, env=self._environment(workspace, home, token),
                                    stdout=output, stderr=output, stdin=subprocess.DEVNULL,
                                    start_new_session=True)  # ignored on Windows

    async def backend(self, employee: str) -> Backend:
        async with self.spawn_lock:
            current = self.backends.get(employee)
            if current is not None and current.alive:
                return current
            used = {b.port for b in self.backends.values() if b.alive}
            port = next((p for p in self.ports if p not in used), None)
            if port is None:
                raise web.HTTPServiceUnavailable(text="no free dashboard port")
            workspace, home = self._prepare_home(employee)
            token = secrets.token_urlsafe(32)
            tunnel = dsn_loopback_port(self.oracle.get("ORACLE_DSN", ""))
            command = dashboard_command(self.sandbox, python=self.python, port=port, workspace=workspace,
                                        users_root=self.users_root, tunnel_ports=[tunnel] if tunnel else [],
                                        shared=self.runtime.readable())
            if self.sandbox == "none":
                log.warning("%s: starting %s's dashboard on port %d without a sandbox",
                            NO_SANDBOX_WARNING, employee, port)
            process = await asyncio.to_thread(self._spawn, command, workspace, home, token)
            backend = Backend(port, token, process)
            await self._wait_ready(backend)
            self.backends[employee] = backend
            return backend

    async def _wait_ready(self, backend: Backend) -> None:
        async with aiohttp.ClientSession() as session:
            for _ in range(240):
                if not backend.alive:
                    raise web.HTTPBadGateway(text="dashboard exited during start")
                try:
                    async with session.get(f"http://127.0.0.1:{backend.port}/api/health") as resp:
                        if resp.status == 200:
                            return
                except aiohttp.ClientError:
                    pass
                await asyncio.sleep(0.5)
        backend.process.terminate()
        raise web.HTTPGatewayTimeout(text="dashboard did not start")

    def stop_all(self) -> None:
        for backend in self.backends.values():
            if backend.alive:
                backend.process.terminate()
        for backend in self.backends.values():
            try:
                backend.process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                backend.process.kill()


def client_session(*, fresh: bool = False, aiohttp_retry: bool = False) -> aiohttp.ClientSession:
    """The router's client for the employee dashboards: bodies pass through undecoded, streams have no deadline.
    ``fresh`` opens a new connection per request, for the one retry after a dead pooled connection.
    ``aiohttp_retry`` keeps aiohttp's own once-on-a-dead-pooled-connection retry of idempotent requests."""
    connector = (aiohttp.TCPConnector(force_close=True) if fresh
                 else aiohttp.TCPConnector(keepalive_timeout=UPSTREAM_KEEPALIVE_SECONDS))
    session = aiohttp.ClientSession(connector=connector, auto_decompress=False,
                                    timeout=aiohttp.ClientTimeout(total=None))
    # aiohttp's own retry replays PUT/DELETE and reuses the same stale pool; _proxy_http owns HTTP retries.
    session._retry_connection = aiohttp_retry  # the switch aiohttp.test_utils.TestClient uses
    return session


async def client_sessions(app: web.Application):
    """aiohttp cleanup context: the sessions the proxy uses for the dashboards, closed on shutdown.
    WebSocket handshakes get their own pool and keep aiohttp's retry: a GET upgrade is safe to resend."""
    app["client"] = client_session()
    app["ws_client"] = client_session(aiohttp_retry=True)
    yield
    await asyncio.gather(app["client"].close(), app["ws_client"].close())


def _dead_connection(error: aiohttp.ClientError) -> bool:
    """The dashboard reset or closed the connection before any response; not a refused connect."""
    return (isinstance(error, (aiohttp.ServerDisconnectedError, aiohttp.ClientOSError))
            and not isinstance(error, aiohttp.ClientConnectorError))


def upstream_target(method: str, raw_path: str) -> str:
    """The dashboard path for ``raw_path``: an allowlisted harness alias becomes its plugin API path."""
    for pattern, methods in HARNESS_ALIASES:
        if method in methods and pattern.fullmatch(raw_path):
            return PLUGIN_API + raw_path.removeprefix("/harness")
    return raw_path


def _index(index: Path, employee: str) -> web.Response | None:
    """``index`` with the employee marker the screen uses to clear another employee's browser storage."""
    if not index.is_file():
        return None
    marker = hashlib.sha256(employee.encode("utf-8")).hexdigest()[:16]
    html = index.read_text(encoding="utf-8").replace(
        "</head>", f'<meta name="yield-employee" content="{marker}"></head>', 1)
    return web.Response(text=html, content_type="text/html", headers={"Cache-Control": "no-store"})


def _unauthenticated() -> web.Response:
    return web.json_response({"error": "unauthenticated", "detail": f"{COOKIE} cookie missing or invalid"},
                             status=401)


async def handle(request: web.Request) -> web.StreamResponse:
    router: Router = request.app["router"]
    employee = employee_id(request.cookies)
    if employee is None:
        return _unauthenticated()
    is_ws = request.headers.get("upgrade", "").lower() == "websocket"
    if (is_ws or request.method in UNSAFE_METHODS) and not origin_allowed(
            request.headers.get("origin"), request.host, router.allowed_origins):
        return web.json_response({"error": "forbidden", "detail": "origin not allowed"}, status=403)
    if request.path.rstrip("/") == "/api/pty" or request.path.startswith("/api/pty/"):
        return web.json_response({"error": "forbidden", "detail": "PTY is disabled"}, status=403)
    if not is_ws and yagent_ui.owns(request.path):
        return await yagent_ui.handle(request, router, employee)
    if not is_ws and request.method in {"GET", "HEAD"}:
        if request.path in {"/", "/index.html"}:
            page = _index(yagent_ui.DIST / "index.html", employee)
            if page is not None:
                return page
            log.warning("Y-Agent UI dist is missing; falling back to the original dashboard")
        elif (asset := yagent_ui.static_asset(request.path, yagent_ui.DIST)) is not None:
            return asset
    backend = await router.backend(employee)
    if is_ws:
        return await _proxy_ws(request, backend)
    return await _proxy_http(request, backend)


async def _proxy_http(request: web.Request, backend: Backend) -> web.StreamResponse:
    headers = {k: v for k, v in request.headers.items() if k.lower() not in HOP_BY_HOP}
    headers["X-Hermes-Session-Token"] = backend.token
    raw_path = request.rel_url.raw_path
    query = request.rel_url.raw_query_string
    target = upstream_target(request.method, raw_path) + (f"?{query}" if query else "")
    url = f"http://127.0.0.1:{backend.port}{target}"
    data = request.content if request.body_exists else None
    async with contextlib.AsyncExitStack() as stack:
        send = lambda session: stack.enter_async_context(session.request(
            request.method, url, headers=headers, allow_redirects=False, data=data))
        try:
            try:
                upstream = await send(request.app["client"])
            except aiohttp.ClientError as error:
                if not (request.method in RETRY_METHODS and data is None and _dead_connection(error)):
                    raise
                log.info("dashboard on port %d dropped %s %s (%r); retrying on a new connection",
                         backend.port, request.method, raw_path, error)
                upstream = await send(await stack.enter_async_context(client_session(fresh=True)))
        except aiohttp.ClientError as error:
            log.warning("dashboard on port %d unreachable for %s %s: %r", backend.port, request.method, raw_path, error)
            return web.json_response({"detail": "employee dashboard unreachable"}, status=502)
        response = web.StreamResponse(status=upstream.status, reason=upstream.reason)
        for key, value in upstream.headers.items():
            if key.lower() not in RESPONSE_FRAMING:
                response.headers.add(key, value)
        if upstream.content_length is not None:  # bodies pass through undecoded, so the length holds (and HEAD keeps it)
            response.content_length = upstream.content_length
        await response.prepare(request)
        async for chunk in upstream.content.iter_any():
            await response.write(chunk)
        await response.write_eof()
        return response


async def _proxy_ws(request: web.Request, backend: Backend) -> web.WebSocketResponse:
    protocols = [p.strip() for p in request.headers.get("sec-websocket-protocol", "").split(",") if p.strip()]
    query = {k: v for k, v in request.query.items() if k not in {"token", "ticket", "internal"}}
    query["token"] = backend.token
    session: aiohttp.ClientSession = request.app["ws_client"]
    async with session.ws_connect(f"http://127.0.0.1:{backend.port}{request.path}", params=query,
                                  protocols=protocols, max_msg_size=0, autoping=False) as upstream:
        client = web.WebSocketResponse(protocols=[upstream.protocol] if upstream.protocol else (),
                                       max_msg_size=0, autoping=False)
        await client.prepare(request)

        async def pump(source, sink):
            async for message in source:
                if message.type == aiohttp.WSMsgType.TEXT:
                    await sink.send_str(message.data)
                elif message.type == aiohttp.WSMsgType.BINARY:
                    await sink.send_bytes(message.data)
                elif message.type == aiohttp.WSMsgType.PING:
                    await sink.ping(message.data)
                elif message.type == aiohttp.WSMsgType.PONG:
                    await sink.pong(message.data)
            await sink.close(code=source.close_code or 1000)

        tasks = [asyncio.create_task(pump(client, upstream)), asyncio.create_task(pump(upstream, client))]
        _, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        for task in pending:
            task.cancel()
        return client


def _port_range(text: str) -> list[int]:
    low, _, high = text.partition("-")
    return list(range(int(low), int(high or low) + 1))


def default_ui(environ) -> str:
    """The ``--ui`` default from ``YIELD_UI``. An old value such as ``console`` (the removed web_console) left
    in a deployment's environment must not stop the router, so anything but yagent is logged and read as yagent."""
    value = environ.get("YIELD_UI", "yagent")
    if value not in UI_CHOICES:
        log.warning("YIELD_UI=%r is no longer a screen (web_console was removed); serving yagent", value)
        return "yagent"
    return value


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9141)
    parser.add_argument("--backend-ports", type=_port_range, default=_port_range("9142-9149"))
    parser.add_argument("--allowed-origin", action="append", default=[],
                        help="Extra browser Origin allowed besides same-origin (repeatable)")
    parser.add_argument("--sandbox", default=os.environ.get("YIELD_SANDBOX", "none"),
                        help="none (the default: every dashboard unconfined), auto (Seatbelt on macOS, bwrap on "
                             "Linux), seatbelt, or bwrap (env YIELD_SANDBOX)")
    parser.add_argument("--ui", choices=UI_CHOICES, default=default_ui(os.environ),
                        help="screen at /: yagent (yagent_frontend), the only one; kept for deploy scripts "
                             "(env YIELD_UI)")
    shared_runtime.add_arguments(parser)
    args = parser.parse_args()
    runtime = shared_runtime.require(shared_runtime.from_args(args))
    sandbox = choose_sandbox(args.sandbox, sys.platform)
    missing = [tool for tool in SANDBOX_TOOLS[sandbox] if shutil.which(tool) is None]
    if missing:
        raise SystemExit(f"sandbox {sandbox!r} is missing {', '.join(missing)}; refusing to start")
    if sandbox == "none":
        log.warning("%s (--sandbox none)", NO_SANDBOX_WARNING)
    else:
        log.info("employee sandbox: %s", sandbox)
    users_root = Path(default_users_root(os.environ, REPO)).resolve()
    router = Router(users_root=users_root, ports=args.backend_ports, oracle=oracle_env(), sandbox=sandbox,
                    runtime=runtime,
                    allowed_origins=frozenset(o.rstrip("/") for o in args.allowed_origin))

    async def on_cleanup(app):
        router.stop_all()

    app = web.Application(client_max_size=0)
    app["router"] = router
    app.cleanup_ctx.append(client_sessions)  # runs before on_cleanup: sessions close, then dashboards stop
    app.on_cleanup.append(on_cleanup)
    app.router.add_route("*", "/{tail:.*}", handle)
    web.run_app(app, host=args.host, port=args.port, print=None)


if __name__ == "__main__":
    main()
