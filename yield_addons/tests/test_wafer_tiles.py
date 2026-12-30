"""The per-wafer tiles of a map result: order, counts, grid and colors, built from the published die rows."""
import base64
import json
from pathlib import Path
from types import SimpleNamespace

from conftest import plugin_module

FAILS = {"LATE(A)": {"seq": 9, "color": "#111111"}, "EARLY(B)": {"seq": 3, "color": "#222222"},
         "UNSEEN(C)": {"seq": 4, "color": "#333333"}}
COLORS = {"status": "applied", "fails": FAILS, "codes": {"4SS|PT1H": {"AB": "EARLY(B)", "ZZ": "LATE(A)"}}}


def dies(lot, wf, bins, *, identity=None, start=None, end="2026-12-01T00:00:00", at=(0, 0)):
    """One measurement; ``bins`` maps (row, col) from ``at`` to a left+right code."""
    return [dict(measurement_id=identity or f"{lot}-{wf}", lot_id=lot, wf_id=wf, lot_cd="4SS", oper="PT1H",
                 start_tm=start, end_tm=end, row=r + at[0], col=c + at[1], bin=code) for (r, c), code in bins.items()]


def published(tmp_path: Path, rows, scope=None) -> tuple[Path, dict]:
    results, types = plugin_module("results"), plugin_module("tools.types")
    table = types.ResultTable(table_id="wafer_map_dies", title="dies", rows=rows, complete=True)
    result = SimpleNamespace(status="success", summary="maps", scope=scope or {}, source_result_ids=[], tables=[table],
                             artifacts=[])
    view = results.publish(results.LocalResultStore(tmp_path), session_id="s1", run_id="r1",
                           tool_name="load_wafer_maps", result=result, result_id="a" * 32)
    return Path(view["result_dir"]), view


ONE = {(0, 0): "11"}


def test_tiles_are_ordered_by_lot_wafer_number_and_measurement_time(tmp_path):
    rows = [*dies("LOTB", 1, ONE), *dies("LOTA", 10, ONE),
            *dies("LOTA", 2, ONE, identity="late", end="2026-12-03T00:00:00"),
            *dies("LOTA", 2, ONE, identity="b", end="2026-12-02T00:00:00", start="2026-12-01T02:00:00"),
            *dies("LOTA", 2, ONE, identity="a", end="2026-12-02T00:00:00", start="2026-12-01T02:00:00"),
            *dies("LOTA", 2, ONE, identity="z", end="2026-12-02T00:00:00", start="2026-12-01T01:00:00"),
            *dies("LOTA", 2, ONE, identity="untimed", end=None),
            *dies("LOTA", 1, ONE)]
    directory, _ = published(tmp_path, rows)
    tiles = plugin_module("wafer_tiles").page(directory, 0, 60)
    assert [(t["lot_id"], t["wf_id"], t["measurement_id"]) for t in tiles] == [
        ("LOTA", 1, "LOTA-1"), ("LOTA", 2, "untimed"), ("LOTA", 2, "z"), ("LOTA", 2, "a"), ("LOTA", 2, "b"),
        ("LOTA", 2, "late"), ("LOTA", 10, "LOTA-10"), ("LOTB", 1, "LOTB-1")]


def test_counts_agree_with_the_measurement_summary_the_model_reads(tmp_path):
    rows = [*dies("LOTA", 1, {(0, 0): "11", (0, 1): "1B", (1, 0): "11"}), *dies("LOTA", 2, {(0, 0): "AB"})]
    rows = [dict(row, bin=row["bin"].replace("1", plugin_module("domain.bin_mapping").PASS_BIN)) for row in rows]
    directory, _ = published(tmp_path, rows)
    summary = plugin_module("tools.load_wafer_maps").map_measurements({None: rows})["preview_rows"]
    tiles = plugin_module("wafer_tiles").page(directory, 0, 60)
    assert [(t["pass_count"], t["die_count"]) for t in tiles] == [(2, 3), (0, 1)]
    assert [t["pass_count"] / t["die_count"] for t in tiles] == [m["map_pass_fraction"] for m in summary]


def test_fail_names_color_the_grid_and_the_legend_lists_only_drawn_classes(tmp_path):
    maps = plugin_module("tools.load_wafer_maps")
    passed = plugin_module("domain.bin_mapping").PASS_BIN * 2
    rows = dies("LOTA", 1, {(0, 0): passed, (0, 2): "ZZ", (1, 1): "AB", (2, 0): "??x"}, at=(5, 7))
    directory, _ = published(tmp_path, rows, {"bin_fail_colors": COLORS})
    tiles = plugin_module("wafer_tiles")
    head, (tile,) = tiles.header(directory), tiles.page(directory, 0, 1)
    assert head["color_mode"] == "fail_name"
    assert [(e["name"], e["color"], e["count"]) for e in head["legend"]] == [
        (maps.PASS_LABEL, maps.PASS_COLOR, 1), ("EARLY(B)", "#222222", 1), ("LATE(A)", "#111111", 1),
        (maps.OTHER_LABEL, maps.OTHER_COLOR, 1)]
    index = {e["name"]: e["index"] for e in head["legend"]}
    grid = [0] * 9
    grid[0], grid[2], grid[4], grid[6] = (index[name] for name in (maps.PASS_LABEL, "LATE(A)", "EARLY(B)",
                                                                   maps.OTHER_LABEL))
    assert (tile["rows"], tile["cols"], list(base64.b64decode(tile["grid"]))) == (3, 3, grid)


def test_without_fail_names_the_tiles_are_pass_and_fail(tmp_path):
    tiles = plugin_module("wafer_tiles")
    passed = plugin_module("domain.bin_mapping").PASS_BIN * 2
    for name, scope in (("none", {}), ("fallback", {"bin_fail_colors": {**COLORS, "status": "fallback"}})):
        directory, _ = published(tmp_path / name, dies("LOTA", 1, {(0, 0): passed, (0, 1): "AB"}), scope)
        head = tiles.header(directory)
        assert head["color_mode"] == "pass_fail"
        assert [(e["name"], e["color"], e["count"]) for e in head["legend"]] == [
            ("통과", tiles.PASS_FAIL_COLORS[0], 1), ("불량", tiles.PASS_FAIL_COLORS[1], 1)]


def test_a_rebuild_leaves_the_same_files(tmp_path):
    tiles = plugin_module("wafer_tiles")
    directory, _ = published(tmp_path, [*dies("LOTB", 1, ONE), *dies("LOTA", 1, ONE)])
    before = {name: (directory / name).read_bytes() for name in (tiles.HEADER, tiles.TILES)}
    tiles.build(directory, {})
    assert {name: (directory / name).read_bytes() for name in before} == before
    assert not list(directory.glob(".*.tmp"))


def test_the_last_page_of_520_wafers_holds_the_last_wafers(tmp_path):
    rows = [die for lot in range(26) for wf in range(1, 21) for die in dies(f"LOT{lot:02d}", wf, ONE)]
    (tmp_path / "wafer_map_dies.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    tiles = plugin_module("wafer_tiles")
    assert tiles.build(tmp_path, {})["total"] == 520
    last = tiles.page(tmp_path, 504, 24)
    assert len(last) == 16 and (last[-1]["lot_id"], last[-1]["wf_id"]) == ("LOT25", 20)
    assert tiles.page(tmp_path, 520, 24) == []
