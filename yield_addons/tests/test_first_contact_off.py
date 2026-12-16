"""Y-Agent homes get no Hermes first-message intro or profile offer, new homes and existing ones alike."""
import os
import subprocess
import sys

from conftest import REPO

PROBE = ("from agent.onboarding import first_contact_turn_note\n"
         "from hermes_cli.config import load_config\n"
         "from hermes_constants import get_hermes_home\n"
         "print(repr(first_contact_turn_note(load_config(), get_hermes_home() / 'config.yaml', "
         "session_history_empty=True, install_has_prior_sessions=False)))")


def _first_message_note(home):
    env = {key: value for key, value in os.environ.items() if not key.startswith(("ORACLE_", "HERMES_"))}
    env["HERMES_HOME"] = str(home)
    done = subprocess.run([sys.executable, "-c", PROBE], cwd=REPO, env=env,
                          capture_output=True, text=True, timeout=120, check=True)
    return done.stdout.strip().splitlines()[-1]


def test_existing_and_new_homes_send_no_first_contact_note(tmp_path):
    from test_router import _router

    proxy = _router(tmp_path, "none")
    old = proxy.workspace("T9000001") / ".hermes"
    old.mkdir(parents=True)
    (old / "config.yaml").write_text("model:\n  default: kept/model\n", encoding="utf-8")
    assert "first message ever" in _first_message_note(old)

    for employee in ("T9000001", "T9000002"):
        _, home = proxy._prepare_home(employee)
        assert _first_message_note(home) == "None"
