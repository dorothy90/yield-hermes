"""Raw bin map PNGs pack 25 wafers each in LOT, wafer order, across LOT boundaries, and name no LOT."""
from pathlib import Path

from conftest import plugin_module
from test_wafer_tiles import dies, published

RED = "wafer bin maps (red = fail)"
SQUARE = {(r, c): "AB" if (r, c) == (0, 0) else "11" for r in range(2) for c in range(2)}


def _pngs(tmp_path, monkeypatch, wafers, **kwargs):
    """Publish ``wafers``; returns the PNG refs and the panel labels each one drew."""
    panels = []
    from matplotlib.axes import Axes
    draw = Axes.set_title
    monkeypatch.setattr(Axes, "set_title", lambda self, text, **kw: (panels.append(text), draw(self, text, **kw))[1])
    directory, view = published(tmp_path, [die for lot, wf in wafers for die in dies(lot, wf, SQUARE)], **kwargs)
    pngs = [ref for ref in view["artifact_refs"] if ref["mime"] == "image/png"]
    for ref in pngs:
        assert (directory / ref["filename"]).read_bytes()[:4] == b"\x89PNG"
        assert ref["markdown"] == f"![{ref['title']}]({ref['href']})"
    return pngs, panels


def test_25_wafers_are_one_5x5_png(tmp_path, monkeypatch):
    pngs, panels = _pngs(tmp_path, monkeypatch, [("LOTA", wf) for wf in range(25, 0, -1)])
    assert [ref["title"] for ref in pngs] == [RED]
    assert panels == [f"LOTA / WF {wf}" for wf in range(1, 26)]
    from matplotlib.image import imread
    height, width = imread(Path(tmp_path) / ("a" * 32) / pngs[0]["filename"]).shape[:2]
    assert height > width  # 5 columns x 5 rows plus the title


def test_a_png_goes_on_across_lots(tmp_path, monkeypatch):
    pngs, panels = _pngs(tmp_path, monkeypatch,
                         [(lot, wf) for lot in ("LOTD", "LOTA", "LOTC", "LOTB") for wf in range(1, 11)])
    assert [ref["title"] for ref in pngs] == [f"{RED} (1-25 of 40 wafers)", f"{RED} (26-40 of 40 wafers)"]
    assert [ref["artifact_id"][-3:] for ref in pngs] == [".01", ".02"]
    assert panels == [f"{lot} / WF {wf}" for lot in ("LOTA", "LOTB", "LOTC", "LOTD") for wf in range(1, 11)]


def test_many_small_lots_share_one_png(tmp_path, monkeypatch):
    pngs, panels = _pngs(tmp_path, monkeypatch, [(f"LOT{n:02d}", 1) for n in range(1, 15)])
    assert [ref["title"] for ref in pngs] == [RED] and len(panels) == 14


def test_pngs_stop_at_300_wafers_and_the_tiles_go_on(tmp_path, monkeypatch):

    monkeypatch.setattr(plugin_module("results"), "_render_panels", _fast_render(drawn := []))
    directory, view = published(tmp_path, [die for n in range(320) for die in dies(f"LOT{n // 25:02d}", n % 25 + 1, SQUARE)])
    assert len(view["artifact_refs"]) == 12 and sum(drawn) == 300
    assert view["artifact_refs"][-1]["title"] == f"{RED} (276-300 of 320 wafers)"
    assert len(plugin_module("wafer_tiles").page(directory, 300, 24)) == 20


def _fast_render(drawn):


    def render(path, title, panels, *_, **__):
        drawn.append(len(panels))
        path.write_bytes(b"")
        return plugin_module("results").PublicFile(title, "image/png", "wafer-map", path)
    return render


def test_measurements_of_one_wafer_keep_a_panel_each(tmp_path, monkeypatch):
    labels = []
    from matplotlib.axes import Axes
    monkeypatch.setattr(Axes, "set_title", lambda self, text, **kw: labels.append(text))
    published(tmp_path, [*dies("LOTA", 1, SQUARE, identity="m1", end="2026-12-01"),
                         *dies("LOTA", 1, SQUARE, identity="m2", end="2026-12-02"),
                         *dies("LOTA", 1, SQUARE, identity="m3", end="2026-12-02"), *dies("LOTA", 2, SQUARE)])
    assert labels == ["LOTA / WF 1\n2026-12-01", "LOTA / WF 1\n2026-12-02", "LOTA / WF 1\n2026-12-02 · m3",
                      "LOTA / WF 2"]
