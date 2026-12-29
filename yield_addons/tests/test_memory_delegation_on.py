"""Y-Agent homes send Hermes' memory and delegate_task tools to the model; toolset lists an employee edited stay."""
import json
import os
import subprocess
import sys

import pytest
import yaml

from conftest import REPO

PROBE = ("import json\n"
         "from hermes_cli.config import load_config\n"
         "from hermes_cli.tools_config import _get_platform_tools\n"
         "from model_tools import get_tool_definitions\n"
         "print(json.dumps({p: [d['function']['name'] for d in get_tool_definitions("
         "enabled_toolsets=sorted(_get_platform_tools(load_config(), p)), quiet_mode=True)] "
         "for p in ('cli', 'api_server')}))")
ADDED = {"memory", "delegate_task"}
OLD_TEMPLATE_LIST = ["terminal", "file", "code_execution", "clarify", "todo", "skills", "session_search", "yield"]


def _added_tools_sent(home):
    env = {key: value for key, value in os.environ.items() if not key.startswith(("ORACLE_", "HERMES_"))}
    env["HERMES_HOME"] = str(home)
    done = subprocess.run([sys.executable, "-c", PROBE], cwd=REPO, env=env,
                          capture_output=True, text=True, timeout=120, check=True)
    tools = json.loads(done.stdout.strip().splitlines()[-1])
    assert all("terminal" in names for names in tools.values())
    return {platform: ADDED & set(names) for platform, names in tools.items()}


def _existing_home(proxy, toolsets):
    home = proxy.workspace("T9000001") / ".hermes"
    home.mkdir(parents=True)
    # The other switches are already set, so only the toolset lists can cause a rewrite.
    settings = {"model": {"default": "kept/model"}, "platform_toolsets": toolsets,
                "auxiliary": {"background_review": {"enabled": False}}, "curator": {"enabled": False},
                "onboarding": {"first_contact": "off"}, "terminal": {"env_passthrough": ["MPLBACKEND"]}}
    (home / "config.yaml").write_text(yaml.safe_dump(settings, sort_keys=False), encoding="utf-8")
    return home


def test_new_home_sends_memory_and_delegate_task(tmp_path):
    from test_router import _router

    _, home = _router(tmp_path, "none")._prepare_home("T9000002")
    assert _added_tools_sent(home) == {"cli": ADDED, "api_server": ADDED}


def test_home_with_the_old_template_lists_gains_both_and_keeps_the_rest(tmp_path):
    from test_router import _router

    proxy = _router(tmp_path, "none")
    home = _existing_home(proxy, {"cli": OLD_TEMPLATE_LIST, "api_server": OLD_TEMPLATE_LIST, "slack": ["file"]})
    assert _added_tools_sent(home) == {"cli": set(), "api_server": set()}

    proxy._prepare_home("T9000001")
    assert _added_tools_sent(home) == {"cli": ADDED, "api_server": ADDED}
    settings = yaml.safe_load((home / "config.yaml").read_text(encoding="utf-8"))
    assert settings["model"]["default"] == "kept/model" and settings["platform_toolsets"]["slack"] == ["file"]


@pytest.mark.parametrize(("toolsets", "sent"), [
    ({"cli": ["terminal", "yield"], "api_server": ["terminal", "memory", "yield"]},
     {"cli": set(), "api_server": {"memory"}}),
    ({"cli": ["hermes-cli", "yield"]}, {"cli": ADDED, "api_server": ADDED}),  # the first template: already on
    (None, {"cli": ADDED, "api_server": ADDED}),
], ids=["edited-by-employee", "first-template", "no-lists"])
def test_other_homes_are_left_byte_identical(tmp_path, toolsets, sent):
    from test_router import _router

    proxy = _router(tmp_path, "none")
    home = _existing_home(proxy, toolsets)
    before = (home / "config.yaml").read_bytes()

    proxy._prepare_home("T9000001")
    assert (home / "config.yaml").read_bytes() == before
    assert _added_tools_sent(home) == sent
