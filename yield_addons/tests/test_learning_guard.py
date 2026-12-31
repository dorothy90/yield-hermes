"""The file tools cannot write a skill past the approval gate, and a staged write names the approval screen."""
import json
import sys

import pytest

from conftest import plugin_module


@pytest.fixture
def home(tmp_path, monkeypatch):
    """HERMES_HOME inside the workspace the file tools resolve relative paths against, as the router lays it out."""
    home = tmp_path / "work" / ".hermes"
    (home / "skills").mkdir(parents=True)
    monkeypatch.setenv("HERMES_HOME", str(home))
    monkeypatch.setenv("TERMINAL_CWD", str(home.parent))
    return home


def decision(tool, **args):
    return plugin_module("learning_guard").pre_tool_call(tool_name=tool, args=args, task_id="t1")


def v4a(*headers):
    return "\n".join(["*** Begin Patch", *headers, "*** End Patch"])


def blocked(out):
    return out is not None and out["action"] == "block" and "학습 승인" in out["message"]


def test_direct_writes_into_the_skills_directory_are_blocked(home):
    (home.parent / "link").symlink_to(home / "skills")
    for path in (str(home / "skills" / "x" / "SKILL.md"), ".hermes/skills/x/SKILL.md", "link/x/SKILL.md",
                 str(home / "logs" / ".." / "skills" / "x" / "SKILL.md")):
        assert blocked(decision("write_file", path=path, content="x")), path
        assert blocked(decision("patch", path=path, old_string="a", new_string="b")), path


@pytest.mark.skipif(sys.platform == "linux", reason="needs a case-insensitive disk")
def test_another_case_of_the_directory_is_blocked(home):
    assert blocked(decision("write_file", path=".hermes/Skills/x/SKILL.md", content="x"))


@pytest.mark.parametrize("headers", [
    ["*** Update File: .hermes/skills/x/SKILL.md", "-a", "+b"],
    ["*** Add File: .hermes/skills/x/SKILL.md", "+b"],
    ["***Add File: .hermes/skills/x/SKILL.md", "+b"],
    ["*** Delete File: .hermes/skills/x/SKILL.md"],
    ["*** Move File: draft.md -> .hermes/skills/x/SKILL.md"],
    ["*** Move File: .hermes/skills/x/SKILL.md -> draft.md"],
    ["*** Add File: notes.md", "+b", "*** Add File: .hermes/skills/x/SKILL.md", "+b"],
], ids=["update", "add", "add-without-space", "delete", "move-in", "move-out", "second-file"])
def test_every_file_of_a_multi_file_patch_is_checked(home, headers):
    assert blocked(decision("patch", mode="patch", patch=v4a(*headers)))


def test_deleting_a_link_inside_the_skills_directory_is_blocked(home):
    (home.parent / "notes.md").write_text("x", encoding="utf-8")
    (home / "skills" / "link.md").symlink_to(home.parent / "notes.md")
    assert blocked(decision("patch", mode="patch", patch=v4a("*** Delete File: .hermes/skills/link.md")))


def test_a_configured_skill_directory_is_blocked_too(home):
    (home / "config.yaml").write_text(f"skills:\n  create_dir: {home.parent / 'shared-skills'}\n", encoding="utf-8")
    assert blocked(decision("write_file", path="shared-skills/x/SKILL.md", content="x"))


def test_other_paths_and_tools_are_left_alone(home):
    skill = str(home / "skills" / "x" / "SKILL.md")
    assert decision("write_file", path="report.md", content=skill) is None
    assert decision("write_file", path="skills/report.md", content="x") is None
    assert decision("patch", mode="patch", patch=v4a("*** Add File: notes.md", f"+*** Add File: {skill}")) is None
    assert decision("read_file", path=skill) is None
    assert decision("write_file") is None


def test_hermes_refuses_the_write_and_reports_the_reason(home, fake_db, monkeypatch):
    """Through Hermes' own dispatcher, with the plugin's hooks registered on its plugin manager."""
    import model_tools
    from hermes_cli import plugins

    guard, hooks = plugin_module("learning_guard"), plugins.get_plugin_manager()._hooks
    monkeypatch.setitem(hooks, "pre_tool_call", [guard.pre_tool_call])
    monkeypatch.setitem(hooks, "transform_tool_result", [guard.transform_tool_result])
    target = home / "skills" / "x" / "SKILL.md"
    out = model_tools.handle_function_call("write_file", {"path": str(target), "content": "x"}, task_id="t1")
    assert guard.BLOCKED in json.loads(out)["error"] and not target.exists()

    (home / "config.yaml").write_text("skills:\n  write_approval: true\n", encoding="utf-8")
    content = "---\nname: x\ndescription: A test skill.\n---\n\nSteps.\n"
    out = json.loads(model_tools.handle_function_call(
        "skill_manage", {"action": "create", "name": "x", "content": content}, task_id="t1"))
    assert out["staged"] is True and out["message"] == guard.STAGED and not target.exists()


def test_only_staged_results_are_reworded():
    def reword(tool, result):
        return plugin_module("learning_guard").transform_tool_result(tool_name=tool, result=result)

    staged = json.dumps({"success": True, "staged": True, "pending_id": "0a1b2c3d", "message": "/skills pending"})
    for tool in ("skill_manage", "memory"):
        out = json.loads(reword(tool, staged))
        assert out["pending_id"] == "0a1b2c3d" and "학습 승인" in out["message"] and "/skills" not in out["message"]
    assert reword("terminal", staged) is None
    for result in (json.dumps({"success": True, "message": "saved"}), "not json", "[]"):
        assert reword("skill_manage", result) is None
