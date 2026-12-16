"""get_wads_reports: WADS report originals shown as sanitized, script-free HTML artifacts (fake Oracle, no secrets)."""
import json
import sqlite3
from pathlib import Path

import pytest

from conftest import plugin_module
from test_plugin_api import A, client, employees, get, publish
from test_yield_plugin import call, registered

PNG = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
HOSTILE = (
    "<html><body><h2>WADS IGATE(P)</h2><script>alert('x')</script>"
    "<img src=\"x\" onerror=\"alert(1)\"><img src=\"https://evil.example/t.png\" alt=\"external\">"
    f"<img src=\"{PNG}\" alt=\"trend\" onload=\"alert(2)\">"
    "<table><tr><th>LOT_ID</th></tr><tr><td onclick=\"alert(3)\">4SSABCD</td></tr></table>"
    "<a href=\"javascript:alert(4)\">link text</a><iframe src=\"https://evil.example\"><p>inner</p></iframe>"
    "<style>body{background:url(https://evil.example/b.png)}</style><style>td{color:red}</style>"
    "<p style=\"background:url(https://evil.example/c.png)\">styled</p><svg><script>alert(5)</script></svg>"
    "<p>SECRET_BODY_MARKER</p></body></html>")


@pytest.fixture
def wads(fake_db, tmp_path):
    """DF_WADS_REPORT in the fake Oracle: 12 IGATE(P) reports a day apart plus one other parameter."""
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.execute("CREATE TABLE DF_WADS_REPORT (LOTCD, CATEGORY, PARAMETER, END_TM, HTML)")
        rows = [("4SS", "PT1H_TEST", "IGATE(P)", f"2026-11-{day:02d} 10:00:00",
                 HOSTILE.replace("WADS IGATE(P)", f"WADS IGATE(P) day {day}")) for day in range(1, 13)]
        rows.append(("4SS", "PT1H_TEST", "GATE_OX(G)", "2026-11-05 09:00:00", "<html><body><p>gate</p></body></html>"))
        rows.append(("4SA", "PT1H_TEST", "IGATE(P)", "2026-11-05 09:00:00", "<html><body><p>other lot</p></body></html>"))
        db.executemany("INSERT INTO DF_WADS_REPORT VALUES (?, ?, ?, ?, ?)", rows)
    return fake_db


PERIOD = dict(start_time="2026-11-01T00:00:00", end_time="2026-12-01T00:00:00")


def artifact_texts(out):
    directory = Path(out["result_dir"])
    return [(directory / ref["filename"]).read_text(encoding="utf-8") for ref in out["artifact_refs"]]


@pytest.mark.parametrize("args", [
    dict(start_time="2026-11-01T00:00:00", end_time="2026-12-01T00:00:00"),      # no lot_cd
    dict(lot_cd="4SS", start_time="2026-11-01T00:00:00"),                        # no end_time
    dict(lot_cd="4SS", start_time="2026-12-01T00:00:00", end_time="2026-11-01T00:00:00"),
    dict(lot_cd="4SS", max_reports=11, **PERIOD),
    dict(lot_cd="4SS", max_reports=0, **PERIOD),
    dict(lot_cd="4SS", html=True, **PERIOD),
])
def test_invalid_input_is_refused(registered, wads, workdir, args):
    out = call(registered, "get_wads_reports", **args)
    assert out["status"] == "error" and out["error_type"] == "ValidationError"


def test_newest_reports_up_to_the_cap_with_n_of_m(registered, wads, workdir):
    out = call(registered, "get_wads_reports", lot_cd="4SS", parameters=["IGATE(P)"], **PERIOD)
    assert out["summary"].startswith("WADS 리포트 12건 중 5건 표시")
    table = out["tables"][0]
    assert table["table_id"] == "wads_reports" and table["total_rows"] == 12
    shown = [row for row in table["preview_rows"] if row["displayed"]]
    assert [row["end_tm"][:10] for row in shown] == [f"2026-11-{day:02d}" for day in (12, 11, 10, 9, 8)]
    assert [ref["title"][:24] for ref in out["artifact_refs"]] == ["WADS 4SS IGATE(P) 2026-1"] * 5
    assert [f"day {day}<" in text for text, day in zip(artifact_texts(out), (12, 11, 10, 9, 8))] == [True] * 5

    out = call(registered, "get_wads_reports", lot_cd="4SS", max_reports=10, **PERIOD)
    assert out["summary"].startswith("WADS 리포트 13건 중 10건 표시") and len(out["artifact_refs"]) == 10


def test_parameters_and_period_match_exactly(registered, wads, workdir):
    assert call(registered, "get_wads_reports", lot_cd="4SS", parameters=["IGATE"], **PERIOD)["status"] == "empty"
    out = call(registered, "get_wads_reports", lot_cd="4SS", parameters=["GATE_OX(G)"],
               start_time="2026-11-05T09:00:00", end_time="2026-11-05T09:00:01")
    assert out["summary"].startswith("WADS 리포트 1건 중 1건") and "<p>gate</p>" in artifact_texts(out)[0]
    # end_time is exclusive.
    assert call(registered, "get_wads_reports", lot_cd="4SS", parameters=["GATE_OX(G)"],
                start_time="2026-11-05T00:00:00", end_time="2026-11-05T09:00:00")["status"] == "empty"


def test_model_gets_report_text_but_no_markup_images_or_script(registered, wads, workdir):
    out = call(registered, "get_wads_reports", lot_cd="4SS", max_reports=1, **PERIOD)
    text = out["tables"][0]["preview_rows"][0]["text"]
    assert text.splitlines()[0] == "WADS IGATE(P) day 12"
    assert "LOT_ID" in text and "4SSABCD" in text and "SECRET_BODY_MARKER" in text and "[그림: trend]" in text
    model = json.dumps(out, ensure_ascii=False)
    for banned in ("base64", "iVBORw0KGgo", "alert(", "<script", "<table", "<td", "inner", "color:red", "evil.example"):
        assert banned not in model, banned
    csv = Path(out["tables"][0]["csv_path"]).read_text(encoding="utf-8")
    assert "base64" not in csv and "<td" not in csv
    assert all(row["text"] == "" for row in out["tables"][0]["preview_rows"] if not row["displayed"])


def test_report_text_keeps_table_rows_and_numbers():
    text = plugin_module("tools.wads_html").report_text(plugin_module("tools.wads_html").sanitize_report_html(
        "<html><body><style>td{color:red}</style><h3>2. Wafer list</h3>"
        "<table><tr><th>#</th><th>LOT_ID</th><th>fail rate (%)</th></tr><tr><td>1</td><td>4SSTQXD</td><td>1.77</td></tr></table>"
        f"<figure><img alt=\"bad map 1\" src=\"{PNG}\"><figcaption>#1 4SSTQXD.22 IGATE(P) 50/2821 chip</figcaption></figure>"
        "<script>document.write('INJECTED')</script></body></html>"))
    assert text.splitlines() == ["2. Wafer list", "# | LOT_ID | fail rate (%)", "1 | 4SSTQXD | 1.77",
                                 "[그림: bad map 1]", "#1 4SSTQXD.22 IGATE(P) 50/2821 chip"]


def test_text_is_capped_per_report_and_per_call(registered, fake_db, tmp_path, workdir):
    module = plugin_module("tools.wads_reports")
    long_html = "<html><body>" + "".join(f"<p>{i:05d} " + "x" * 94 + "</p>" for i in range(60)) + "</body></html>"
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.execute("CREATE TABLE DF_WADS_REPORT (LOTCD, CATEGORY, PARAMETER, END_TM, HTML)")
        db.executemany("INSERT INTO DF_WADS_REPORT VALUES (?, ?, ?, ?, ?)",
                       [("4SC", "PT1H_TEST", f"P{day}", f"2026-11-{day:02d} 10:00:00", long_html) for day in range(1, 11)])
    out = call(registered, "get_wads_reports", lot_cd="4SC", max_reports=10, **PERIOD)
    texts = [row["text"] for row in out["tables"][0]["preview_rows"]]
    full = len(module.report_text(module.sanitize_report_html(long_html)))
    assert full > module.TEXT_CHARS
    kept = module.TOTAL_TEXT_CHARS // module.TEXT_CHARS
    assert all(t.endswith(f"…[잘림: 전체 {full}자 중 앞 {module.TEXT_CHARS}자]") for t in texts[:kept])
    assert all(t.startswith("[생략: 호출당 텍스트 상한") for t in texts[kept:]) and len(texts[kept:]) == 10 - kept
    assert len(out["artifact_refs"]) == 10


def test_sanitized_artifact_keeps_data_images_and_drops_active_content(registered, wads, workdir):
    text = artifact_texts(call(registered, "get_wads_reports", lot_cd="4SS", max_reports=1, **PERIOD))[0]
    lowered = text.lower()
    for banned in ("<script", "alert(", "onerror", "onload", "onclick", "evil.example", "javascript:", "<iframe",
                   "<svg", "href=", "url("):
        assert banned not in lowered, banned
    assert f'<img src="{PNG}" alt="trend">' in text
    assert "<td>4SSABCD</td>" in text and "link text" in text and "<style>td{color:red}</style>" in text
    assert "<p>styled</p>" in text and "inner" not in text


def test_sanitizer_passes_a_real_report_shape_through():
    sanitize = plugin_module("tools.wads_html").sanitize_report_html
    report = (f"<html><body><style>.maps{{display:flex}}</style><h2>WADS 4SS</h2><figure><img alt=\"m\" src=\"{PNG}\">"
              "<figcaption>#1 &lt;LOT&gt;</figcaption></figure><table border=\"1\"><tr><td colspan=\"2\">1.5</td></tr>"
              "</table></body></html>")
    assert sanitize(report) == '<!DOCTYPE html><meta charset="utf-8">' + report


def test_wads_artifact_is_served_script_free_and_other_html_keeps_its_csp(client, employees, registered, wads,
                                                                           tmp_path):
    employees.session(A, "s1")
    employees.act_as(A)
    out = call(registered, "get_wads_reports", lot_cd="4SS", max_reports=1, **PERIOD)
    ref = out["artifact_refs"][0]
    assert ref["kind"] == "wads-report" and ref["mime"] == "text/html"
    for method in ("GET", "HEAD"):
        page = get(client, f"/artifacts/{ref['artifact_id']}", method, session_id="s1")
        assert page.status_code == 200 and page.headers["content-type"].startswith("text/html")
        policy = [part.strip() for part in page.headers["content-security-policy"].split(";")]
        assert policy[0] == "sandbox" and "default-src 'none'" in policy and "img-src data:" in policy
        assert not any("script" in part for part in policy)
    other = publish(employees, A, "s1", tmp_path)["artifact_refs"][1]
    page = get(client, f"/artifacts/{other['artifact_id']}", session_id="s1")
    assert page.headers["content-security-policy"].startswith("sandbox allow-scripts;")


def test_head_styles_and_void_embeds_do_not_swallow_the_report():
    sanitize = plugin_module("tools.wads_html").sanitize_report_html
    text = sanitize("<html><head><title>t</title><style>td{color:red}</style></head><body>"
                    "<embed src=\"https://evil.example/x\"><p>after embed</p><frame><p>after frame</p></body></html>")
    assert "<style>td{color:red}</style>" in text and "<p>after embed</p>" in text and "<p>after frame</p>" in text
    assert "evil.example" not in text and ">t<" not in text


def test_empty_original_is_listed_but_not_counted_as_shown(registered, wads, tmp_path, workdir):
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.executemany("INSERT INTO DF_WADS_REPORT VALUES (?, ?, ?, ?, ?)", [
            ("4SB", "PT1H_TEST", "IGATE(P)", "2026-11-03 10:00:00", None),
            ("4SB", "PT1H_TEST", "IGATE(P)", "2026-11-02 10:00:00", "<html><body><script>x()</script></body></html>"),
            ("4SB", "PT1H_TEST", "IGATE(P)", "2026-11-01 10:00:00", "<html><body><p>ok</p></body></html>")])
    out = call(registered, "get_wads_reports", lot_cd="4SB", **PERIOD)
    assert out["summary"].startswith("WADS 리포트 3건 중 1건 표시") and len(out["artifact_refs"]) == 1
    rows = out["tables"][0]["preview_rows"]
    assert [row["displayed"] for row in rows] == [False, False, True] and rows[0]["note"] and rows[1]["note"]


@pytest.mark.parametrize("suffix", ["Z", "+00:00", "-05:00"])
def test_offset_other_than_kst_is_refused_with_the_wall_time_to_resend(registered, wads, workdir, suffix):
    out = call(registered, "get_wads_reports", lot_cd="4SS", parameters=["GATE_OX(G)"],
               start_time="2026-11-05T09:00:00" + suffix, end_time="2026-11-05T09:00:01" + suffix)
    assert out["status"] == "error" and out["error_type"] == "ValidationError"
    assert "without an offset" in out["error"] and "'2026-11-05T09:00:00'" in out["error"]


@pytest.mark.parametrize("suffix", ["", "+09:00"])
def test_kst_wall_time_with_or_without_plus_nine_reads_the_same_report(registered, wads, workdir, suffix):
    out = call(registered, "get_wads_reports", lot_cd="4SS", parameters=["GATE_OX(G)"],
               start_time="2026-11-05T09:00:00" + suffix, end_time="2026-11-05T09:00:01" + suffix)
    assert out["summary"].startswith("WADS 리포트 1건 중 1건")
    assert out["scope"]["get_wads_reports"]["start_time"] == "2026-11-05 09:00:00"
