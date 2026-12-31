"""Hermes proposes skills after a turn, but no skill is saved in a prepared employee home before it is approved."""
import json
import os
import subprocess
import sys

import pytest
import yaml

from conftest import REPO

SETTINGS = """
import json
from agent import curator
from agent.background_review import load_background_review_settings
from hermes_cli.config import load_config
from tools import write_approval as wa
print(json.dumps([load_background_review_settings()[0], curator.is_enabled(), wa.write_approval_enabled("skills"),
                  wa.write_approval_enabled("memory"), load_config()["memory"]["nudge_interval"]]))
"""
SAVE_SKILL = """
import sys
from tools.skill_manager_tool import skill_manage
from tools.skill_provenance import set_current_write_origin
set_current_write_origin(sys.argv[1])
print(skill_manage(action="create", name="test-skill",
                   content="---\\nname: test-skill\\ndescription: A test skill.\\n---\\n\\n# Test\\n\\nSteps.\\n"))
"""
POLICY = [True, False, True, False, 0]  # review on, curator off, skill gate on, memory gate off, no memory review


def _hermes(home, probe, *args):
    env = {key: value for key, value in os.environ.items() if not key.startswith(("ORACLE_", "HERMES_"))}
    env["HERMES_HOME"] = str(home)
    done = subprocess.run([sys.executable, "-c", probe, *args], cwd=REPO, env=env,
                          capture_output=True, text=True, timeout=120, check=True)
    return json.loads(done.stdout.strip().splitlines()[-1])


def _config(home):
    return yaml.safe_load((home / "config.yaml").read_text(encoding="utf-8"))


@pytest.fixture
def proxy(tmp_path):
    from test_router import _router

    return _router(tmp_path, "none")


def _home(proxy, **settings):
    home = proxy.workspace("T9000001") / ".hermes"
    home.mkdir(parents=True)
    (home / "config.yaml").write_text(yaml.safe_dump(settings), encoding="utf-8")
    return home


def test_new_homes_and_homes_with_learning_forced_off_get_the_policy(proxy):
    old = _home(proxy, model={"default": "kept/model"}, auxiliary={"background_review": {"enabled": False}},
                curator={"enabled": False})
    for employee in ("T9000001", "T9000002"):
        _, home = proxy._prepare_home(employee)
        assert _hermes(home, SETTINGS) == POLICY
    assert _config(old)["model"]["default"] == "kept/model"


def test_an_employee_who_turned_proposals_off_keeps_that(proxy):
    _, home = proxy._prepare_home("T9000001")
    settings = _config(home)
    settings["auxiliary"]["background_review"]["enabled"] = False
    (home / "config.yaml").write_text(yaml.safe_dump(settings), encoding="utf-8")
    before = (home / "config.yaml").read_bytes()

    proxy._prepare_home("T9000001")
    assert (home / "config.yaml").read_bytes() == before


def test_a_gate_switched_off_comes_back_and_a_memory_gate_stays_on(proxy):
    _home(proxy, skills={"write_approval": False}, memory={"write_approval": True})
    _, home = proxy._prepare_home("T9000001")
    assert _hermes(home, SETTINGS) == [True, False, True, True, 0]


@pytest.mark.parametrize("origin", ["foreground", "background_review"])
def test_a_skill_write_waits_for_approval(proxy, origin):
    _, home = proxy._prepare_home("T9000001")
    out = _hermes(home, SAVE_SKILL, origin)
    assert out["staged"] is True
    record = json.loads((home / "pending" / "skills" / f"{out['pending_id']}.json").read_text(encoding="utf-8"))
    assert record["origin"] == origin and record["payload"]["name"] == "test-skill"
    assert not list(home.glob("skills/**/SKILL.md"))


def test_without_the_gate_the_same_write_is_saved(proxy):
    """The control for the test above: the gate is what stops the write."""
    home = _home(proxy, skills={"write_approval": False})
    assert "staged" not in _hermes(home, SAVE_SKILL, "background_review")
    assert list(home.glob("skills/**/SKILL.md"))
