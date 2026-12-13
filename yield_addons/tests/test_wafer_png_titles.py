"""Map PNGs of one lot from separate calls carry the call's map_label and test, so they can be told apart."""
from pathlib import Path
from types import SimpleNamespace

from conftest import plugin_module


def _titles(tmp_path: Path, filters: dict) -> list[str]:
    results = plugin_module("results")
    types = plugin_module("tools.types")
    dies = [{"measurement_id": f"SYN-{wf}", "lot_id": "SYN432V", "wf_id": wf, "row": r, "col": c,
             "bin": "11" if (r, c) != (0, 0) else "AB"} for wf in (2, 12) for r in range(2) for c in range(2)]
    table = types.ResultTable(table_id="wafer_map_dies", title="dies", rows=dies, complete=True)
    result = SimpleNamespace(status="success", summary="maps", scope={"filters": filters}, source_result_ids=[],
                             tables=[table], artifacts=[])
    view = results.publish(results.LocalResultStore(tmp_path), session_id="s1", run_id="r1",
                           tool_name="load_wafer_maps", result=result, result_id="a" * 32)
    pngs = [ref for ref in view["artifact_refs"] if ref["mime"] == "image/png"]
    for ref in pngs:
        assert ref["markdown"] == f"![{results._label(ref['title'])}]({ref['href']})"
    return [ref["title"] for ref in pngs]


def test_without_label_or_test_the_title_is_unchanged(tmp_path):
    assert _titles(tmp_path, {}) == ["SYN432V wafer bin maps (red = fail)"]


def test_the_test_of_the_call_leads_the_title(tmp_path):
    assert _titles(tmp_path, {"oper": "PT1C TEST"}) == ["PT1C · SYN432V wafer bin maps (red = fail)"]
    assert _titles(tmp_path / "x", {"oper": "FT2 TEST"}) == ["FT2 TEST · SYN432V wafer bin maps (red = fail)"]


def test_label_and_test_lead_the_title(tmp_path):
    titles = [_titles(tmp_path / name, {"map_label": name, "oper": "PT1H TEST"}) for name in ("센터 스팟", "엣지 링")]
    assert titles == [["센터 스팟 · PT1H · SYN432V wafer bin maps (red = fail)"],
                      ["엣지 링 · PT1H · SYN432V wafer bin maps (red = fail)"]]


def test_a_label_that_names_the_test_does_not_repeat_it(tmp_path):
    assert _titles(tmp_path, {"map_label": "센터 스팟 · PT1H", "oper": "PT1H TEST"}) == [
        "센터 스팟 · PT1H · SYN432V wafer bin maps (red = fail)"]


def test_without_a_hangul_font_the_png_draws_no_boxes(tmp_path, monkeypatch):
    results = plugin_module("results")
    drawn = []
    monkeypatch.setattr(results, "_hangul_font", lambda: None)
    monkeypatch.setattr("matplotlib.figure.Figure.suptitle", lambda self, text, **kw: drawn.append(text))
    assert _titles(tmp_path, {"map_label": "센터 스팟", "oper": "PT1H TEST"}) == [
        "센터 스팟 · PT1H · SYN432V wafer bin maps (red = fail)"]
    assert drawn == ["PT1H · SYN432V wafer bin maps (red = fail)"]


def test_without_a_hangul_font_a_latin_label_is_still_drawn(tmp_path, monkeypatch):
    results = plugin_module("results")
    drawn = []
    monkeypatch.setattr(results, "_hangul_font", lambda: None)
    monkeypatch.setattr("matplotlib.figure.Figure.suptitle", lambda self, text, **kw: drawn.append(text))
    _titles(tmp_path, {"map_label": "EDGE RING", "oper": "PT1H TEST"})
    assert drawn == ["EDGE RING · PT1H · SYN432V wafer bin maps (red = fail)"]


def test_odd_labels_still_publish_a_png(tmp_path):
    assert _titles(tmp_path, {"map_label": "$x_{ 불량", "oper": "PT1H TEST"}) == [
        "$x_{ 불량 · PT1H · SYN432V wafer bin maps (red = fail)"]
    assert _titles(tmp_path / "ring", {"map_label": "pt1h_RING불량", "oper": "PT1H TEST"}) == [
        "pt1h_RING불량 · SYN432V wafer bin maps (red = fail)"]
    long = "가" * 60
    assert _titles(tmp_path / "long", {"map_label": long}) == ["가" * 39 + "… · SYN432V wafer bin maps (red = fail)"]


HIDE_SYSTEM_FONTS = """
import sys, warnings
from pathlib import Path
import matplotlib, matplotlib.figure
from matplotlib import font_manager
bundled = Path(matplotlib.get_data_path()).resolve()
font_manager.fontManager.ttflist = [f for f in font_manager.fontManager.ttflist
                                    if Path(f.fname).resolve().is_relative_to(bundled)]
sys.path.insert(0, sys.argv[1])
from conftest import plugin_module
results = plugin_module("results")
if len(sys.argv) > 3:
    results.BUNDLED_HANGUL_FONT = Path(sys.argv[3])
drawn = []
suptitle = matplotlib.figure.Figure.suptitle
matplotlib.figure.Figure.suptitle = lambda self, text, **kw: (drawn.append(text), suptitle(self, text, **kw))[1]
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    results._render_panels(Path(sys.argv[2]), "센터 스팟 · PT1H · SYN432V", {"W2": [(0, 0, 0.5)]},
                           plain_title="PT1H · SYN432V")
print(drawn[0])
print([str(w.message) for w in caught if "missing from font" in str(w.message)])
"""


def _draw_without_host_fonts(tmp_path: Path, *font: str) -> list[str]:
    import os
    import subprocess
    import sys

    env = {**os.environ, "MPLCONFIGDIR": str(tmp_path / "mpl")}
    done = subprocess.run([sys.executable, "-c", HIDE_SYSTEM_FONTS, str(Path(__file__).parent), str(tmp_path / "m.png"),
                           *font], env=env, capture_output=True, text=True, timeout=120, check=False)
    assert done.returncode == 0, done.stderr
    return done.stdout.splitlines()


def test_the_bundled_font_draws_a_hangul_label_where_the_host_has_no_hangul_font(tmp_path):
    assert _draw_without_host_fonts(tmp_path) == ["센터 스팟 · PT1H · SYN432V", "[]"]


def test_a_missing_or_broken_bundled_font_drops_the_label_instead_of_drawing_boxes(tmp_path):
    (tmp_path / "broken.ttf").write_bytes(b"not a font")
    for font in ("broken.ttf", "missing.ttf"):
        assert _draw_without_host_fonts(tmp_path, str(tmp_path / font)) == ["PT1H · SYN432V", "[]"]


def test_a_decomposed_hangul_label_is_titled_and_drawn_composed(tmp_path, monkeypatch):
    import unicodedata
    import warnings

    import matplotlib.figure

    drawn = []
    suptitle = matplotlib.figure.Figure.suptitle
    monkeypatch.setattr(matplotlib.figure.Figure, "suptitle",
                        lambda self, text, **kw: (drawn.append(text), suptitle(self, text, **kw))[1])
    decomposed = unicodedata.normalize("NFD", "센터 스팟")
    assert decomposed != "센터 스팟"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        titles = _titles(tmp_path, {"map_label": decomposed, "oper": "PT1H TEST"})
    assert titles == drawn == ["센터 스팟 · PT1H · SYN432V wafer bin maps (red = fail)"]
    assert [str(w.message) for w in caught if "missing from font" in str(w.message)] == []
    long = unicodedata.normalize("NFD", "가" * 45)  # 90 code points: within map_label's 100, cut only once composed
    assert _titles(tmp_path / "long", {"map_label": long}) == ["가" * 39 + "… · SYN432V wafer bin maps (red = fail)"]
