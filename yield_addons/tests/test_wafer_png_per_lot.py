"""Raw die bin maps publish one 5x5 PNG per lot, so a full 25-wafer lot draws every wafer."""
from pathlib import Path
from types import SimpleNamespace

import pytest

from conftest import plugin_module


def _dies(lots: dict[str, list[int]]) -> list[dict]:
    return [{"measurement_id": f"{lot}-{wf}", "lot_id": lot, "wf_id": wf, "row": r, "col": c,
             "bin": "11" if (r, c) != (0, 0) else "AB"}
            for lot, wafers in lots.items() for wf in wafers for r in range(2) for c in range(2)]


def _publish(tmp_path: Path, lots: dict[str, list[int]]) -> list[dict]:
    results = plugin_module("results")
    types = plugin_module("tools.types")
    table = types.ResultTable(table_id="wafer_map_dies", title="dies", rows=_dies(lots), complete=True)
    result = SimpleNamespace(status="success", summary="maps", scope={}, source_result_ids=[], tables=[table],
                             artifacts=[])
    view = results.publish(results.LocalResultStore(tmp_path), session_id="s1", run_id="r1",
                           tool_name="load_wafer_maps", result=result, result_id="a" * 32)
    pngs = [ref for ref in view["artifact_refs"] if ref["mime"] == "image/png"]
    for ref in pngs:
        assert (Path(view["result_dir"]) / ref["filename"]).read_bytes()[:4] == b"\x89PNG"
        assert ref["markdown"] == f"![{ref['title']}]({ref['href']})"
    return pngs


def _size(tmp_path, ref):
    from matplotlib.image import imread

    return imread(Path(tmp_path) / ("a" * 32) / ref["filename"]).shape[:2]


def test_one_lot_of_25_wafers_is_one_png_with_every_wafer(tmp_path):
    pngs = _publish(tmp_path, {"LOTA": list(range(1, 26))})
    assert [ref["title"] for ref in pngs] == ["LOTA wafer bin maps (red = fail)"]
    height, width = _size(tmp_path, pngs[0])
    assert height > width  # 5 columns x 5 rows plus the title, not 6 x 4


def test_four_lots_are_four_pngs_in_lot_order(tmp_path):
    lots = {lot: list(range(1, 26)) for lot in ["LOTD", "LOTA", "LOTC", "LOTB"]}
    pngs = _publish(tmp_path, lots)
    assert [ref["title"] for ref in pngs] == [f"{lot} wafer bin maps (red = fail)" for lot in lots]
    assert [ref["artifact_id"] for ref in pngs] == [f"{'a' * 32}.{n:02d}" for n in range(1, 5)]
    assert len({ref["filename"] for ref in pngs}) == 4


def test_lot_over_25_wafers_draws_the_lowest_25_and_says_so(tmp_path):
    pngs = _publish(tmp_path, {"LOTA": list(range(27, 0, -1))})
    assert [ref["title"] for ref in pngs] == ["LOTA wafer bin maps (red = fail) (25/27 wafers)"]


def test_lots_past_the_png_cap_are_named_on_the_last_png(tmp_path):
    lots = {f"LOT{n:02d}": [1] for n in range(1, 15)}
    pngs = _publish(tmp_path, lots)
    assert len(pngs) == 12
    assert pngs[-1]["title"] == "LOT12 wafer bin maps (red = fail) (PNG 12/14 lots)"
    assert all("PNG" not in ref["title"] for ref in pngs[:-1])
    _, width = _size(tmp_path, pngs[-1])
    assert width >= 0.1 * len(pngs[-1]["title"]) * 110  # one panel, but wide enough for its title
