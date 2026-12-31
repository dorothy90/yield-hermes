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

from conftest import FakeOracle, plugin_module
from test_yield_plugin import RecordingContext, call, registered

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


def command_in(text):
    """The one-line command a model copies out of the note or the hint."""
    return next(line for line in text.splitlines() if " --args " in line)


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
    assert (result_dir / "wafer_binmaps_01.png").is_file()
    href = f"/api/plugins/yield/artifacts/{meta['result_id']}.01?session_id=s1"
    assert f"![PT1H · wafer bin maps (red = fail)]({href})" in out.splitlines()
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


def test_failures_exit_nonzero_with_one_safe_message(runner, registered, workdir, capsys):
    history = call(registered, "query_lot_history", lot_ids=["LOTA"], categories=["fdc_alarm"])
    code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps({"lot_result_id": history["result_id"]}),
                    "--workdir", str(workdir), "--session-id", "another-session")
    assert code == 1
    assert out == "status: error\nerror: PermissionError: result belongs to another session\nargs: inline\n"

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
    monkeypatch.setattr(plugin_module("oracle"), "get_oracle_connection",
                        lambda: sqlite3.connect(":memory:", factory=TimingOut))

    error = call(registered, "load_wafer_maps", **MAP_ARGS)["error"]
    assert error.startswith("DPY-4024")
    assert "background=true, notify=true" in error and json.loads(shlex.split(command_in(error))[-1]) == MAP_ARGS

    code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps(MAP_ARGS), "--workdir", str(workdir))
    assert code == 1 and "DPY-4024" in out and "background=true" not in out


def test_background_command_carries_its_arguments(fake_db, workdir, tmp_path, monkeypatch):
    """Both texts give one line that Hermes runs without an approval prompt (nobody answers it in the background)
    and that bash hands to the runner with the exact JSON, whatever characters it holds."""
    from tools.approval_detection import detect_dangerous_command, detect_hardline_command

    folder = tmp_path / "my python $HOME `x`"
    folder.mkdir()
    program = folder / "python3"  # prints its argv
    program.write_text("#!/bin/sh\nprintf '%s\\0' \"$0\" \"$@\"\n", encoding="utf-8")
    program.chmod(0o755)
    monkeypatch.setattr(sys, "executable", str(program))
    ctx = RecordingContext()
    fake_db.register(ctx)
    monkeypatch.setattr(plugin_module("oracle"), "get_oracle_connection",
                        lambda: sqlite3.connect(":memory:", factory=TimingOut))
    args = {**MAP_ARGS, "map_label": '4SA\'s "A" $HOME `id` 저번주', "start_time": "2026-12-06T07:00:00"}
    section, hint = ctx.sections["yield.background"], call(ctx, "load_wafer_maps", **args)["error"]
    args_json = json.dumps(args, ensure_ascii=False)
    # The model fills in only the JSON, with the apostrophe escape the note gives.
    escape = "'\"'\"'"
    assert escape in section
    from_section = command_in(section).replace("<JSON 인자>", args_json.replace("'", escape))

    want = [str(program), str(Path(plugin_module("run_tool").__file__).resolve()), "load_wafer_maps", "--args",
            args_json]
    for command in (from_section, command_in(hint)):
        received = subprocess.run(["bash", "-c", command], capture_output=True, check=True).stdout.decode("utf-8")
        assert received.split("\0")[:-1] == want
        assert detect_dangerous_command(command) == (False, None, None)
        assert detect_hardline_command(command) == (False, None)
    assert "--args-file" not in section + hint
    assert "background=true, notify=true" in section and len(section) < 1000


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
    assert json.loads(shlex.split(command_in(result["background_hint"]))[-1]) == MAP_ARGS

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


def test_script_reads_utf8_arguments_whatever_the_console_encoding(tmp_path):
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONUTF8", "PYTHONIOENCODING")}
    env["PYTHONIOENCODING"] = "cp1252"
    # "없는_인자" is refused by name before any query, so the output shows how stdin was decoded.
    done = subprocess.run([sys.executable, plugin_module("run_tool").__file__, "load_wafer_maps", "--args-json", "-"],
                          input='{"없는_인자": 1}'.encode(), capture_output=True, env=env, cwd=tmp_path, check=False)
    assert done.returncode == 1, done.stderr
    assert "없는_인자" in done.stdout.decode("utf-8")


# --- --args-file: every conversation of one employee shares the workspace and the Hermes scratch directory ---

NAME = "yield_args_maps.json"
ARGS_A = {"lot_ids": ["LOTA"], "oper": "PT1H TEST", "render_maps": True, "map_label": "JOB-A",
          "start_time": "2026-11-01T00:00:00", "end_time": "2026-11-02T00:00:00"}
ARGS_B = {"lot_ids": ["LOTB"], "oper": "PT1H TEST", "render_maps": True, "map_label": "JOB-B",
          "start_time": "2026-11-02T00:00:00", "end_time": "2026-11-03T00:00:00"}


@pytest.fixture
def folders(runner, registered, workdir, tmp_path, monkeypatch):
    """The runner's cwd and the scratch directory of its HERMES_HOME."""
    scratch = tmp_path / "home" / "cache" / "scratch"
    scratch.mkdir(parents=True)
    monkeypatch.setenv("HERMES_HOME", str(tmp_path / "home"))
    monkeypatch.chdir(workdir)
    return {"cwd": workdir.resolve(), "scratch": scratch.resolve()}


def write_args(folder, args):
    path = folder / NAME
    path.write_text(json.dumps(args), encoding="utf-8")
    return path


def test_bare_name_never_runs_the_leftover_of_another_conversation(runner, folders, connections, capsys):
    leftover, mine = write_args(folders["cwd"], ARGS_A), write_args(folders["scratch"], ARGS_B)
    before = leftover.read_bytes(), mine.read_bytes()

    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
    assert code == 2, out
    assert str(leftover) in out and str(mine) in out
    assert not (folders["cwd"] / "yield_results").exists() and connections == []
    assert (leftover.read_bytes(), mine.read_bytes()) == before

    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", str(mine))
    assert code == 0, out
    assert "JOB-B" in out and "JOB-A" not in out and f"args: file {mine}" in out.splitlines()
    applied = next(line for line in out.splitlines() if line.startswith("applied: "))
    assert "[2026-11-02T00:00:00, 2026-11-03T00:00:00)" in applied


@pytest.mark.parametrize("place", ["cwd", "scratch"])
def test_relative_args_file_with_one_match_runs_it(runner, folders, capsys, place):
    path = write_args(folders[place], ARGS_B)
    for _ in range(2):  # the file stays, so the same command can run again
        code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
        assert code == 0, out
        assert "JOB-B" in out and f"args: file {path}" in out.splitlines() and path.is_file()


def test_same_named_files_with_equal_content_run(runner, folders, capsys):
    write_args(folders["cwd"], ARGS_B)
    write_args(folders["scratch"], ARGS_B)
    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
    assert code == 0, out
    assert "JOB-B" in out and len(list((folders["cwd"] / "yield_results").iterdir())) == 1


def test_missing_relative_args_file_names_every_path_checked(runner, folders, monkeypatch, capsys):
    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
    assert code == 2 and str(folders["cwd"] / NAME) in out and str(folders["scratch"] / NAME) in out

    monkeypatch.delenv("HERMES_HOME")
    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
    assert code == 2 and str(folders["cwd"] / NAME) in out and "scratch" not in out
    write_args(folders["cwd"], ARGS_B)
    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
    assert code == 0 and "JOB-B" in out


def test_absolute_args_file_ignores_same_named_files(runner, folders, tmp_path, capsys):
    write_args(folders["cwd"], ARGS_A)
    third = tmp_path / "third"
    third.mkdir()
    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", str(write_args(third, ARGS_B)))
    assert code == 0 and "JOB-B" in out and "JOB-A" not in out


def test_scratch_dir_matches_hermes(runner, folders, capsys):
    from hermes_constants import get_scratch_dir

    path = write_args(get_scratch_dir(prune=False), ARGS_B)
    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
    assert code == 0 and f"args: file {path.resolve()}" in out.splitlines()


def test_report_tail_states_applied_conditions(runner, folders, capsys):
    code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps({**ARGS_B, "lot_cd": "4SS"}))
    assert code == 0 and len(out) < 2000, out
    args, applied, result_dir = out.splitlines()[-3:]
    assert args == "args: inline" and result_dir.startswith("result_dir: ")
    assert applied.startswith("applied: 기간: DF_BIN_JSON.END_TM [2026-11-02T00:00:00, 2026-11-03T00:00:00) KST. "
                              "검사: PT1H TEST. 제품: 4SS. 선택: lot_ids 1 LOT")

    code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps(MAP_ARGS))
    assert code == 0 and out.splitlines()[-2].startswith("applied: 기간: 기간 제한 없음")


def test_invalid_time_in_background_run_is_refused_with_the_fix(runner, folders, connections, capsys):
    code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps({**ARGS_B, "start_time": "2026/12/06"}))
    assert code == 1 and "start_time" in out and "YYYY-MM-DDTHH:MM:SS" in out
    assert not (folders["cwd"] / "yield_results").exists() and connections == []
