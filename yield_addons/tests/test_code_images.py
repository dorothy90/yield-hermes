"""Images an execute_code run saves reach the chat: published as artifacts and present in the final answer."""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import pytest
import yaml

from conftest import REPO, load_plugin, plugin_module
from test_plugin_api import A, client, employees, get

PNG = b"\x89PNG\r\n\x1a\n" + b"pixels"
JPG = b"\xff\xd8\xff\xe0" + b"pixels"


class Hooks:
    """The hooks the plugin registers, called with the payloads Hermes sends."""

    def __init__(self):
        self.found = {}
        load_plugin().register(self)

    def register_hook(self, name, callback):
        self.found[name] = callback

    def has_capability(self, _name):
        return False

    def register_tool(self, **_):
        pass

    def register_system_prompt_section(self, *_):
        pass

    def register_skill(self, *_, **__):
        pass

    def start(self, session="s1", turn="t1", call="c1", tool="execute_code"):
        assert self.found["pre_tool_call"](tool_name=tool, args={}, task_id=session, session_id=session,
                                           turn_id=turn, tool_call_id=call) is None

    def finish(self, session="s1", turn="t1", call="c1", tool="execute_code", code="", output="done"):
        result = json.dumps({"status": "success", "output": output})
        changed = self.found["transform_tool_result"](tool_name=tool, args={"code": code}, result=result,
                                                      task_id=session, session_id=session, turn_id=turn,
                                                      tool_call_id=call)
        return None if changed is None else json.loads(changed)

    def answer(self, text="답변입니다.", session="s1", turn="t1"):
        return self.found["transform_llm_output"](response_text=text, session_id=session, turn_id=turn) or text

    def end(self, session="s1", turn="t1"):
        self.found["on_session_end"](session_id=session, turn_id=turn)


@pytest.fixture
def workspace(employees):
    employees.session(A, "s1")
    employees.session(A, "s2")
    employees.act_as(A)
    return employees.workspace(A)


@pytest.fixture
def hooks():
    return Hooks()


def save(path: Path, data=PNG, age=0):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    if age:
        os.utime(path, (time.time() - age,) * 2)
    return path


def images_in(text):
    return re.findall(r"!\[([^\]]*)\]\((/api/plugins/yield/artifacts/[^)]+)\)", text)


@pytest.mark.parametrize(("name", "data", "mime"), [("맵.png", PNG, "image/png"), ("b.JPG", JPG, "image/jpeg"),
                                                    ("c.jpeg", JPG, "image/jpeg")])
def test_an_image_saved_in_any_folder_is_served_and_ends_the_answer(client, workspace, hooks, name, data, mime):
    hooks.start()
    save(workspace / "내 분석" / "deep" / name, data)
    out = hooks.finish()
    assert out["status"] == "success" and out["output"] == "done"

    text = hooks.answer("요약입니다.")
    assert text.startswith("요약입니다.\n\n") and [title for title, _ in images_in(text)] == [name]
    assert [ref["markdown"] for ref in out["artifact_refs"]] == [text.removeprefix("요약입니다.\n\n")]
    response = client.get(images_in(text)[0][1])
    assert response.status_code == 200 and response.content == data
    assert response.headers["content-type"] == mime
    assert response.headers["content-disposition"].startswith("inline;")
    [listed] = get(client, "/sessions/s1").json()["results"]
    assert listed["is_wafer_map"] is False and [ref["kind"] for ref in listed["artifact_refs"]] == ["file"]


def test_an_image_the_model_already_placed_is_not_repeated(workspace, hooks):
    hooks.start()
    save(workspace / "a.png")
    save(workspace / "b.png")
    placed, other = [ref["markdown"] for ref in hooks.finish()["artifact_refs"]]
    text = hooks.answer(f"앞\n\n{placed}\n\n뒤")
    assert text == f"앞\n\n{placed}\n\n뒤\n\n{other}"
    assert hooks.answer(text) == text


def test_only_images_of_this_run_inside_the_workspace_are_taken(workspace, hooks, tmp_path, monkeypatch):
    monkeypatch.setattr(plugin_module("code_images"), "MAX_IMAGE_BYTES", 100)
    save(workspace / "before.png", age=60)
    changed = save(workspace / "changed.png", age=60)
    outside = tmp_path / "outside"
    outside.mkdir()
    (workspace / "linked").symlink_to(outside, target_is_directory=True)
    hooks.start()
    save(outside / "secret.png")
    (workspace / "link.png").symlink_to(outside / "secret.png")
    save(workspace / "yield_results" / "x" / "map.png")
    save(workspace / ".cache" / "hidden.png")
    save(workspace / "empty.png", b"")
    save(workspace / "large.png", PNG + b"x" * 100)
    save(workspace / "drawing.svg", b"<svg/>")
    changed.write_bytes(PNG + b"new")
    assert [ref["title"] for ref in hooks.finish()["artifact_refs"]] == ["changed.png"]


def test_a_run_without_images_and_other_tools_change_nothing(workspace, hooks):
    hooks.start()
    assert hooks.finish() is None
    hooks.start(tool="terminal")
    save(workspace / "a.png")
    assert hooks.finish(tool="terminal") is None
    assert hooks.answer("그대로") == "그대로"


def test_a_burst_of_images_is_cut_to_the_newest_and_the_model_is_told(workspace, hooks):
    hooks.start()
    now = time.time() + 5
    for number in range(15):
        os.utime(save(workspace / f"{number:02d}.png"), (now + number,) * 2)
    out = hooks.finish()
    assert [ref["title"] for ref in out["artifact_refs"]] == [f"{number:02d}.png" for number in range(3, 15)]
    assert "12 of 15" in out["artifact_note"]


def test_a_redrawn_file_shows_only_its_last_version(client, workspace, hooks):
    for call, data in (("c1", PNG + b"1"), ("c2", PNG + b"2!")):
        hooks.start(call=call)
        save(workspace / "chart.png", data)
        assert hooks.finish(call=call)["artifact_refs"]
    [(_, href)] = images_in(hooks.answer())
    assert client.get(href).content == PNG + b"2!"


def test_parallel_calls_of_one_turn_publish_a_file_once(workspace, hooks):
    hooks.start(call="c1")
    hooks.start(call="c2")
    save(workspace / "a.png")
    assert hooks.finish(call="c1")["artifact_refs"]
    assert hooks.finish(call="c2") is None
    assert len(images_in(hooks.answer())) == 1


def test_images_do_not_reach_another_turn_or_session(workspace, hooks):
    hooks.start()
    save(workspace / "a.png")
    hooks.finish()
    assert images_in(hooks.answer(session="s2", turn="t2")) == []
    hooks.end()
    hooks.start(turn="t3")
    assert hooks.finish(turn="t3") is None
    assert images_in(hooks.answer(turn="t3")) == []


def test_overlapping_sessions_each_get_only_the_files_their_own_run_names(workspace, hooks):
    hooks.start("s1", "t1", "c1")
    hooks.start("s2", "t2", "c2")
    save(workspace / "one.png")
    save(workspace / "two.png")
    hooks.finish("s1", "t1", "c1", code="fig.savefig('one.png')")
    hooks.finish("s2", "t2", "c2", output="Figure saved: two.png")
    assert [title for title, _ in images_in(hooks.answer())] == ["one.png"]
    [(title, href)] = images_in(hooks.answer(session="s2", turn="t2"))
    assert title == "two.png" and href.endswith("?session_id=s2")


def test_a_timed_out_call_stops_counting_as_overlap_when_its_turn_ends(workspace, hooks):
    hooks.start("s1", "t1", "c1")  # Hermes sends no transform_tool_result for a call it gave up on
    hooks.end("s1", "t1")
    hooks.start("s2", "t2", "c2")
    save(workspace / "a.png")
    assert hooks.finish("s2", "t2", "c2")["artifact_refs"]


# --- plt.show() -------------------------------------------------------------------------------------------

CHILD_ENV = """
import json, sys
from tools.code_execution_env import _build_child_env
print(json.dumps(_build_child_env(rpc_endpoint="x", rpc_token="t", tmpdir=sys.argv[1], child_python=sys.executable)))
"""
SHOW = """
import matplotlib.pyplot as plt
plt.plot([1, 2]); plt.figure(); plt.plot([2, 1])
plt.show()
assert plt.get_fignums() == []
plt.show()
"""


def test_plt_show_in_the_routers_execute_code_environment_shows_the_figures(workspace, hooks, tmp_path):
    """The router's home and environment, the original scrub, then a child python like the kernel's."""
    from test_router import _router

    proxy = _router(tmp_path, "none")
    prepared, home = proxy._prepare_home(A)
    assert prepared == workspace
    built = subprocess.run([sys.executable, "-c", CHILD_ENV, str(tmp_path)], cwd=REPO, capture_output=True, text=True,
                           env=proxy._environment(workspace, home, "tok"), timeout=120, check=True)
    child_env = json.loads(built.stdout.strip().splitlines()[-1])
    assert child_env["MPLBACKEND"] == "module://yield_mpl_backend"
    assert str(REPO / "yield_addons" / "mpl") in child_env["PYTHONPATH"].split(os.pathsep)

    hooks.start()
    shown = subprocess.run([sys.executable, "-c", SHOW], cwd=workspace, env=child_env, capture_output=True, text=True,
                           timeout=120, check=False)
    assert shown.returncode == 0, shown.stderr
    files = sorted((workspace / "outputs").iterdir())
    assert len(files) == 2 and all(path.read_bytes().startswith(PNG[:8]) for path in files)
    assert all(str(path) in shown.stdout for path in files)
    assert {ref["title"] for ref in hooks.finish()["artifact_refs"]} == {path.name for path in files}


@pytest.mark.parametrize(("terminal", "expected"), [
    (None, {"env_passthrough": ["MPLBACKEND"]}),
    ({"cwd": "/w", "env_passthrough": ["MY_VAR"]}, {"cwd": "/w", "env_passthrough": ["MY_VAR", "MPLBACKEND"]}),
])
def test_an_existing_home_gains_the_passthrough_once_and_keeps_its_own(tmp_path, terminal, expected):
    from test_router import _router

    proxy = _router(tmp_path, "none")
    config = proxy.workspace(A) / ".hermes" / "config.yaml"
    config.parent.mkdir(parents=True)
    config.write_text(yaml.safe_dump({"model": {"default": "kept/model"}, **({"terminal": terminal} if terminal else {})}))
    proxy._prepare_home(A)
    settings = yaml.safe_load(config.read_text(encoding="utf-8"))
    assert settings["terminal"] == expected and settings["model"]["default"] == "kept/model"
    before = config.read_bytes()
    proxy._prepare_home(A)
    assert config.read_bytes() == before
