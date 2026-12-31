"""Behaviour of the Yield plugin's registered handlers against a fake Oracle (no DB, no secrets)."""
import asyncio
import json
import os
import sys
from pathlib import Path

import pytest

from conftest import plugin_module

TOOLS = {"query_db", "list_tables", "load_wafer_maps", "render_yield_table", "query_lot_history", "get_wads_reports",
         "get_latest_measurement"}
WAFER_ITEM_TOOLS = {"kanban_create", "kanban_comment", "kanban_list"}


class RecordingContext:
    """Records what register(ctx) asks of Hermes' PluginContext."""

    def __init__(self):
        self.tools, self.hooks, self.sections, self.skills = {}, {}, {}, {}

    def register_tool(self, name, toolset, schema, handler, **kwargs):
        self.tools[name] = dict(toolset=toolset, schema=schema, handler=handler, **kwargs)

    def has_capability(self, capability):
        return capability == "tools.override"

    def register_hook(self, name, callback):
        self.hooks[name] = callback

    def register_system_prompt_section(self, id, content, **_):
        self.sections[id] = content

    def register_skill(self, name, path, description=""):
        self.skills[name] = dict(path=path, description=description)


@pytest.fixture
def registered(fake_db):
    ctx = RecordingContext()
    fake_db.register(ctx)
    return ctx


def call(ctx, name, session_id="s1", **args):
    entry = ctx.tools[name]
    return json.loads(asyncio.run(entry["handler"](args, task_id=None, session_id=session_id)))


def test_register_uses_original_plugin_surface(registered):
    assert set(registered.tools) == TOOLS | WAFER_ITEM_TOOLS
    for name in TOOLS:
        entry = registered.tools[name]
        assert entry["toolset"] == "yield" and entry["is_async"] is True
        assert entry["schema"]["name"] == name and entry["schema"]["parameters"]["type"] == "object"
    assert set(registered.hooks) == {"pre_llm_call", "pre_tool_call", "transform_tool_result", "transform_llm_output",
                                     "on_session_end"}
    # Hermes caps each system-prompt section at 4,000 chars and all sections at 8,000.
    assert all(len(text) <= 4000 for text in registered.sections.values())
    assert sum(map(len, registered.sections.values())) <= 8000
    assert "skill_manage로만 제안한다" in registered.sections["yield.behavior"]


def test_turn_context_stays_small(registered):
    """The context is stored with every user message and replayed on later turns, so its size adds up per turn."""
    context = registered.hooks["pre_llm_call"](session_id="s1", turn_id="t1")["context"]
    notes, _, _ = context.partition("## Current turn time")
    assert "수율 업무 지식" in notes and notes != context
    assert len(notes.strip()) <= 3000
    assert len(context) <= 3700


def test_turn_context_keeps_the_glossary_and_names_every_skill(registered):
    context = registered.hooks["pre_llm_call"](session_id="s1", turn_id="t1")["context"]
    for rule in ("팹아웃 자재", "fabout", "[D-1 07:00, D 07:00)", "12/26 07:00~12/27 07:00",
                 "검사(PROCESS)를 제한하거나 되묻지 않고"):
        assert rule in context
    assert registered.skills and all(f"yield:{name}" in context for name in registered.skills)


def test_every_skill_folder_is_registered_with_its_full_description(registered):
    from agent.skill_utils import parse_frontmatter

    from conftest import PLUGIN_DIR

    assert set(registered.skills) == {path.parent.name for path in (PLUGIN_DIR / "skills").glob("*/SKILL.md")}
    for name, skill in registered.skills.items():
        frontmatter, body = parse_frontmatter(skill["path"].read_text(encoding="utf-8"))
        assert frontmatter["name"] == name and body.strip()
        assert skill["description"] == frontmatter["description"] != ""


def test_list_tables(registered, workdir):
    out = call(registered, "list_tables")
    assert out["status"] == "success" and out["tool_name"] == "list_tables"
    names = {row["TABLE_NAME"] for row in out["tables"][0]["preview_rows"]}
    assert {"PRODUCTS", "DF_BIN_JSON", "DF_FDC_ALARM"} <= names
    columns = call(registered, "list_tables", table="products")["tables"][0]["preview_rows"]
    assert [row["COLUMN_NAME"] for row in columns] == ["LOT_CD", "NAME", "QTY"]


def test_query_db_writes_full_csv_in_session_dir(registered, workdir):
    out = call(registered, "query_db", table="products", filters=[{"column": "lot_cd", "op": "eq", "value": "5TT"}])
    assert out["status"] == "success" and out["summary"] == "결과 1건"
    table = out["tables"][0]
    assert table["total_rows"] == 1 and table["preview_rows"] == [{"LOT_CD": "5TT", "NAME": "beta", "QTY": 7}]
    csv_path = Path(table["csv_path"])
    assert csv_path.is_relative_to(workdir / "yield_results")
    assert csv_path.read_text(encoding="utf-8").splitlines() == ["LOT_CD,NAME,QTY", "5TT,beta,7"]


def test_lot_history_then_wafer_maps_by_result_id(registered, workdir):
    history = call(registered, "query_lot_history", lot_ids=["LOTA", "LOTB"],
                   categories=["fdc_alarm", "trouble_lot"])
    assert history["status"] == "success"
    summary = next(t for t in history["tables"] if t["table_id"] == "lot_summary")
    assert summary["preview_rows"] == [{"lot_id": "LOTA", "fdc_alarm": 1, "trouble_lot": 0},
                                       {"lot_id": "LOTB", "fdc_alarm": 0, "trouble_lot": 1}]

    maps = call(registered, "load_wafer_maps", lot_result_id=history["result_id"], oper="PT1H TEST")
    assert maps["status"] == "success", maps
    assert maps["source_result_ids"] == [history["result_id"]]
    dies = next(t for t in maps["tables"] if t["table_id"] == "wafer_map_dies")
    assert dies["total_rows"] == 75  # 3 wafers x 25 dies
    pngs = [ref for ref in maps["artifact_refs"] if ref["mime"] == "image/png"]
    assert [ref["title"] for ref in pngs] == ["PT1H · wafer bin maps (red = fail)"]
    assert pngs[0]["artifact_id"] == f"{maps['result_id']}.01" and pngs[0]["kind"] == "wafer-map"
    png = Path(maps["result_dir"]) / pngs[0]["filename"]
    assert png.is_relative_to(workdir) and png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    assert pngs[0]["markdown"] == f"![{pngs[0]['title']}]({pngs[0]['href']})"
    assert maps["is_wafer_map"] is True and maps["session_id"] == "s1"
    html = [ref for ref in maps["artifact_refs"] if ref["mime"] == "text/html"]
    assert len(html) == 1
    page = (Path(maps["result_dir"]) / html[0]["filename"]).read_text(encoding="utf-8")
    assert page.lstrip().startswith("<html")
    assert [m.split('"')[0] for m in page.split('"text":"LOT')[1:]] == ["A \\u002f WF 1", "A \\u002f WF 2",
                                                                       "B \\u002f WF 1"]
    manifest = next(t for t in maps["tables"] if t["table_id"] == "wafer_map_manifest")
    assert [(row["group_id"], row["member_count"]) for row in manifest["preview_rows"]] == [("all", 3)]


def test_result_ids_do_not_cross_sessions(registered, workdir):
    history = call(registered, "query_lot_history", lot_ids=["LOTA"], categories=["fdc_alarm"])
    other = call(registered, "load_wafer_maps", session_id="s2", lot_result_id=history["result_id"])
    assert other["status"] == "error" and other["error_type"] == "PermissionError"


def _report_data():
    from_data = plugin_module("tools.yield_report_data").PeriodReportData
    weeks = ["2026-46", "2026-47"]
    lots = {"L1": 0.9, "L2": 0.8, "L3": 0.7}
    population = [dict(lot_id=lot, wafer_count=2, pt1h_mean=score, pt1h_value_count=2) for lot, score in lots.items()]
    stats, members = [], []
    for i, (lot, score) in enumerate(lots.items()):
        for grain, bucket in [("all", ""), ("week", weeks[i % 2])]:
            stats.append(dict(grain=grain, bucket=bucket, lot_id=lot, process="PT1H TEST", param="PT1H",
                              value_sum=score * 2, value_count=2))
            members += [dict(grain=grain, bucket=bucket, lot_id=lot, gorupkey=f"{lot}.{wf}", wf_id=str(wf))
                        for wf in range(2)]
    counts = [dict(week=w, lot_count=1 + (w == weeks[0]), wafer_count=2 + 2 * (w == weeks[0]),
                   has_yield_data=True, has_gms=True) for w in weeks]
    yields = [dict(grain="week", bucket=w, week=w, process="PT1H TEST", param="PT1H", value=0.8) for w in weeks]
    return from_data(lot_cd="4SS", window=dict(start="2026-11-09", end="2026-11-22", weeks=weeks,
                                               base_date="2026-11-22", selection="closed date range"),
                     metadata=[("PT1H", "PT1H", 1, "B", "o")], yield_long=yields, counts={"week": counts},
                     period_lot_count=3, period_wafer_count=6,
                     gms={"week": [dict(week=w, period_date=w.replace("-", ""), fab=90, prb=80, cum0=70) for w in weeks]},
                     lot_population=population, lot_parameter_stats=stats, lot_wafer_members=members,
                     wafer_parameter_stats=None)


def test_render_yield_table_html_and_scope_reuse(registered, workdir, monkeypatch):
    table_artifact = plugin_module("tools.table_artifact")
    monkeypatch.setattr(table_artifact, "fetch_period_report", lambda *_: _report_data())
    report = call(registered, "render_yield_table", lot_cd="4SS", period={"kind": "recent", "weeks": 2})
    assert report["status"] in {"success", "partial"}, report
    assert report["artifact_refs"][0]["kind"] == "html" and report["is_wafer_map"] is False
    html = Path(report["result_dir"]) / report["artifact_refs"][0]["filename"]
    assert html.is_relative_to(workdir) and "<table" in html.read_text(encoding="utf-8")
    scope_id = report["scope"]["report_scope_id"]
    assert scope_id.startswith("yield-report:")

    grouped = call(registered, "render_yield_table", report_scope_id=scope_id, layout="group", grouping={
        "membership": {"kind": "inline", "groups": [{"group_id": "hi", "lot_ids": ["L1"]},
                                                    {"group_id": "lo", "lot_ids": ["L2", "L3"]}]}})
    assert grouped["status"] in {"success", "partial"}, grouped
    membership = next(t for t in grouped["tables"] if t["table_id"] == "group_membership")
    assert membership["total_rows"] == 3


def test_errors_come_back_as_tool_results(registered, workdir):
    out = call(registered, "query_db", table="nope")
    assert out == {"status": "error", "error_type": "ValueError", "error": "Unknown table: nope"}


def test_workdir_falls_back_to_process_cwd(registered, tmp_path, monkeypatch):
    monkeypatch.delenv("TERMINAL_CWD", raising=False)
    monkeypatch.chdir(tmp_path)
    out = call(registered, "list_tables")
    assert Path(out["result_dir"]).parent == (tmp_path / "yield_results").resolve()


def test_oracle_env_file_only_adds_missing_oracle_keys(tmp_path):
    oracle = plugin_module("oracle")
    env_file = tmp_path / "oracle-test.env"
    env_file.write_text("ORACLE_USER=file_user\nORACLE_DSN=file_dsn\nOPENROUTER_API_KEY=not_for_oracle\n"
                        "ORACLE_CALL_TIMEOUT_MS=1234\n", encoding="utf-8")
    before = dict(os.environ)
    settings = oracle.oracle_settings({"YIELD_ORACLE_ENV_FILE": str(env_file), "ORACLE_USER": "env_user",
                                       "HOME": "/x"})
    assert settings == {"ORACLE_USER": "env_user", "ORACLE_DSN": "file_dsn", "ORACLE_CALL_TIMEOUT_MS": "1234"}
    assert dict(os.environ) == before


def test_missing_oracle_settings_name_keys_not_values(monkeypatch):
    oracle = plugin_module("oracle")
    monkeypatch.setattr(oracle, "_pool", None)
    monkeypatch.setattr(oracle, "oracle_settings", lambda: {"ORACLE_USER": "secret-user-value"})
    with pytest.raises(RuntimeError) as error:
        oracle.get_oracle_connection()
    assert "ORACLE_PASSWORD, ORACLE_DSN" in str(error.value)
    assert "secret-user-value" not in str(error.value)


def test_original_loader_enables_plugin_and_sends_tools_to_model(tmp_path):
    """E2E: a temp HERMES_HOME from the template + plugin symlink, read by the unmodified Hermes loader."""
    import shutil
    import subprocess

    from conftest import PLUGIN_DIR, REPO

    home = tmp_path / "home"
    (home / "plugins").mkdir(parents=True)
    shutil.copy(REPO / "yield_addons" / "config.yaml.template", home / "config.yaml")
    (home / "plugins" / "yield").symlink_to(PLUGIN_DIR)
    env = {key: value for key, value in os.environ.items() if not key.startswith(("ORACLE_", "HERMES_"))}
    env["HERMES_HOME"] = str(home)
    done = subprocess.run([sys.executable, "yield_addons/check_discovery.py"], cwd=REPO, env=env,
                          capture_output=True, text=True, timeout=300, check=False)
    assert done.returncode == 0, done.stderr[-2000:]
    report = json.loads(done.stdout[done.stdout.index("{"):])
    assert report["plugin"]["enabled"] is True and report["plugin"]["error"] is None
    assert report["plugin"]["source"] == "user"
    assert set(report["yield_toolset_tools"]) == TOOLS | WAFER_ITEM_TOOLS
    assert set(report["yield_tools_sent_to_model"]) == TOOLS | WAFER_ITEM_TOOLS
    assert report["system_prompt_sections"] == ["yield.background", "yield.behavior", "yield.files"]
    skills = ["yield:lot-history-legend", "yield:prb-yield-data", "yield:wads-reports"]
    assert report["plugin_skills"] == skills
    assert [line.split(": ")[0] for line in report["skills_index"]] == [f"- {name}" for name in skills]
    assert all(line.endswith("전에 읽는다.") for line in report["skills_index"])  # not cut at 60 characters
