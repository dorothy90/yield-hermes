"""``/learning/pending``: an employee reads, approves and rejects the writes the real Hermes gate staged."""
import json

import pytest
import yaml

from test_plugin_api import A, B, client, employees, get

PENDING = "/learning/pending"


def skill_text(body="Steps."):
    return f"---\nname: test-skill\ndescription: A test skill.\n---\n\n# Test\n\n{body}\n"


@pytest.fixture
def gated(employees):
    """Both employees with both gates on, acting as A."""
    for employee in (B, A):
        (employees.home(employee) / "config.yaml").write_text(
            yaml.safe_dump({"skills": {"write_approval": True}, "memory": {"write_approval": True}}), encoding="utf-8")
        employees.act_as(employee)
    return employees


def stage(**kwargs):
    from tools.skill_manager_tool import skill_manage

    out = json.loads(skill_manage(**{"action": "create", "name": "test-skill", **kwargs}))
    assert out["staged"] is True, out
    return out["pending_id"]


def items(client):
    response = get(client, PENDING)
    assert response.status_code == 200 and "no-store" in response.headers["cache-control"]
    return response.json()["items"]


def decide(client, pending_id, decision, subsystem="skills"):
    return get(client, f"{PENDING}/{subsystem}/{pending_id}/{decision}", "POST")


def saved_skill(employees, employee=A):
    found = list(employees.home(employee).glob("skills/**/SKILL.md"))
    return found[0].read_text(encoding="utf-8") if found else None


def save_skill(client, employees, body):
    assert decide(client, stage(content=skill_text(body)), "approve").status_code == 200
    assert saved_skill(employees) == skill_text(body)


def test_a_staged_skill_is_listed_and_saved_only_by_approval(client, gated):
    pending_id = stage(content=skill_text())
    item, = items(client)
    assert item.pop("created_at") > 0 and "A test skill." in item.pop("summary")
    assert item == {"id": pending_id, "subsystem": "skills", "action": "create", "target": "test-skill",
                    "origin": "foreground", "preview": skill_text(), "preview_truncated": False}
    assert saved_skill(gated) is None

    assert decide(client, pending_id, "approve").json() == {"approved": True}
    assert saved_skill(gated) == skill_text()
    assert items(client) == [] and decide(client, pending_id, "approve").status_code == 404


def test_rejecting_drops_the_proposal(client, gated):
    pending_id = stage(content=skill_text())
    assert decide(client, pending_id, "reject").json() == {"rejected": True}
    assert items(client) == [] and saved_skill(gated) is None
    assert decide(client, pending_id, "reject").status_code == 404


def test_a_patch_is_a_diff_and_stays_pending_when_the_skill_moved_on(client, gated):
    save_skill(client, gated, "Old step.")
    pending_id = stage(action="patch", old_string="Old step.", new_string="New step.")
    preview = items(client)[0]["preview"].splitlines()
    assert "-Old step." in preview and "+New step." in preview

    other = stage(action="patch", content=skill_text("Another step."))
    assert decide(client, other, "approve").status_code == 200
    refused = decide(client, pending_id, "approve")
    assert refused.status_code == 409 and refused.json()["detail"]
    assert [item["id"] for item in items(client)] == [pending_id]
    assert saved_skill(gated) == skill_text("Another step.")


@pytest.mark.parametrize("batch", [False, True])
def test_a_full_rewrite_is_previewed_as_what_approval_saves(client, gated, batch):
    """``patch`` with ``content`` replaces the whole file; Hermes' own diff calls it a patch that would fail."""
    save_skill(client, gated, "Old step.")
    op = {"action": "patch", "name": "test-skill", "content": skill_text("New step.")}
    pending_id = stage(**({"action": "", "operations": [op]} if batch else op))
    item, = items(client)
    assert item["action"] == ("batch" if batch else "edit") and item["target"] == "test-skill"
    assert "-Old step." in item["preview"].splitlines() and "+New step." in item["preview"].splitlines()
    assert decide(client, pending_id, "approve").status_code == 200
    assert saved_skill(gated) == skill_text("New step.")


def test_a_long_preview_is_cut(client, gated):
    stage(content=skill_text("x" * 30_000))
    item, = items(client)
    assert len(item["preview"]) == 20_000 and item["preview_truncated"] is True


def test_an_employee_neither_sees_nor_decides_another_ones_proposals(client, gated):
    pending_id = stage(content=skill_text())
    gated.act_as(B)
    assert items(client) == []
    assert {decide(client, pending_id, decision).status_code for decision in ("approve", "reject")} == {404}
    assert saved_skill(gated, B) is None
    gated.act_as(A)
    assert [item["id"] for item in items(client)] == [pending_id]


@pytest.mark.parametrize("decision", ["approve", "reject"])
def test_only_a_hermes_id_in_a_known_store_reaches_a_file(client, gated, decision):
    pending_id = stage(content=skill_text())
    pending = gated.home(A) / "pending"
    record = (pending / "skills" / f"{pending_id}.json").read_text(encoding="utf-8")
    planted = [pending / "skills" / "ABCDEF12.json", pending / "skills" / "abcdef1.json", pending / "other" / "abcdef12.json"]
    for path in planted:
        path.parent.mkdir(exist_ok=True)
        path.write_text(record, encoding="utf-8")
    outside = gated.home(A) / "abcdef12.json"
    outside.write_text(record, encoding="utf-8")
    for subsystem, bad_id in [("skills", "ABCDEF12"), ("skills", "abcdef1"), ("other", "abcdef12"),
                              ("skills", "..%2F..%2Fabcdef12"), ("..", "abcdef12"), ("%2E%2E", "abcdef12")]:
        assert decide(client, bad_id, decision, subsystem).status_code == 404
    assert all(path.exists() for path in [*planted, outside]) and saved_skill(gated) is None


def test_memory_proposals_show_the_whole_entry_and_apply(client, gated):
    from tools.memory_tool import load_on_disk_store, memory_tool

    def propose(**kwargs):
        out = json.loads(memory_tool(store=load_on_disk_store(), **kwargs))
        assert out["staged"] is True, out
        return out["pending_id"]

    added = propose(action="add", target="user", content="Prefers tables first.")
    item, = items(client)
    assert (item["subsystem"], item["action"], item["target"]) == ("memory", "add", "user")
    assert item["preview"] == "+ Prefers tables first."
    assert decide(client, added, "approve", "memory").status_code == 200
    user_file = gated.home(A) / "memories" / "USER.md"
    assert "Prefers tables first." in user_file.read_text(encoding="utf-8")

    changed = propose(action="patch", target="user", old_text="tables", content="charts")
    assert items(client)[0]["preview"].splitlines() == ["  Prefers tables first.", "- tables", "+ charts"]
    assert decide(client, changed, "approve", "memory").status_code == 200
    propose(action="remove", target="user", old_text="charts")
    assert items(client)[0]["preview"] == "- Prefers charts first."


def test_the_gates_follow_the_config(client, employees):
    for skills, memory in ((True, False), (False, True)):
        employees.act_as(A)
        (employees.home(A) / "config.yaml").write_text(
            yaml.safe_dump({"skills": {"write_approval": skills}, "memory": {"write_approval": memory}}) + "#" * skills,
            encoding="utf-8")
        assert get(client, PENDING).json()["gates"] == {"skills": skills, "memory": memory}


def test_the_settings_switch_reads_and_saves_through_the_original_config_api(gated):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from hermes_cli.web_routers import config_env

    app = FastAPI()
    app.include_router(config_env.config_router)
    app.include_router(config_env.router)
    api = TestClient(app)
    review = lambda: api.get("/api/config").json()["auxiliary"]["background_review"]["enabled"]
    assert review() is True
    patch = {"auxiliary": {"background_review": {"enabled": False}}}
    assert api.put("/api/config", json={"config": patch}).status_code == 200
    assert review() is False
    from tools import write_approval
    assert write_approval.write_approval_enabled("skills") is True
