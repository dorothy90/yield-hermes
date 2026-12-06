"""Hermes' post-turn review fork and curator stay off in every employee home the router prepares."""
import os
import subprocess
import sys

import yaml

from conftest import REPO

PROBE = ("from agent.background_review import load_background_review_settings\n"
         "from agent import curator\n"
         "print(load_background_review_settings()[0], curator.is_enabled())")


def _hermes_reads(home):
    env = {key: value for key, value in os.environ.items() if not key.startswith(("ORACLE_", "HERMES_"))}
    env["HERMES_HOME"] = str(home)
    done = subprocess.run([sys.executable, "-c", PROBE], cwd=REPO, env=env,
                          capture_output=True, text=True, timeout=120, check=True)
    return done.stdout.split()[-2:]


def test_existing_and_new_homes_get_automatic_learning_switched_off(tmp_path):
    from test_router import _router

    proxy = _router(tmp_path, "none")
    old = proxy.workspace("T9000001") / ".hermes"
    old.mkdir(parents=True)
    (old / "config.yaml").write_text("model:\n  default: kept/model\nauxiliary:\ncurator:\n", encoding="utf-8")
    assert _hermes_reads(old) == ["True", "True"]

    for employee in ("T9000001", "T9000002"):
        _, home = proxy._prepare_home(employee)
        assert _hermes_reads(home) == ["False", "False"]
    assert yaml.safe_load((old / "config.yaml").read_text(encoding="utf-8"))["model"]["default"] == "kept/model"
