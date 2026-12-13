"""The background runner (plugins/yield/run_tool.py) and the chat-side guidance that points to it."""
import io
import json
import os
import shlex
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import FakeOracle, load_plugin, plugin_module
from test_yield_plugin import call, registered

MAP_ARGS = {"lot_ids": ["LOTA"], "oper": "PT1H TEST", "render_maps": True}


@pytest.fixture
def runner(fake_db, monkeypatch):
    """The runner module, with every process-wide setting it changes restored afterwards."""
    maps = plugin_module("tools.load_wafer_maps")
    monkeypatch.setattr(maps, "ORACLE_CALL_TIMEOUT_MS", maps.ORACLE_CALL_TIMEOUT_MS)
    return plugin_module("run_tool")


@pytest.fixture
def connections(fake_db, monkeypatch):
    """Every Oracle connection the tools open, to read the call_timeout they were given."""
    oracle = plugin_module("oracle")
    opened, fake = [], oracle.get_oracle_connection

    def record():
        connection = fake()
        connection.call_timeout = None
        opened.append(connection)
        return connection

    monkeypatch.setattr(oracle, "get_oracle_connection", record)
    return opened


def run(runner, capsys, *argv):
    code = runner.main(list(argv))
    return code, capsys.readouterr().out


def test_defaults_come_from_session_env_and_cwd(runner, registered, workdir, monkeypatch, capsys):
    history = call(registered, "query_lot_history", lot_ids=["LOTA", "LOTB"], categories=["fdc_alarm"])
    monkeypatch.chdir(workdir)
    monkeypatch.delenv("TERMINAL_CWD")
    monkeypatch.setenv("HERMES_SESSION_ID", "s1")

    code, out = run(runner, capsys, "load_wafer_maps", "--args",
                    json.dumps({"lot_result_id": history["result_id"], "oper": "PT1H TEST"}))

    assert code == 0, out
    meta = {line.split(": ", 1)[0]: line.split(": ", 1)[1] for line in out.splitlines() if ": " in line}
    assert meta["status"] == "success" and meta["tool"] == "load_wafer_maps"
    result_dir = Path(meta["result_dir"])
    assert result_dir == (workdir / "yield_results" / meta["result_id"]).resolve()
    assert (result_dir / "wafer_binmaps_01_LOTA.png").is_file()
    href = f"/api/plugins/yield/artifacts/{meta['result_id']}.01?session_id=s1"
    assert f"![PT1H · LOTA wafer bin maps (red = fail)]({href})" in out.splitlines()
    assert "- Normalized wafer map dies (wafer_map_dies): 75 rows, wafer_map_dies.csv" in out
    assert (result_dir / "wafer_map_dies.csv").is_file()
    assert (result_dir / "background_report.txt").read_text(encoding="utf-8") == out
    # The completion notice keeps only the last 2,000 chars; result_dir is the last line for that reason.
    assert len(out) < 2000 and out.splitlines()[-1] == f"result_dir: {result_dir}"


def test_args_file_stdin_workdir_and_session_flags(runner, registered, tmp_path, monkeypatch, capsys):
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    args_file = tmp_path / "args.json"
    args_file.write_text(json.dumps(MAP_ARGS), encoding="utf-8")
    monkeypatch.setenv("HERMES_SESSION_ID", "from-env")

    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", str(args_file),
                    "--workdir", str(elsewhere), "--session-id", "s9")
    assert code == 0, out
    result_id = next(line.split(": ")[1] for line in out.splitlines() if line.startswith("result_id: "))
    meta = json.loads((elsewhere / "yield_results" / result_id / "meta.json").read_text(encoding="utf-8"))
    assert meta["session_id"] == "s9"

    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(MAP_ARGS)))
    code, out = run(runner, capsys, "load_wafer_maps", "--args-json", "-", "--workdir", str(elsewhere))
    assert code == 0 and "status: success" in out


def test_result_matches_the_chat_tool(runner, registered, workdir, capsys):
    chat = call(registered, "load_wafer_maps", **MAP_ARGS)
    code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps(MAP_ARGS), "--workdir", str(workdir),
                    "--session-id", "s1")
    assert code == 0
    assert f"status: {chat['status']}" in out and f"summary: {chat['summary'][:400]}" in out


def test_failures_exit_nonzero_with_one_safe_message(runner, registered, workdir, capsys):
    history = call(registered, "query_lot_history", lot_ids=["LOTA"], categories=["fdc_alarm"])
    code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps({"lot_result_id": history["result_id"]}),
                    "--workdir", str(workdir), "--session-id", "another-session")
    assert code == 1
    assert out == "status: error\nerror: PermissionError: result belongs to another session\n"

    code, out = run(runner, capsys, "load_wafer_maps", "--args", "{not json", "--workdir", str(workdir))
    assert code == 2 and out.startswith("status: error\nerror: invalid tool arguments:") and "Traceback" not in out


def test_runner_lengthens_only_its_own_oracle_call_timeout(runner, registered, connections, workdir, capsys):
    call(registered, "load_wafer_maps", **MAP_ARGS)
    assert {c.call_timeout for c in connections} == {60_000}
    connections.clear()
    run(runner, capsys, "load_wafer_maps", "--args", json.dumps(MAP_ARGS), "--workdir", str(workdir))
    assert {c.call_timeout for c in connections} == {runner.BACKGROUND_CALL_TIMEOUT_MS}
    connections.clear()
    run(runner, capsys, "load_wafer_maps", "--args", json.dumps(MAP_ARGS), "--workdir", str(workdir),
        "--oracle-call-timeout-ms", "1234")
    assert {c.call_timeout for c in connections} == {1234}


class TimingOut(FakeOracle):
    def cursor(self):
        raise RuntimeError("DPY-4024: call timeout of 60000 ms exceeded")


def test_foreground_timeout_points_to_the_background_runner(runner, registered, workdir, monkeypatch, capsys):
    plugin = load_plugin()
    monkeypatch.setattr(plugin_module("oracle"), "get_oracle_connection",
                        lambda: sqlite3.connect(":memory:", factory=TimingOut))

    error = call(registered, "load_wafer_maps", **MAP_ARGS)["error"]
    assert error.startswith("DPY-4024")
    assert "background=true, notify=true" in error and plugin.runner_command("load_wafer_maps") in error

    code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps(MAP_ARGS), "--workdir", str(workdir))
    assert code == 1 and "DPY-4024" in out and "background=true" not in out


def test_background_section_names_this_python_and_runner(registered):
    section = registered.sections["yield.background"]
    runner_path = Path(plugin_module("run_tool").__file__).resolve()
    command = next(line for line in section.splitlines() if "--args-file" in line)
    assert shlex.split(command) == [sys.executable, str(runner_path), "load_wafer_maps",
                                    "--args-file", "yield_args_maps.json"]
    assert "background=true, notify=true" in section
    assert len(section) < 1000


def test_runner_command_survives_spaces_and_shell_metacharacters(monkeypatch):
    plugin = load_plugin()
    python, script = "/opt/my python/$HOME/bin/python3", "/srv/yield `tools`/run_tool.py"
    monkeypatch.setattr(sys, "executable", python)
    monkeypatch.setattr(plugin, "RUNNER", Path(script))
    want = [python, script, "load_wafer_maps", "--args-file", "yield_args_maps.json"]

    command = plugin.runner_command("load_wafer_maps")
    assert shlex.split(command) == want
    assert command in plugin.background_note().splitlines()
    # What bash (the terminal tool's shell) actually hands the program as argv.
    echoed = subprocess.run(["bash", "-c", "printf '%s\\0' " + command], capture_output=True, check=True).stdout
    assert echoed.decode().split("\0")[:-1] == want


def test_later_page_timeout_in_the_foreground_adds_the_background_hint(runner, registered, workdir, monkeypatch,
                                                                       capsys):
    maps = plugin_module("tools.load_wafer_maps")
    first_page_only = maps._map_pages

    def timing_out_after_first_page(*args, **kwargs):
        pages = first_page_only(*args, **kwargs)
        try:
            yield next(pages)
        finally:
            pages.close()
        raise RuntimeError("DPY-4024: call timeout of 60000 ms exceeded")

    monkeypatch.setattr(maps, "_map_pages", timing_out_after_first_page)
    result = call(registered, "load_wafer_maps", **MAP_ARGS)
    assert result["status"] == "partial"
    assert result["scope"]["wafer_maps"]["scan_error"].startswith("DPY-4024")
    assert load_plugin().runner_command("load_wafer_maps") in result["background_hint"]

    code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps(MAP_ARGS), "--workdir", str(workdir))
    assert code == 0 and "status: partial" in out and "background=true" not in out


def test_script_prints_utf8_whatever_the_console_encoding(tmp_path):
    missing = tmp_path / "인자 없음.json"
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONUTF8", "PYTHONIOENCODING")}
    env["PYTHONIOENCODING"] = "cp1252"  # a Windows console default that cannot encode Hangul
    done = subprocess.run([sys.executable, plugin_module("run_tool").__file__, "load_wafer_maps",
                           "--args-file", str(missing)], capture_output=True, env=env, cwd=tmp_path, check=False)
    assert done.returncode == 2, done.stderr
    assert str(missing) in done.stdout.decode("utf-8")
