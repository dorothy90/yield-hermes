"""The Yield dashboard API (dashboard/plugin_api.py) mounted like Hermes mounts it, over results published by
the real ``results.publish`` and a real ``SessionDB`` per employee."""
import importlib.util
import json
import sqlite3
import uuid
import zlib
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from conftest import PLUGIN_DIR, plugin_module

A, B = "T9000001", "T9000002"


def _api():
    spec = importlib.util.spec_from_file_location("hermes_dashboard_plugin_yield",
                                                  PLUGIN_DIR / "dashboard" / "plugin_api.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(_api().router, prefix="/api/plugins/yield")  # the prefix Hermes adds
    return TestClient(app)


class Employees:
    """Two employee workspaces laid out like the router's, each with its own HERMES_HOME/state.db."""

    def __init__(self, root: Path, monkeypatch):
        self.root, self.monkeypatch = root, monkeypatch
        for employee in (A, B):
            (self.home(employee)).mkdir(parents=True)
            from hermes_state import SessionDB
            SessionDB(db_path=self.home(employee) / "state.db").close()

    def workspace(self, employee):
        return self.root / employee

    def home(self, employee):
        return self.workspace(employee) / ".hermes"

    def act_as(self, employee):
        """What the router gives that employee's dashboard process."""
        self.monkeypatch.setenv("HERMES_HOME", str(self.home(employee)))
        self.monkeypatch.setenv("HERMES_DASHBOARD_FILES_ROOT", str(self.workspace(employee)))

    def session(self, employee, session_id, parent=None):
        from hermes_state import SessionDB
        db = SessionDB(db_path=self.home(employee) / "state.db")
        db.create_session(session_id, "tui", parent_session_id=parent)
        db.close()

    def delete_session(self, employee, session_id):
        with sqlite3.connect(self.home(employee) / "state.db") as db:
            db.execute("DELETE FROM sessions WHERE id = ?", (session_id,))


@pytest.fixture
def employees(tmp_path, monkeypatch):
    return Employees(tmp_path / "SYLDAIX", monkeypatch)


def _matrix_artifact(spool):
    plot = plugin_module("tools.map_matrix_plot")
    groups = [dict(group_id=g, row_value=r, column_value="all", measurement_count=1, wafer_count=1,
                   observation_count=2, fail_count=1) for g, r in [("g1", "A"), ("g2", "B")]]
    cells = [dict(group_id="g1", row=1, col=2, fail_count=1, observation_count=2),
             dict(group_id="g2", row=3, col=4, fail_count=0, observation_count=2)]
    matrix = {"rows": {"source": "map", "field": "lot_id"}, "columns": {"source": "map", "field": "all"}}
    return plot.matrix_artifact(groups, cells, matrix, {"measurement_count": 2}, spool_dir=spool)


def publish(employees, employee, session_id, tmp_path, *, tool="load_wafer_maps", rows=120, packed=True,
            artifacts=None):
    """One result published by the production publisher into ``employee``'s results root."""
    results = plugin_module("results")
    types = plugin_module("tools.types")
    employees.act_as(employee)
    cells = [dict(group_id="g1", row=r % 5, col=r // 5 % 5, fail_count=r % 2, observation_count=2) for r in range(rows)]
    tables = [types.ResultTable(table_id="wafer_map_cells", title="셀", rows=cells, complete=True),
              types.ResultTable(table_id="wafer_map_groups", title="Groups", complete=False, missing_reason="cut",
                                rows=[dict(group_id="g1", label="LOTA")])]
    spool = tmp_path / f"spool-{session_id}-{len(list(tmp_path.glob('spool-*')))}"
    spool.mkdir()
    if artifacts is None:
        artifacts = [_matrix_artifact(spool if packed else None)]
    result = SimpleNamespace(status="partial", summary="done", scope={"lot": "LOTA"}, source_result_ids=[],
                             tables=tables, artifacts=artifacts)
    store = results.LocalResultStore(results.results_root())
    return results.publish(store, session_id=session_id, run_id="r", tool_name=tool, result=result,
                           result_id=uuid.uuid4().hex)


def get(client, path, method="GET", **params):
    return client.request(method, f"/api/plugins/yield{path}", params=params)


# --- publication -----------------------------------------------------------------------------------------

def test_publish_assigns_ordered_ids_and_a_manifest_last(employees, tmp_path):
    employees.session(A, "s1")
    out = publish(employees, A, "s1", tmp_path)
    rid = out["result_id"]
    directory = employees.workspace(A) / "yield_results" / rid
    manifest = json.loads((directory / "artifacts.json").read_text())
    assert manifest["version"] == 1 and not list(directory.glob(".*.tmp"))
    files = manifest["files"]
    # rendered PNG, tool HTML artifacts in order, then table CSVs in table order
    assert [f["ref"]["artifact_id"] for f in files] == [f"{rid}.0{n}" for n in range(1, 5)]
    assert [(f["ref"]["mime"], f["ref"]["kind"]) for f in files] == [
        ("image/png", "wafer-map"), ("text/html", "matrix"), ("text/csv", "file"), ("text/csv", "file")]
    assert files[1]["matrix_panels_path"] == "02.matrix-panels.deflate"
    assert (directory / "02.matrix-panels.deflate").is_file()
    # tool result JSON: refs (maps only), session, classification, per-table CSV ids
    assert [r["artifact_id"] for r in out["artifact_refs"]] == [f"{rid}.01", f"{rid}.02"]
    assert out["session_id"] == "s1" and out["is_wafer_map"] is True
    assert [t["csv_artifact_id"] for t in out["tables"]] == [f"{rid}.03", f"{rid}.04"]
    ref = out["artifact_refs"][0]
    assert ref["href"] == f"/api/plugins/yield/artifacts/{rid}.01?session_id=s1"
    assert ref["markdown"] == f"![Cumulative fail rate]({ref['href']})"
    assert out["artifact_refs"][1]["markdown"] == f"[웨이퍼 누적 맵]({out['artifact_refs'][1]['href']})"


def test_markdown_label_is_escaped_and_single_line():
    results = plugin_module("results")
    file = results.PublicFile("a*b\n[c]", "text/html", "html", Path("x.html"))
    ref = results.artifact_ref("0" * 32, "s 1&x", 7, file)
    assert ref["artifact_id"] == "0" * 32 + ".07"
    assert ref["markdown"] == "[a\\*b \\[c\\]](/api/plugins/yield/artifacts/" + "0" * 32 + ".07?session_id=s+1%26x)"


@pytest.mark.parametrize("tool", ["load_wafer_maps", "render_yield_table"])
def test_a_map_ref_makes_a_wafer_map_whichever_tool_drew_it(tool):
    results = plugin_module("results")
    assert results.is_wafer_map(tool, [{"kind": "html"}, {"kind": "wafer-map"}]) is True
    assert results.is_wafer_map(tool, [{"kind": "matrix"}]) is True
    assert results.is_wafer_map(tool, [{"kind": "html"}, {"kind": "file"}, {"kind": "wads-report"}]) is False


def test_a_report_is_a_wafer_map_only_when_it_has_bin_maps(client, employees, tmp_path):
    def page(title, **kind):
        return dict(title=title, mime="text/html", data="<html></html>", **kind)

    employees.session(A, "s1")
    with_maps, without = (
        publish(employees, A, "s1", tmp_path, tool="render_yield_table", artifacts=artifacts)["result_id"]
        for artifacts in ([page("주별 수율"), page("산점도"), page("BIN CUMMAP", kind="wafer-map")],
                          [page("주별 수율"), page("산점도")]))
    listed = {r["result_id"]: r for r in get(client, "/sessions/s1").json()["results"]}
    kinds = {rid: [ref["kind"] for ref in r["artifact_refs"] if ref["mime"] == "text/html"]
             for rid, r in listed.items()}
    assert kinds == {with_maps: ["html", "html", "wafer-map"], without: ["html", "html"]}
    assert listed[with_maps]["is_wafer_map"] is True and listed[without]["is_wafer_map"] is False


def test_execute_code_outputs_are_not_session_results(client, employees):
    employees.session(A, "s1")
    employees.act_as(A)
    outputs = employees.workspace(A) / "outputs"
    outputs.mkdir()
    (outputs / "x.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    assert get(client, "/sessions/s1").json() == {"session_id": "s1", "results": []}


def test_results_root_follows_the_files_root_not_the_agent_cwd(tmp_path, monkeypatch):
    results = plugin_module("results")
    monkeypatch.setenv("HERMES_DASHBOARD_FILES_ROOT", str(tmp_path / "ws"))
    monkeypatch.setenv("TERMINAL_CWD", str(tmp_path))
    assert results.results_root("task") == tmp_path / "ws" / "yield_results"
    assert results.results_root(None, tmp_path / "runner-cwd") == tmp_path / "ws" / "yield_results"
    monkeypatch.delenv("HERMES_DASHBOARD_FILES_ROOT")
    assert results.results_root(None) == tmp_path / "yield_results"
    assert results.results_root(None, tmp_path / "runner-cwd") == tmp_path / "runner-cwd" / "yield_results"


def test_background_runner_publishes_where_the_api_reads(client, employees, fake_db, tmp_path, monkeypatch, capsys):
    """run_tool.py always fixes a workdir (its cwd); under a dashboard the Files root still wins."""
    maps = plugin_module("tools.load_wafer_maps")
    monkeypatch.setattr(maps, "ORACLE_CALL_TIMEOUT_MS", maps.ORACLE_CALL_TIMEOUT_MS)
    employees.session(A, "s1")
    employees.act_as(A)
    elsewhere = tmp_path / "agent-cd"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    runner = plugin_module("run_tool")
    assert runner.main(["list_tables", "--args", "{}", "--session-id", "s1"]) == 0
    report = dict(line.split(": ", 1) for line in capsys.readouterr().out.splitlines() if ": " in line)
    rid = report["result_id"]
    assert Path(report["result_dir"]) == (employees.workspace(A) / "yield_results" / rid).resolve()
    assert not (elsewhere / "yield_results").exists()
    body = get(client, f"/results/{rid}", session_id="s1").json()
    assert body["result_id"] == rid and body["tool_name"] == "list_tables"
    assert [r["result_id"] for r in get(client, "/sessions/s1").json()["results"]] == [rid]


def test_paged_reads_match_a_full_scan_and_index_once(employees, tmp_path):
    api = _api()
    employees.session(A, "s1")
    rows = 1000
    out = publish(employees, A, "s1", tmp_path, rows=rows)
    rid = out["result_id"]
    jsonl = Path(out["result_dir"]) / "wafer_map_cells.jsonl"
    every = [json.loads(line) for line in jsonl.read_text(encoding="utf-8").splitlines()]
    app = FastAPI()
    app.include_router(api.router, prefix="/api/plugins/yield")
    paged = TestClient(app)
    api.line_marks.cache_clear()
    for offset, limit in [(0, 1), (0, 1000), (255, 2), (256, 1), (511, 300), (999, 50), (1000, 5), (5000, 5)]:
        page = get(paged, f"/results/{rid}", session_id="s1", table_id="wafer_map_cells",
                   offset=offset, limit=limit).json()
        assert page["rows"] == every[offset:offset + limit]
        assert page["truncated"] is (offset > 0 or offset + len(page["rows"]) < rows)
    info = api.line_marks.cache_info()
    assert info.misses == 1 and info.hits == 7  # one index build for the whole table, then seeks


# --- results, tables, listing ------------------------------------------------------------------------------

def test_result_summary_is_stable_across_reloads(client, employees, tmp_path):
    employees.session(A, "s1")
    out = publish(employees, A, "s1", tmp_path)
    first = get(client, f"/results/{out['result_id']}", session_id="s1")
    assert first.status_code == 200
    body = first.json()
    assert body == get(client, f"/results/{out['result_id']}", session_id="s1").json()
    assert body["status"] == "partial" and body["is_wafer_map"] is True and body["tool_name"] == "load_wafer_maps"
    assert [r["artifact_id"] for r in body["artifact_refs"]][:2] == [r["artifact_id"] for r in out["artifact_refs"]]
    assert body["tables"][1]["complete"] is False and body["tables"][1]["missing_reason"] == "cut"
    assert body["tables"][0]["csv_artifact_id"] == out["tables"][0]["csv_artifact_id"]


def test_table_pages(client, employees, tmp_path):
    employees.session(A, "s1")
    rid = publish(employees, A, "s1", tmp_path, rows=120)["result_id"]
    page = get(client, f"/results/{rid}", session_id="s1", table_id="wafer_map_cells", offset=100, limit=50).json()
    assert page["total_rows"] == 120 and len(page["rows"]) == 20 and page["offset"] == 100
    assert page["truncated"] is True and page["columns"][:2] == ["group_id", "row"]
    assert page["rows"][0] == dict(group_id="g1", row=0, col=0, fail_count=0, observation_count=2)
    full = get(client, f"/results/{rid}", session_id="s1", table_id="wafer_map_cells", limit=1000).json()
    assert len(full["rows"]) == 120 and full["truncated"] is False
    beyond = get(client, f"/results/{rid}", session_id="s1", table_id="wafer_map_cells", offset=500).json()
    assert beyond["rows"] == [] and beyond["truncated"] is True
    assert get(client, f"/results/{rid}", session_id="s1", table_id="nope").status_code == 404
    for bad in ({"limit": 0}, {"limit": 1001}, {"offset": -1}, {"limit": "x"}):
        assert get(client, f"/results/{rid}", session_id="s1", table_id="wafer_map_cells", **bad).status_code == 422
    assert get(client, f"/results/{rid}").status_code == 422  # session_id is required


def test_session_listing_includes_the_parent_chain_only(client, employees, tmp_path):
    employees.session(A, "root")
    employees.session(A, "child", parent="root")
    employees.session(A, "other")
    employees.session(A, "empty")
    first = publish(employees, A, "root", tmp_path)["result_id"]
    second = publish(employees, A, "child", tmp_path)["result_id"]
    publish(employees, A, "other", tmp_path)
    listing = get(client, "/sessions/child").json()
    assert listing["session_id"] == "child"
    assert [r["result_id"] for r in listing["results"]] == [first, second]
    assert listing["results"][0]["artifact_refs"][0]["session_id"] == "root"  # hrefs keep the owning session
    assert [r["result_id"] for r in get(client, "/sessions/root").json()["results"]] == [first]
    assert get(client, "/sessions/empty").json() == {"session_id": "empty", "results": []}
    assert get(client, "/sessions/missing").status_code == 404


def test_unpublished_and_legacy_results_are_invisible(client, employees, tmp_path):
    employees.session(A, "s1")
    rid = publish(employees, A, "s1", tmp_path)["result_id"]
    (employees.workspace(A) / "yield_results" / rid / "artifacts.json").unlink()
    assert get(client, f"/results/{rid}", session_id="s1").status_code == 404
    assert get(client, f"/artifacts/{rid}.01", session_id="s1").status_code == 404
    assert get(client, "/sessions/s1").json()["results"] == []


# --- per-wafer tiles ---------------------------------------------------------------------------------------

def publish_dies(employees, employee, session_id, wafers):
    """A raw map result: ``wafers`` is [(lot_id, wf_id)], 2x2 dies each, one failing."""
    results, types = plugin_module("results"), plugin_module("tools.types")
    employees.act_as(employee)
    dies = [dict(measurement_id=f"{lot}-{wf}", lot_id=lot, wf_id=wf, lot_cd="4SS", oper="PT1H", start_tm=None,
                 end_tm="2026-12-01T00:00:00", row=r, col=c, bin="??" if r or c else "AB")
            for lot, wf in wafers for r in range(2) for c in range(2)]
    result = SimpleNamespace(status="success", summary="maps", scope={}, source_result_ids=[], artifacts=[],
                             tables=[types.ResultTable(table_id="wafer_map_dies", title="dies", rows=dies, complete=True)])
    return results.publish(results.LocalResultStore(results.results_root()), session_id=session_id, run_id="r",
                           tool_name="load_wafer_maps", result=result, result_id=uuid.uuid4().hex)


MANY = [("LOTB", wf) for wf in range(25, 0, -1)] + [("LOTA", wf) for wf in range(1, 11)]


def test_wafer_pages_follow_lot_then_wafer_order(client, employees):
    employees.session(A, "s1")
    rid = publish_dies(employees, A, "s1", MANY)["result_id"]
    first = get(client, f"/results/{rid}/wafers", session_id="s1")
    assert first.headers["cache-control"] == "private, no-store"
    assert first.headers["x-content-type-options"] == "nosniff"
    pages = [first.json(), get(client, f"/results/{rid}/wafers", session_id="s1", offset=24, limit=24).json()]
    assert [(p["result_id"], p["session_id"], p["total"], p["offset"], p["limit"]) for p in pages] == [
        (rid, "s1", 35, 0, 24), (rid, "s1", 35, 24, 24)]
    wafers = pages[0]["wafers"] + pages[1]["wafers"]
    assert [(w["lot_id"], w["wf_id"]) for w in wafers] == sorted(MANY)
    assert [w["index"] for w in wafers] == list(range(35))
    assert {(w["die_count"], w["pass_count"]) for w in wafers} == {(4, 3)}
    assert pages[0]["color_mode"] == "pass_fail" and pages[0]["legend"] == pages[1]["legend"]
    beyond = get(client, f"/results/{rid}/wafers", session_id="s1", offset=35)
    assert beyond.status_code == 200 and beyond.json()["wafers"] == [] and beyond.json()["total"] == 35
    for bad in ({"limit": 0}, {"limit": 61}, {"offset": -1}):
        assert get(client, f"/results/{rid}/wafers", session_id="s1", **bad).status_code == 422


def test_a_result_without_the_sidecar_gets_it_on_the_first_request_only(client, employees):
    employees.session(A, "s1")
    out = publish_dies(employees, A, "s1", MANY)
    directory, path = Path(out["result_dir"]), f"/results/{out['result_id']}/wafers"
    expected = get(client, path, session_id="s1").json()
    for name in ("wafer_tiles.json", "wafer_tiles.jsonl"):
        (directory / name).unlink()
    assert get(client, path, session_id="s1").json() == expected
    built = {f.name: f.stat().st_mtime_ns for f in directory.glob("wafer_tiles.*")}
    assert len(built) == 2 and not list(directory.glob(".*.tmp"))
    assert get(client, path, session_id="s1", offset=24).json()["wafers"][0]["index"] == 24
    assert {f.name: f.stat().st_mtime_ns for f in directory.glob("wafer_tiles.*")} == built
    # a cut-off or older sidecar is replaced, not served
    (directory / "wafer_tiles.jsonl").write_bytes(b"{}\n")
    assert get(client, path, session_id="s1").json() == expected
    (directory / "wafer_tiles.json").write_text('{"version": 0}')
    assert get(client, path, session_id="s1").json() == expected


def test_results_without_individual_maps_have_no_wafer_pages(client, employees, tmp_path):
    employees.session(A, "s1")
    cummap = publish(employees, A, "s1", tmp_path)["result_id"]
    table = publish(employees, A, "s1", tmp_path, tool="query_db", artifacts=[])["result_id"]
    gone = publish_dies(employees, A, "s1", MANY[:2])
    for name in ("wafer_tiles.json", "wafer_tiles.jsonl", "wafer_map_dies.jsonl"):
        (Path(gone["result_dir"]) / name).unlink()
    for rid in (cummap, table, gone["result_id"]):
        assert get(client, f"/results/{rid}/wafers", session_id="s1").status_code == 404


def test_a_sidecar_that_cannot_be_written_is_404(client, employees, monkeypatch):
    employees.session(A, "s1")
    out = publish_dies(employees, A, "s1", MANY[:2])
    (Path(out["result_dir"]) / "wafer_tiles.json").unlink()

    def read_only(*_):
        raise PermissionError("read-only")
    monkeypatch.setattr(plugin_module("wafer_tiles"), "_replace", read_only)
    assert get(client, f"/results/{out['result_id']}/wafers", session_id="s1").status_code == 404


def test_wafer_pages_belong_to_their_employee_and_session(client, employees, tmp_path):
    employees.session(A, "sA")
    employees.session(A, "other")
    out = publish_dies(employees, A, "sA", MANY[:2])
    path = f"/results/{out['result_id']}/wafers"
    assert get(client, path, session_id="sA").status_code == 200
    assert get(client, path, session_id="other").status_code == 404
    assert get(client, path, session_id="s").status_code == 404
    assert get(client, path).status_code == 422
    employees.session(B, "sA")
    employees.act_as(B)
    assert get(client, path, session_id="sA").status_code == 404
    employees.act_as(A)
    tiles = Path(out["result_dir"]) / "wafer_tiles.jsonl"
    outside = tmp_path / "outside.jsonl"
    tiles.rename(outside)
    tiles.symlink_to(outside)
    assert get(client, path, session_id="sA").status_code == 404
    tiles.unlink()
    employees.delete_session(A, "sA")
    assert get(client, path, session_id="sA").status_code == 404


# --- artifacts ---------------------------------------------------------------------------------------------

def test_artifact_get_and_head(client, employees, tmp_path):
    employees.session(A, "s1")
    out = publish(employees, A, "s1", tmp_path)
    directory = Path(out["result_dir"])
    png, html = out["artifact_refs"]
    got = get(client, f"/artifacts/{png['artifact_id']}", session_id="s1")
    assert got.status_code == 200 and got.content == (directory / png["filename"]).read_bytes()
    assert got.headers["content-type"] == "image/png"
    assert got.headers["cache-control"] == "private, no-store" and got.headers["x-content-type-options"] == "nosniff"
    assert got.headers["content-disposition"].startswith("inline;")
    head = get(client, f"/artifacts/{png['artifact_id']}", "HEAD", session_id="s1")
    assert head.status_code == 200 and head.content == b""
    assert head.headers["content-length"] == got.headers["content-length"] == str(len(got.content))
    assert head.headers["content-type"] == "image/png"
    page = get(client, f"/artifacts/{html['artifact_id']}", session_id="s1")
    assert page.headers["content-security-policy"].startswith("sandbox allow-scripts;")
    assert "frame-ancestors 'self'" in page.headers["content-security-policy"]
    csv = get(client, f"/artifacts/{out['tables'][0]['csv_artifact_id']}", session_id="s1")
    assert csv.headers["content-type"].startswith("text/csv")
    assert csv.headers["content-disposition"] == (
        "attachment; filename=\"wafer_map_cells.csv\"; filename*=UTF-8''wafer_map_cells.csv")
    assert csv.text.splitlines()[0] == "group_id,row,col,fail_count,observation_count"
    forced = get(client, f"/artifacts/{png['artifact_id']}", session_id="s1", download=1)
    assert forced.headers["content-disposition"].startswith("attachment;")


def test_download_filename_has_an_ascii_fallback_and_utf8_name():
    api = _api()
    value = api._disposition({"filename": "맵 결과.csv", "mime": "text/csv"}, False)
    assert value == "attachment; filename=\"____.csv\"; filename*=UTF-8''%EB%A7%B5%20%EA%B2%B0%EA%B3%BC.csv"


# --- matrix panels -----------------------------------------------------------------------------------------

def test_packed_matrix_slices_decompress_to_coordinates(client, employees, tmp_path):
    employees.session(A, "s1")
    out = publish(employees, A, "s1", tmp_path)
    matrix = out["artifact_refs"][1]
    html = get(client, f"/artifacts/{matrix['artifact_id']}", session_id="s1").text
    payload = json.loads(html.split('id="matrix-data">', 1)[1].split("</script>", 1)[0])
    assert payload["packed"] is True
    size = (Path(out["result_dir"]) / "02.matrix-panels.deflate").stat().st_size
    decoded = []
    for offset, length in [(g["offset"], g["length"]) for g in payload["groups"]]:
        part = get(client, f"/artifacts/{matrix['artifact_id']}/matrix-panels", session_id="s1",
                   offset=offset, length=length)
        assert part.status_code == 200 and part.headers["content-type"] == "application/octet-stream"
        assert part.headers["content-length"] == str(length) and part.headers["cache-control"] == "private, no-store"
        decoded.append(json.loads(zlib.decompress(part.content)))
    assert decoded == [[1, 2, 1, 2], [3, 4, 0, 2]]
    for offset, length in [(0, 0), (-1, 1), (0, size + 1), (size, 1), (0, 1024 * 1024 + 1)]:
        assert get(client, f"/artifacts/{matrix['artifact_id']}/matrix-panels", session_id="s1",
                   offset=offset, length=length).status_code == 416
    png = out["artifact_refs"][0]["artifact_id"]  # no sidecar
    assert get(client, f"/artifacts/{png}/matrix-panels", session_id="s1", offset=0, length=1).status_code == 404


def test_inline_matrix_needs_no_sidecar(client, employees, tmp_path):
    employees.session(A, "s1")
    out = publish(employees, A, "s1", tmp_path, packed=False)
    matrix = out["artifact_refs"][1]
    assert matrix["kind"] == "matrix" and out["is_wafer_map"] is True
    assert '"packed":false' in get(client, f"/artifacts/{matrix['artifact_id']}", session_id="s1").text
    assert get(client, f"/artifacts/{matrix['artifact_id']}/matrix-panels", session_id="s1",
               offset=0, length=1).status_code == 404


# --- ownership ---------------------------------------------------------------------------------------------

def _every_route(rid, aid, matrix, sid):
    return [("GET", f"/results/{rid}", {"session_id": sid}),
            ("GET", f"/results/{rid}", {"session_id": sid, "table_id": "wafer_map_cells"}),
            ("GET", f"/artifacts/{aid}", {"session_id": sid}),
            ("HEAD", f"/artifacts/{aid}", {"session_id": sid}),
            ("GET", f"/artifacts/{matrix}/matrix-panels", {"session_id": sid, "offset": 0, "length": 1}),
            ("GET", f"/sessions/{sid}", {})]


def test_another_employee_gets_404_on_every_route(client, employees, tmp_path):
    employees.session(A, "sA")
    out = publish(employees, A, "sA", tmp_path)
    rid, aid, matrix = out["result_id"], out["artifact_refs"][0]["artifact_id"], out["artifact_refs"][1]["artifact_id"]
    employees.act_as(A)
    assert [get(client, path, method, **q).status_code for method, path, q in _every_route(rid, aid, matrix, "sA")] \
        == [200] * 6
    employees.act_as(B)
    assert [get(client, path, method, **q).status_code for method, path, q in _every_route(rid, aid, matrix, "sA")] \
        == [404] * 6
    employees.session(B, "sA")  # the same session id in B's own store does not reach A's results
    employees.act_as(B)
    statuses = [get(client, path, method, **q).status_code for method, path, q in _every_route(rid, aid, matrix, "sA")]
    assert statuses[:5] == [404] * 5 and get(client, "/sessions/sA").json()["results"] == []


def test_a_result_whose_session_is_only_in_another_store_is_404(client, employees, tmp_path):
    employees.session(B, "sB")
    out = publish(employees, A, "sB", tmp_path)  # in A's root, owned by a session A does not have
    rid, aid, matrix = out["result_id"], out["artifact_refs"][0]["artifact_id"], out["artifact_refs"][1]["artifact_id"]
    employees.act_as(A)
    assert {get(client, path, method, **q).status_code for method, path, q in _every_route(rid, aid, matrix, "sB")} \
        == {404}


def test_wrong_session_deleted_session_and_missing_store_are_404(client, employees, tmp_path):
    employees.session(A, "s1")
    employees.session(A, "s2")
    out = publish(employees, A, "s1", tmp_path)
    rid, aid = out["result_id"], out["artifact_refs"][0]["artifact_id"]
    employees.act_as(A)
    assert get(client, f"/results/{rid}", session_id="s2").status_code == 404
    assert get(client, f"/artifacts/{aid}", session_id="s2").status_code == 404
    assert get(client, f"/results/{rid}", session_id="s").status_code == 404  # no prefix matching
    employees.delete_session(A, "s1")
    assert get(client, f"/results/{rid}", session_id="s1").status_code == 404
    assert get(client, f"/artifacts/{aid}", "HEAD", session_id="s1").status_code == 404
    (employees.home(A) / "state.db").unlink()
    assert get(client, "/sessions/s2").status_code == 404


def test_unreadable_session_store_is_503(client, employees, tmp_path):
    employees.session(A, "s1")
    rid = publish(employees, A, "s1", tmp_path)["result_id"]
    for suffix in ("", "-wal", "-shm"):
        (employees.home(A) / f"state.db{suffix}").unlink(missing_ok=True)
    (employees.home(A) / "state.db").write_bytes(b"not a database" * 100)
    employees.act_as(A)
    assert get(client, f"/results/{rid}", session_id="s1").status_code == 503
    assert get(client, "/sessions/s1").status_code == 503


@pytest.mark.parametrize("path", [
    "/results/..%2F..%2Fetc", "/results/..%2F..%2Fetc/wafers", "/results/abc/wafers", "/artifacts/..%2Fmeta.json", "/artifacts/" + "a" * 32 + ".1",
])
def test_malformed_ids_are_404(client, employees, path):
    employees.session(A, "s1")
    employees.act_as(A)
    assert get(client, path, session_id="s1").status_code == 404


def test_a_results_root_symlinked_outside_the_workspace_is_404(client, employees, tmp_path):
    employees.session(A, "s1")
    employees.session(B, "s1")
    theirs = publish(employees, B, "s1", tmp_path)
    mine = employees.workspace(A) / "yield_results"
    mine.symlink_to(employees.workspace(B) / "yield_results")
    employees.act_as(A)
    aid = theirs["artifact_refs"][0]["artifact_id"]
    assert get(client, f"/results/{theirs['result_id']}", session_id="s1").status_code == 404
    assert get(client, f"/artifacts/{aid}", session_id="s1").status_code == 404
    assert get(client, f"/artifacts/{aid}", "HEAD", session_id="s1").status_code == 404
    assert get(client, "/sessions/s1").status_code == 404
    # a yield_results link that stays inside the workspace is still that employee's own root
    mine.unlink()
    (employees.workspace(A) / "kept").mkdir()
    mine.symlink_to(employees.workspace(A) / "kept")
    own = publish(employees, A, "s1", tmp_path)
    assert get(client, f"/results/{own['result_id']}", session_id="s1").status_code == 200


def test_symlink_escapes_are_404(client, employees, tmp_path):
    employees.session(A, "s1")
    employees.session(B, "s1")
    mine = publish(employees, A, "s1", tmp_path)
    theirs = publish(employees, B, "s1", tmp_path)
    root_a = employees.workspace(A) / "yield_results"
    # a result directory that is a symlink to another employee's result
    (root_a / theirs["result_id"]).symlink_to(employees.workspace(B) / "yield_results" / theirs["result_id"])
    # an artifact file replaced by a symlink to a file outside the result
    secret = tmp_path / "secret.txt"
    secret.write_text("secret")
    png = Path(mine["result_dir"]) / mine["artifact_refs"][0]["filename"]
    png.unlink()
    png.symlink_to(secret)
    employees.act_as(A)
    assert get(client, f"/results/{theirs['result_id']}", session_id="s1").status_code == 404
    assert get(client, f"/artifacts/{theirs['artifact_refs'][0]['artifact_id']}", session_id="s1").status_code == 404
    assert get(client, f"/artifacts/{mine['artifact_refs'][0]['artifact_id']}", session_id="s1").status_code == 404
    assert [r["result_id"] for r in get(client, "/sessions/s1").json()["results"]] == [mine["result_id"]]


# --- products ----------------------------------------------------------------------------------------------

def test_products(client, monkeypatch):
    data = plugin_module("tools.yield_report_data")
    monkeypatch.setattr(data, "fetch_product_codes", lambda: [" 4SS", "5TT", "4SS ", None, "  "])
    assert client.get("/api/plugins/yield/products").json() == {"products": ["4SS", "5TT"]}
    monkeypatch.setattr(data, "fetch_product_codes", list)
    assert client.get("/api/plugins/yield/products").json() == {"products": []}

    def down():
        raise RuntimeError("DPY-6005: cannot connect")
    monkeypatch.setattr(data, "fetch_product_codes", down)
    failed = client.get("/api/plugins/yield/products")
    assert failed.status_code == 503 and failed.json() == {"detail": "Product catalog unavailable"}


def test_manifest_declares_the_api_and_keeps_the_chat_override():
    manifest = json.loads((PLUGIN_DIR / "dashboard" / "manifest.json").read_text())
    assert manifest["api"] == "plugin_api.py" and manifest["tab"]["override"] == "/chat"
    assert (PLUGIN_DIR / "dashboard" / manifest["api"]).is_file()
