"""Wafer bin maps (HTML and PNG) color each die by the DF_BIN_SYMBOL_CD_REGEXP fail its left+right code is listed under."""
import json
import sqlite3
from pathlib import Path

from test_yield_plugin import call, registered  # registered is a fixture

GROUPS = [{"label": "A", "lot_id": "LOTA", "wf_ids": [1, 2]}]  # fake maps: 3 fail dies, all coded 'AB'


def _fail_table(tmp_path, rows):
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.execute("CREATE TABLE DF_BIN_SYMBOL_CD_REGEXP (fab, lot_cd, oper_desc, prmt_nm, prmt_seq, prb_prmt_sym_cd)")
        db.executemany("INSERT INTO DF_BIN_SYMBOL_CD_REGEXP VALUES (?, ?, ?, ?, ?, ?)", rows)


def _maps(registered):
    result = call(registered, "load_wafer_maps", oper="PT1H TEST", wafer_groups=GROUPS)
    assert result["status"] == "success", result
    html = next(ref for ref in result["artifact_refs"] if ref["mime"] == "text/html")
    png = next(ref for ref in result["artifact_refs"] if ref["mime"] == "image/png")
    directory = Path(result["result_dir"])
    return result, (directory / html["filename"]).read_text(encoding="utf-8"), directory / png["filename"]


def _ticktext(html):
    start = html.index('"ticktext":') + len('"ticktext":')
    return json.JSONDecoder().raw_decode(html[start:].lstrip())[0]


def _png_colors(path):
    from matplotlib.image import imread

    pixels = imread(path)[..., :3].reshape(-1, 3)
    return {"#{:02x}{:02x}{:02x}".format(*(round(v * 255) for v in pixel)) for pixel in pixels}


def test_die_takes_the_lowest_prmt_seq_fail_listing_its_code(registered, workdir, tmp_path):
    _fail_table(tmp_path, [
        ("M14", "4SS", "PT1H", "LATE(A)", 9, "A?,AB"),
        ("M16", "4SS", "PT1H", "LATE(A)", 9, "A?,AB"),
        ("M14", "4SS", "PT1H", "EARLY(B)", 3, "?B,AB"),
        ("M14", "4SS", "PT1H", "UNSEEN(C)", 4, None),
    ])
    result, html, png = _maps(registered)
    colors = result["scope"]["bin_fail_colors"]
    assert colors["status"] == "applied" and colors["die_counts"] == {"EARLY(B)": 3}
    assert list(colors["fails"]) == ["EARLY(B)"] and "codes" not in colors
    assert _ticktext(html) == ["통과 (47)", "EARLY(B) (3)"]
    assert '"EARLY(B)"' in html  # hover carries the fail name next to the left/right bins
    assert colors["fails"]["EARLY(B)"]["color"] in _png_colors(png)


def test_code_on_no_list_is_gray_unclassified_and_counted(registered, workdir, tmp_path):
    _fail_table(tmp_path, [("M14", "4SS", "PT1H", "EARLY(B)", 3, "?B,BB")])
    result, html, png = _maps(registered)
    assert result["scope"]["bin_fail_colors"]["die_counts"] == {"기타/미분류": 3}
    assert _ticktext(html) == ["통과 (47)", "기타/미분류 (3)"]
    assert "#9e9e9e" in _png_colors(png)


def test_same_fail_name_keeps_its_color_across_lot_codes(registered, workdir, tmp_path):
    _fail_table(tmp_path, [
        ("M14", "4SS", "PT1H", "EARLY(B)", 3, "AB"),
        ("M14", "5TT", "PT1H", "EARLY(B)", 40, "AB"),
        ("M14", "5TT", "PT1H", "OTHER(Z)", 1, "AB"),
    ])
    first = _maps(registered)[0]["scope"]["bin_fail_colors"]["fails"]["EARLY(B)"]["color"]
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.execute("UPDATE DF_BIN_JSON SET lot_cd = '5TT'")
    second = _maps(registered)[0]["scope"]["bin_fail_colors"]
    assert second["die_counts"] == {"OTHER(Z)": 3}  # 5TT lists 'AB' under OTHER(Z) first
    assert first not in {fail["color"] for name, fail in second["fails"].items() if name != "EARLY(B)"}


def test_missing_table_falls_back_to_the_left_right_colors_and_says_so(registered, workdir, tmp_path):
    result, html, png = _maps(registered)
    colors = result["scope"]["bin_fail_colors"]
    assert colors["status"] == "fallback" and "DF_BIN_SYMBOL_CD_REGEXP" in colors["fallback_reason"]
    assert _ticktext(html) == ["통과", "좌측 불량", "우측 불량", "양측 불량"]
    assert png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_lot_code_without_rows_falls_back_and_names_it(registered, workdir, tmp_path):
    _fail_table(tmp_path, [("M14", "5TT", "PT1H", "EARLY(B)", 3, "AB")])
    result, html, _ = _maps(registered)
    colors = result["scope"]["bin_fail_colors"]
    assert colors["status"] == "fallback" and "4SS PT1H TEST" in colors["fallback_reason"]
    assert _ticktext(html) == ["통과", "좌측 불량", "우측 불량", "양측 불량"]


def test_paged_result_sums_fail_counts_over_every_page(registered, workdir, tmp_path):
    _fail_table(tmp_path, [("M14", "4SS", "PT1H", "EARLY(B)", 3, "AB")])
    result = call(registered, "load_wafer_maps", oper="PT1H TEST", wafer_groups=GROUPS, max_measurements=1)
    assert result["scope"]["wafer_maps"]["page_count"] == 2, result["scope"]["wafer_maps"]
    assert result["scope"]["bin_fail_colors"]["die_counts"] == {"EARLY(B)": 3}
