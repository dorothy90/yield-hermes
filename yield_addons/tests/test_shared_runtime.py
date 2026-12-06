"""Every dashboard gets the shared runtime, the router refuses to start without it, and the sandbox can read it."""
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import router
import shared_runtime

RUNTIME_KEYS = ("HERMES_RUNTIME_DIR", "HERMES_NODE", "HERMES_TUI_DIR", "HERMES_DISABLE_LAZY_INSTALLS")


def _start(monkeypatch, argv):
    """router.main() up to the point it would serve; returns the Router it built."""
    started = []
    monkeypatch.setattr(sys, "argv", ["router.py", "--sandbox", "none", "--backend-ports", "9151", *argv])
    monkeypatch.setattr(router, "oracle_env", dict)
    monkeypatch.setattr(router.web, "run_app", lambda app, **kw: started.append(app["router"]))
    router.main()
    return started[0]


def _yield_env(monkeypatch, fake_runtime):
    for key, value in fake_runtime.items():
        monkeypatch.setenv(f"YIELD_{key.upper()}", str(value))


def test_child_gets_the_shared_runtime_from_yield_env_and_no_yield_variable(monkeypatch, tmp_path, fake_runtime):
    _yield_env(monkeypatch, fake_runtime)
    monkeypatch.setenv("HERMES_RUNTIME_DIR", "/parent/store")  # the router's own value never reaches a child
    proxy = _start(monkeypatch, [])
    workspace = tmp_path / "SYLDAIX" / "T9000001"
    env = proxy._environment(workspace, workspace / ".hermes", "tok")
    assert {key: env[key] for key in RUNTIME_KEYS} == {
        "HERMES_RUNTIME_DIR": str(fake_runtime["tools_dir"]), "HERMES_NODE": str(fake_runtime["node"]),
        "HERMES_TUI_DIR": str(fake_runtime["tui_dir"]), "HERMES_DISABLE_LAZY_INSTALLS": "1"}
    assert not [key for key in env if key.startswith("YIELD_")]


def test_flags_override_yield_env(monkeypatch, tmp_path, fake_runtime):
    monkeypatch.setenv("YIELD_TOOLS_DIR", str(tmp_path / "elsewhere"))
    proxy = _start(monkeypatch, ["--tools-dir", str(fake_runtime["tools_dir"]), "--node", str(fake_runtime["node"]),
                                 "--tui-dir", str(fake_runtime["tui_dir"])])
    assert proxy.runtime.tools_dir == fake_runtime["tools_dir"]


@pytest.mark.parametrize("remove, named", [
    ("node", "node"), ("facts", "facts.json"), ("entry", "entry.js"), ("package", "package.json"),
    ("web", "index.html"),
])
def test_router_refuses_to_start_when_a_shared_item_is_missing(monkeypatch, tmp_path, fake_runtime, remove, named):
    _yield_env(monkeypatch, fake_runtime)
    store, tui = fake_runtime["tools_dir"], fake_runtime["tui_dir"]
    {"node": lambda: fake_runtime["node"].unlink(), "facts": lambda: (store / "facts.json").unlink(),
     "entry": lambda: (tui / "dist" / "entry.js").unlink(), "package": lambda: (tui / "package.json").unlink(),
     "web": lambda: monkeypatch.setattr(shared_runtime, "WEB_INDEX", tmp_path / "web_dist" / "index.html")}[remove]()
    with pytest.raises(SystemExit) as refused:
        _start(monkeypatch, [])
    assert named in str(refused.value) and "prepare_runtime.py" in str(refused.value)


@pytest.mark.skipif(sys.platform == "win32", reason="the exec bit is POSIX only")
def test_a_node_that_is_not_executable_is_refused(monkeypatch, fake_runtime):
    _yield_env(monkeypatch, fake_runtime)
    fake_runtime["node"].chmod(0o644)
    with pytest.raises(SystemExit, match="node"):
        _start(monkeypatch, [])


@pytest.mark.skipif(sys.platform == "win32", reason="the fake node is a shell script")
def test_a_node_that_exists_but_fails_to_start_is_refused_with_its_stderr(monkeypatch, fake_runtime):
    # As PM's node on Debian arm64 without libatomic1: the file is there and executable, running it exits 127.
    _yield_env(monkeypatch, fake_runtime)
    fake_runtime["node"].write_text("#!/bin/sh\necho 'libatomic.so.1: cannot open shared object file' >&2\nexit 127\n")
    with pytest.raises(SystemExit) as refused:
        _start(monkeypatch, [])
    assert "exit 127" in str(refused.value) and "libatomic.so.1" in str(refused.value)


def test_without_node_flag_the_store_is_asked_through_pm(monkeypatch, fake_runtime):
    # An empty store, read by PM itself (nothing is downloaded): no node, so the router refuses.
    _yield_env(monkeypatch, fake_runtime)
    monkeypatch.delenv("YIELD_NODE")
    with pytest.raises(SystemExit, match=r"node \(not installed in"):
        _start(monkeypatch, [])


def _command(sandbox, workspace, shared):
    return router.dashboard_command(sandbox, python=sys.executable, port=9142, workspace=workspace,
                                    users_root=workspace.parent, tunnel_ports=[], shared=shared)


def test_sandbox_reads_a_shared_runtime_outside_the_repo_once(tmp_path, fake_runtime, monkeypatch):
    # Keep the fixture outside the modeled repository even when --basetemp is inside the checkout.
    monkeypatch.setattr(router, "REPO", tmp_path / "repo")
    workspace = tmp_path / "SYLDAIX" / "T9000001"
    inside = router.REPO / ".build" / "yield-tools"
    shared = [fake_runtime["tools_dir"], fake_runtime["node"], fake_runtime["tui_dir"], inside]
    store, tui = (os.path.realpath(fake_runtime[k]) for k in ("tools_dir", "tui_dir"))

    policy = _command("seatbelt", workspace, shared)[2]
    read = next(line for line in policy.splitlines() if line.startswith("(allow file-read* (subpath"))
    assert read.count(f'(subpath "{store}")') == 1 and f'(subpath "{tui}")' in read
    assert os.path.realpath(fake_runtime["node"]) not in read and str(inside) not in read

    bwrap = _command("bwrap", workspace, shared)
    bound = [bwrap[i + 1] for i, part in enumerate(bwrap) if part == "--ro-bind-try"]
    assert bound.count(store) == 1 and tui in bound
    assert os.path.realpath(fake_runtime["node"]) not in bound and str(inside) not in bound


@pytest.mark.skipif(sys.platform == "win32", reason="the fake node is a shell script")
@pytest.mark.parametrize("script, verdict", [
    ("echo true", True), ("echo false", False),
    ("echo 'Cannot find module' >&2; exit 1", "freshness check failed"), ("echo maybe", "freshness check failed"),
])
def test_prepare_takes_only_a_clean_false_as_stale(tmp_path, script, verdict):
    import prepare_runtime
    node = tmp_path / "node"
    node.write_text(f"#!/bin/sh\n{script}\n")
    node.chmod(0o755)
    if isinstance(verdict, bool):
        assert prepare_runtime.tui_current(node, tmp_path) is verdict
    else:
        with pytest.raises(SystemExit, match=verdict) as refused:
            prepare_runtime.tui_current(node, tmp_path)
        assert "node-deps.mjs" in str(refused.value)
