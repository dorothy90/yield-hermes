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
    return router.Router(users_root=tmp_path / "SYLDAIX", ports=[9142, 9143], allowed_origins=frozenset(),
                         sandbox=sandbox, oracle={"ORACLE_DSN": "db.corp:1521/svc"})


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
    assert command == [r"C:\venv\Scripts\python.exe", "-m", "hermes_cli.main", "dashboard", "--host", "127.0.0.1",
                       "--port", "9142", "--no-open", "--skip-build"]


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
    assert command[1:4] == ["-m", "hermes_cli.main", "dashboard"] and backend.port == 9142
    assert kwargs["cwd"] == router.REPO and kwargs["env"]["HOME"] == str(tmp_path / "SYLDAIX" / "T9000001")
    assert any(router.NO_SANDBOX_WARNING in r.message and "T9000001" in r.message for r in caplog.records)
    assert (tmp_path / "SYLDAIX" / "T9000001" / ".hermes" / "plugins" / "yield" / "plugin.yaml").is_file()


def test_router_startup_without_sandbox_says_so(monkeypatch, caplog):
    started = []
    monkeypatch.setattr(sys, "argv", ["router.py", "--sandbox", "none", "--backend-ports", "9151"])
    monkeypatch.setattr(router, "oracle_env", dict)
    monkeypatch.setattr(router.web, "run_app", lambda app, **kw: started.append(app["router"]))
    with caplog.at_level(logging.WARNING, logger="yield.router"):
        router.main()
    assert started[0].sandbox == "none"
    assert any(router.NO_SANDBOX_WARNING in r.message for r in caplog.records)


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
