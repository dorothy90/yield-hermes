"""The router's identity, origin and sandbox decisions (the sandbox runs for real under sandbox-exec)."""
import asyncio
import logging
import shutil
import socket
import subprocess
import sys
from pathlib import Path, PurePosixPath, PureWindowsPath

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import router
import yagent_ui
from shared_runtime import Runtime


def _request(path, employee=None, upgrade=False):
    from aiohttp.test_utils import make_mocked_request
    headers = {"Cookie": f"lastuser={employee}"} if employee else {}
    if upgrade:
        headers["Upgrade"] = "websocket"
    return make_mocked_request("GET", path, headers=headers)


@pytest.fixture
def ui_router(tmp_path, monkeypatch):
    from unittest.mock import AsyncMock
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text('<html><head></head><body>Y-Agent screen</body></html>')
    (dist / "assets").mkdir()
    (dist / "assets" / "chat-abcd.js").write_text('export const chat = true;')
    (tmp_path / "outside").write_text("not a public asset")
    monkeypatch.setattr(yagent_ui, "DIST", dist)
    proxy = _router(tmp_path, "none")
    proxy.backend = AsyncMock(side_effect=AssertionError("Static UI must not start a backend"))
    return proxy


def test_ui_requires_cookie_and_injects_employee_before_backend(ui_router):
    import re
    async def get(path, employee=None):
        request = _request(path, employee)
        request.app["router"] = ui_router
        return await router.handle(request)
    assert asyncio.run(get("/")).status == 401
    first = asyncio.run(get("/", "A"))
    second = asyncio.run(get("/index.html", "B"))
    assert first.status == second.status == 200
    assert "Y-Agent screen" in first.text
    marker = lambda response: re.search(r'name="yield-employee" content="([a-f0-9]{16})"', response.text)[1]
    assert marker(first) != marker(second)
    assert first.headers["Cache-Control"] == "no-store"
    ui_router.backend.assert_not_called()


@pytest.mark.parametrize("employee,status", [("A", 200), (None, 401)])
def test_ui_assets_are_authenticated_before_backend(ui_router, employee, status):
    request = _request("/assets/chat-abcd.js", employee)
    request.app["router"] = ui_router
    response = asyncio.run(router.handle(request))
    assert response.status == status
    if status == 200:
        assert "javascript" in response.content_type
    ui_router.backend.assert_not_called()


def _forwarded(ui_router, monkeypatch, path):
    """``path`` through router.handle with a stub dashboard: (response, whether the dashboard was asked)."""
    from unittest.mock import AsyncMock
    from aiohttp import web
    ui_router.backend = AsyncMock(return_value=object())
    forward = AsyncMock(return_value=web.Response(text="original dashboard", status=404))
    monkeypatch.setattr(router, "_proxy_http", forward)
    request = _request(path, "A")
    request.app["router"] = ui_router
    return asyncio.run(router.handle(request)), forward.await_count == 1


@pytest.mark.parametrize("path", ["/assets/../../outside", "/assets/%2e%2e/%2e%2e/outside", "/../outside",
                                  "/missing.js"])
def test_ui_assets_are_confined_to_the_dist(ui_router, monkeypatch, path):
    response, forwarded = _forwarded(ui_router, monkeypatch, path)
    assert forwarded and response.text == "original dashboard"
    assert "not a public asset" not in response.text


@pytest.mark.parametrize("path", ["/legacy", "/legacy/", "/yield-ui/assets/chat-abcd.js", "/yield-ui/index.html"])
def test_removed_web_console_paths_are_not_served_by_the_router(ui_router, monkeypatch, path):
    """web_console was removed on 2026-12-27: its paths are no screen of the router, only the dashboard's 404."""
    response, forwarded = _forwarded(ui_router, monkeypatch, path)
    assert forwarded and response.status == 404
    assert "Y-Agent screen" not in response.text and "yield-employee" not in response.text


@pytest.mark.parametrize("upgrade", [False, True])
def test_pty_is_blocked_before_backend(ui_router, upgrade):
    request = _request("/api/pty", "A", upgrade)
    request.app["router"] = ui_router
    assert asyncio.run(router.handle(request)).status == 403
    ui_router.backend.assert_not_called()


@pytest.mark.parametrize("path,upgrade", [("/api/config", False), ("/api/console", False), ("/api/ws", True)])
def test_other_dashboard_routes_still_proxy(ui_router, monkeypatch, path, upgrade):
    from unittest.mock import AsyncMock
    from aiohttp import web
    backend = object()
    ui_router.backend = AsyncMock(return_value=backend)
    forward = AsyncMock(return_value=web.Response(text="upstream"))
    monkeypatch.setattr(router, "_proxy_ws" if upgrade else "_proxy_http", forward)
    request = _request(path, "A", upgrade)
    request.app["router"] = ui_router
    assert asyncio.run(router.handle(request)).text == "upstream"
    forward.assert_awaited_once_with(request, backend)


def test_chat_plugin_manifest():
    import json
    dashboard = Path(__file__).resolve().parents[1] / "plugins/yield/dashboard"
    manifest = json.loads((dashboard / "manifest.json").read_text())
    assert manifest["tab"]["override"] == "/chat"
    assert (dashboard / manifest["entry"]).is_file()
    bundle = (dashboard / manifest["entry"]).read_text()
    assert "const SDK = window.__HERMES_PLUGIN_SDK__;" in bundle
    assert "const React = SDK.React;" in bundle
    assert "const plugins = window.__HERMES_PLUGINS__;" in bundle
    assert "plugins.register('yield', YieldChat)" in bundle
    assert "React.useEffect(" in bundle
    assert "window.top.location.assign('/')" in bundle
    assert "plugins.React" not in bundle


def test_missing_ui_falls_back_to_dashboard(ui_router, monkeypatch, caplog):
    from unittest.mock import AsyncMock
    from aiohttp import web
    (yagent_ui.DIST / "index.html").unlink()
    backend = object()
    ui_router.backend = AsyncMock(return_value=backend)
    forward = AsyncMock(return_value=web.Response(text="original dashboard"))
    monkeypatch.setattr(router, "_proxy_http", forward)
    request = _request("/", "A")
    request.app["router"] = ui_router
    with caplog.at_level(logging.WARNING):
        assert asyncio.run(router.handle(request)).text == "original dashboard"
    assert "dist is missing" in caplog.text
    forward.assert_awaited_once_with(request, backend)


def test_ui_assets_cannot_follow_a_symlink_outside_dist(ui_router, monkeypatch, tmp_path):
    (yagent_ui.DIST / "escape.txt").symlink_to(tmp_path / "outside")
    response, forwarded = _forwarded(ui_router, monkeypatch, "/escape.txt")
    assert forwarded and "not a public asset" not in response.text

macos = pytest.mark.skipif(sys.platform != "darwin", reason="Seatbelt is macOS only")
linux_sandbox = pytest.mark.skipif(sys.platform != "linux" or not (shutil.which("bwrap") and shutil.which("pasta")),
                                   reason="needs Linux with bwrap and pasta")


@pytest.mark.parametrize("value, expected", [
    ("T9000001", "T9000001"), ("ab_C-9", "ab_C-9"), ("x" * 32, "x" * 32),
    ("", None), ("x" * 33, None), ("../etc", None), ("T9 0001", None), ("T9000001/..", None), ("사번", None),
])
def test_only_a_folder_safe_lastuser_cookie_is_an_identity(value, expected):
    assert router.employee_id({"lastuser": value}) == expected


def test_identity_ignores_every_header_but_the_cookie():
    assert router.employee_id({}) is None
    assert router.employee_id({"X-Forwarded-User": "T9000001"}) is None


@pytest.mark.parametrize("origin, allowed", [
    (None, True), ("http://router.corp:9141", True), ("https://front.corp", True),
    ("http://evil.example", False), ("null", False), ("file://x", False),
])
def test_browser_origin_must_be_same_origin_or_listed(origin, allowed):
    assert router.origin_allowed(origin, "router.corp:9141", frozenset({"https://front.corp"})) is allowed


@pytest.mark.parametrize("dsn, port", [
    ("localhost:1522/XE", 1522), ("127.0.0.1:1521/svc", 1521), ("db.corp:1521/svc", None), ("", None),
    ("(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST=localhost)(PORT=1530))(CONNECT_DATA=(SERVICE_NAME=x)))", 1530),
])
def test_only_a_loopback_oracle_dsn_opens_a_loopback_port(dsn, port):
    assert router.dsn_loopback_port(dsn) == port


@pytest.fixture
def two_employees(tmp_path):
    root = tmp_path / "users"
    mine, theirs = root / "A", root / "B"
    for folder in (mine, theirs):
        folder.mkdir(parents=True)
        (folder / "note.txt").write_text(folder.name)
    return root, mine, theirs


def _listener():
    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    return server


@macos
def test_sandbox_confines_one_employee(two_employees, tmp_path):
    root, mine, theirs = two_employees
    own, other = _listener(), _listener()
    code = (
        "import socket\n"
        "def can(f):\n"
        "    try: f(); return 'yes'\n"
        "    except OSError: return 'no'\n"
        f"print(can(lambda: open({str(mine / 'note.txt')!r}).read()),"
        f" can(lambda: open({str(mine / 'new.txt')!r}, 'w').write('x')),"
        f" can(lambda: open({str(theirs / 'note.txt')!r}).read()),"
        f" can(lambda: open({str(tmp_path / 'outside.txt')!r}, 'w').write('x')),"
        f" can(lambda: socket.create_connection(('127.0.0.1', {own.getsockname()[1]}), 2)),"
        f" can(lambda: socket.create_connection(('127.0.0.1', {other.getsockname()[1]}), 2)))\n")
    policy = router.sandbox_policy(workspace=mine, users_root=root, hidden=[],
                                   readable=[Path(sys.prefix), Path(sys.base_prefix)],
                                   loopback_ports=[own.getsockname()[1]])
    result = subprocess.run([router.SANDBOX_EXEC, "-p", policy, sys.executable, "-I", "-c", code],
                            cwd=mine, capture_output=True, text=True, timeout=60, check=False)
    own.close(), other.close()
    # own read, own write, other employee read, write outside, own loopback port, another loopback port
    assert result.stdout.split() == ["yes", "yes", "no", "no", "yes", "no"], result.stderr


# Read a file of the shared store, run its node, write into the store.
SHARED_PROBE = (
    "import subprocess, sys\n"
    "def can(f):\n"
    "    try: f(); return 'yes'\n"
    "    except (OSError, subprocess.CalledProcessError): return 'no'\n"
    "node, store = sys.argv[1:]\n"
    "print(can(lambda: open(store + '/facts.json').read()),"
    " can(lambda: subprocess.run([node, '--version'], check=True, capture_output=True)),"
    " can(lambda: open(store + '/new.txt', 'w').write('x')))\n")


def _shared_probe(sandbox, tmp_path, fake_runtime):
    """Runs SHARED_PROBE in the real ``sandbox`` prefix the router builds for a shared runtime outside the repo."""
    workspace = tmp_path / "SYLDAIX" / "T9000001"
    workspace.mkdir(parents=True)
    store, node = fake_runtime["tools_dir"], fake_runtime["node"]
    command = router.dashboard_command(sandbox, python=sys.executable, port=_free_port(), workspace=workspace,
                                       users_root=workspace.parent, tunnel_ports=[],
                                       shared=[store, node])
    prefix = command[:len(command) - command[::-1].index("--")] if sandbox == "bwrap" else command[:3]
    result = subprocess.run([*prefix, sys.executable, "-I", "-c", SHARED_PROBE, str(node), str(store)], cwd=workspace,
                            capture_output=True, text=True, timeout=60, check=False)
    return result.stdout.split(), result.stderr


@macos
def test_seatbelt_reads_and_runs_a_shared_runtime_outside_the_repo_but_cannot_write_it(tmp_path, fake_runtime):
    seen, stderr = _shared_probe("seatbelt", tmp_path, fake_runtime)
    assert seen == ["yes", "yes", "no"], stderr
    assert not (fake_runtime["tools_dir"] / "new.txt").exists()


@pytest.mark.parametrize("requested, platform, expected", [
    ("auto", "darwin", "seatbelt"), ("auto", "linux", "bwrap"),
    ("none", "win32", "none"), ("none", "linux", "none"), ("bwrap", "linux", "bwrap"),
])
def test_sandbox_is_chosen_by_platform_or_by_name(requested, platform, expected):
    assert router.choose_sandbox(requested, platform) == expected


@pytest.mark.parametrize("requested, platform", [("auto", "win32"), ("auto", "freebsd14"), ("off", "linux"), ("", "linux")])
def test_no_sandbox_is_never_chosen_silently(requested, platform):
    with pytest.raises(SystemExit) as refused:
        router.choose_sandbox(requested, platform)
    assert "refusing" in str(refused.value) or "unknown sandbox" in str(refused.value)
    if platform == "win32":
        assert "--sandbox none" in str(refused.value)


@pytest.mark.parametrize("repo, environ, expected", [
    (PureWindowsPath(r"C:\work\yield-hermes"), {}, PureWindowsPath(r"C:\work\SYLDAIX")),
    (PurePosixPath("/srv/yield-hermes"), {}, PurePosixPath("/srv/SYLDAIX")),
    (PureWindowsPath(r"C:\work\yield-hermes"), {"YIELD_USERS_ROOT": r"D:\users"}, PureWindowsPath(r"D:\users")),
])
def test_users_root_is_syldaix_next_to_the_repo_unless_overridden(repo, environ, expected):
    assert router.default_users_root(environ, repo) == expected


def _router(tmp_path, sandbox):
    runtime = Runtime(tools_dir=tmp_path / "tools", node=tmp_path / "tools" / "node")
    return router.Router(users_root=tmp_path / "SYLDAIX", ports=[9142, 9143], allowed_origins=frozenset(),
                         sandbox=sandbox, runtime=runtime, oracle={"ORACLE_DSN": "db.corp:1521/svc"})


def test_windows_employee_environment_points_every_home_at_the_workspace(tmp_path, monkeypatch):
    for key, value in {"XDG_STATE_HOME": "/shared/state", "HERMES_HOME": "/elsewhere", "ORACLE_PASSWORD": "leak",
                       "YIELD_ORACLE_ENV_FILE": "/x/.env", "USERPROFILE": r"C:\Users\svc"}.items():
        monkeypatch.setenv(key, value)
    workspace = PureWindowsPath(r"C:\work\SYLDAIX\T9000001")
    env = _router(tmp_path, "none")._environment(workspace, workspace / ".hermes", "tok")
    assert env["HOME"] == env["USERPROFILE"] == env["HERMES_DASHBOARD_FILES_ROOT"] == r"C:\work\SYLDAIX\T9000001"
    assert env["HERMES_HOME"] == r"C:\work\SYLDAIX\T9000001\.hermes"
    assert env["TEMP"] == env["TMP"] == env["TMPDIR"] == r"C:\work\SYLDAIX\T9000001\.hermes\tmp"
    assert env["ORACLE_DSN"] == "db.corp:1521/svc" and "ORACLE_PASSWORD" not in env
    assert not [key for key in env if key.startswith(("XDG_", "YIELD_"))]


def test_unsandboxed_command_is_the_plain_original_dashboard():
    command = router.dashboard_command("none", python=r"C:\venv\Scripts\python.exe", port=9142,
                                       workspace=PureWindowsPath(r"C:\work\SYLDAIX\T9000001"),
                                       users_root=PureWindowsPath(r"C:\work\SYLDAIX"), tunnel_ports=[])
    assert command == [r"C:\venv\Scripts\python.exe", "-m", "hermes_cli.main", "serve", "--host", "127.0.0.1",
                       "--port", "9142"]


def test_every_unsandboxed_launch_is_logged_loudly(tmp_path, monkeypatch, caplog):
    launched = []

    class FakeProcess:
        def __init__(self, command, **kwargs):
            launched.append((command, kwargs))

        def poll(self):
            return None

    async def ready(self, backend):
        return None

    monkeypatch.setattr(router.subprocess, "Popen", FakeProcess)
    monkeypatch.setattr(router.Router, "_wait_ready", ready)
    proxy = _router(tmp_path, "none")
    with caplog.at_level(logging.WARNING, logger="yield.router"):
        backend = asyncio.run(proxy.backend("T9000001"))
    command, kwargs = launched[0]
    assert command[1:4] == ["-m", "hermes_cli.main", "serve"] and backend.port == 9142
    assert kwargs["cwd"] == router.REPO and kwargs["env"]["HOME"] == str(tmp_path / "SYLDAIX" / "T9000001")
    assert any(router.NO_SANDBOX_WARNING in r.message and "T9000001" in r.message for r in caplog.records)
    assert (tmp_path / "SYLDAIX" / "T9000001" / ".hermes" / "plugins" / "yield" / "plugin.yaml").is_file()


def test_router_startup_without_sandbox_says_so(monkeypatch, caplog, fake_runtime):
    started = []
    monkeypatch.setattr(sys, "argv", ["router.py", "--sandbox", "none", "--backend-ports", "9151",
                                      "--tools-dir", str(fake_runtime["tools_dir"]),
                                      "--node", str(fake_runtime["node"])])
    monkeypatch.setattr(router, "oracle_env", dict)
    monkeypatch.setattr(router.web, "run_app", lambda app, **kw: started.append(app["router"]))
    with caplog.at_level(logging.WARNING, logger="yield.router"):
        router.main()
    assert started[0].sandbox == "none"
    assert any(router.NO_SANDBOX_WARNING in r.message for r in caplog.records)


@pytest.mark.parametrize("flag, environ, expected", [
    ([], None, "none"), (["--sandbox", "bwrap"], None, "bwrap"), ([], "bwrap", "bwrap"),
    (["--sandbox", "seatbelt"], None, "seatbelt"), (["--sandbox", "none"], "bwrap", "none"),
])
def test_router_starts_unconfined_unless_a_sandbox_is_named(flag, environ, expected, monkeypatch, caplog,
                                                            fake_runtime):
    started = []
    monkeypatch.delenv("YIELD_SANDBOX", raising=False)
    if environ:
        monkeypatch.setenv("YIELD_SANDBOX", environ)
    monkeypatch.setattr(sys, "argv", ["router.py", *flag, "--backend-ports", "9151",
                                      "--tools-dir", str(fake_runtime["tools_dir"]),
                                      "--node", str(fake_runtime["node"])])
    monkeypatch.setattr(router, "oracle_env", dict)
    monkeypatch.setattr(router.shutil, "which", lambda tool: f"/usr/bin/{tool}")
    monkeypatch.setattr(router.web, "run_app", lambda app, **kw: started.append(app["router"]))
    with caplog.at_level(logging.INFO, logger="yield.router"):
        router.main()
    assert started[0].sandbox == expected
    warned = any(router.NO_SANDBOX_WARNING in r.message for r in caplog.records)
    assert warned == (expected == "none")


def _start_router(monkeypatch, fake_runtime, flags):
    """router.main() with ``flags`` up to web.run_app; the Router it would serve."""
    started = []
    monkeypatch.setattr(sys, "argv", ["router.py", *flags, "--backend-ports", "9151",
                                      "--tools-dir", str(fake_runtime["tools_dir"]),
                                      "--node", str(fake_runtime["node"])])
    monkeypatch.setattr(router, "oracle_env", dict)
    monkeypatch.setattr(router.web, "run_app", lambda app, **kw: started.append(app["router"]))
    router.main()
    return started[0]


@pytest.mark.parametrize("flags, environ, warned", [
    (["--ui", "yagent"], None, False), ([], None, False), ([], "yagent", False),
    ([], "console", True), (["--ui", "yagent"], "console", True),
])
def test_router_starts_with_ui_yagent_even_when_yield_ui_still_says_console(flags, environ, warned, monkeypatch,
                                                                             caplog, fake_runtime):
    """Deploy scripts pass --ui yagent; a YIELD_UI=console left from before web_console's removal only warns."""
    monkeypatch.delenv("YIELD_UI", raising=False)
    if environ:
        monkeypatch.setenv("YIELD_UI", environ)
    with caplog.at_level(logging.WARNING, logger="yield.router"):
        assert isinstance(_start_router(monkeypatch, fake_runtime, ["--sandbox", "none", *flags]), router.Router)
    assert any("YIELD_UI='console'" in r.message for r in caplog.records) is warned


def test_ui_console_on_the_command_line_is_refused(monkeypatch, fake_runtime, capsys):
    monkeypatch.delenv("YIELD_UI", raising=False)
    with pytest.raises(SystemExit) as refused:
        _start_router(monkeypatch, fake_runtime, ["--sandbox", "none", "--ui", "console"])
    assert refused.value.code == 2 and "invalid choice: 'console'" in capsys.readouterr().err


def test_default_ui_reads_a_stale_yield_ui_as_yagent(caplog):
    with caplog.at_level(logging.WARNING, logger="yield.router"):
        assert [router.default_ui(env) for env in ({}, {"YIELD_UI": "yagent"}, {"YIELD_UI": "console"})] == [
            "yagent", "yagent", "yagent"]
    stale = [r for r in caplog.records if "YIELD_UI" in r.message]
    assert len(stale) == 1 and "'console'" in stale[0].message and stale[0].levelno == logging.WARNING


def _pairs(command, flag):
    return [tuple(command[i + 1:i + 3]) for i, part in enumerate(command) if part == flag]


def test_bwrap_shows_only_the_system_code_python_and_own_workspace(two_employees, tmp_path):
    root, mine, theirs = two_employees
    repo = Path("/srv/yield-hermes")
    command = router.bwrap_command(workspace=mine, readable=[repo, Path("/opt/venv")], port=9142, tunnel_ports=[1522],
                                   hidden=[repo / "yield_results"])
    network, sandbox = command[:command.index("--") + 1], command[command.index("--") + 1:]
    assert network[0] == "pasta" and {"--no-map-gw", "--host-lo-to-ns-lo"} <= set(network)
    assert network[network.index("-t") + 1] == "127.0.0.1/9142" and network[network.index("-T") + 1] == "1522"
    assert sandbox[0] == "bwrap" and {"--unshare-user", "--unshare-pid", "--die-with-parent"} <= set(sandbox)
    assert sandbox[sandbox.index("--cap-drop") + 1] == "ALL"
    assert sandbox[sandbox.index("--bind") + 1:sandbox.index("--bind") + 3] == [str(mine), str(mine)]
    assert sandbox.count("--bind") == 1
    readonly = [src for src, _ in _pairs(sandbox, "--ro-bind-try")]
    assert {str(repo), "/opt/venv", "/usr"} <= set(readonly)
    assert not [p for p in readonly if p in {"/", "/srv", "/home", str(root), str(theirs)} or p.startswith(str(root))]
    assert "/tmp" in [sandbox[i + 1] for i, part in enumerate(sandbox) if part == "--tmpfs"]
    assert str(repo / "yield_results") in [sandbox[i + 1] for i, part in enumerate(sandbox) if part == "--tmpfs"]
    assert sandbox[-1] == "--"
    assert router.bwrap_command(workspace=mine, readable=[], hidden=[], port=9142, tunnel_ports=[])[
        command.index("-T") + 1] == "none"


@linux_sandbox
def test_bwrap_confines_one_employee(two_employees, tmp_path):
    _root, mine, theirs = two_employees
    tunnel, other = _listener(), _listener()
    code = (
        "import socket\n"
        "def can(f):\n"
        "    try: f(); return 'yes'\n"
        "    except OSError: return 'no'\n"
        f"print(can(lambda: open({str(mine / 'note.txt')!r}).read()),"
        f" can(lambda: open({str(mine / 'new.txt')!r}, 'w').write('x')),"
        f" can(lambda: open({str(theirs / 'note.txt')!r}).read()),"
        f" can(lambda: open({str(tmp_path / 'outside.txt')!r}, 'w').write('x')),"
        f" can(lambda: socket.create_connection(('127.0.0.1', {tunnel.getsockname()[1]}), 2)),"
        f" can(lambda: socket.create_connection(('127.0.0.1', {other.getsockname()[1]}), 2)))\n"
        "print([l.split()[1] for l in open('/proc/self/status') if l.startswith('CapEff')][0])\n")
    prefix = router.bwrap_command(workspace=mine, readable=[Path(sys.prefix), Path(sys.base_prefix)], hidden=[],
                                  port=_free_port(), tunnel_ports=[tunnel.getsockname()[1]])
    result = subprocess.run([*prefix, sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60,
                            check=False)
    tunnel.close(), other.close()
    # own read, own write, other employee read, (write outside), tunnel port, another host loopback port
    seen = result.stdout.split()
    assert seen[:3] + seen[4:6] == ["yes", "yes", "no", "yes", "no"], result.stderr
    assert int(seen[6], 16) == 0  # no capabilities inside
    # A write outside the workspace lands in the sandbox's private tmpfs, never on the host.
    assert (mine / "new.txt").is_file() and not (tmp_path / "outside.txt").exists()


def _free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@linux_sandbox
def test_bwrap_reads_and_runs_a_shared_runtime_outside_the_repo_but_cannot_write_it(tmp_path, fake_runtime):
    seen, stderr = _shared_probe("bwrap", tmp_path, fake_runtime)
    assert seen == ["yes", "yes", "no"], stderr
    assert not (fake_runtime["tools_dir"] / "new.txt").exists()
