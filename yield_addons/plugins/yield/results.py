"""Publish vendored-tool results as files under the session working directory.

Replaces the harness result store (MongoDB) with plain files. Each call gets
``<workdir>/yield_results/<result_id>/``: ``meta.json``, one ``<table>.jsonl`` + ``<table>.csv``
per table, and the HTML/PNG artifacts. Later calls in the same session resolve ``result_id``
references (``lot_result_id``, ``report_scope_id``, table memberships) from those files.
"""
from __future__ import annotations

import csv
import json
from collections import Counter
import os
import re
import shutil
import unicodedata
import uuid
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from urllib.parse import quote, urlencode

from .domain.bin_mapping import PASS_BIN
from .tools.types import ResultTable, StreamedResultTable

RESULTS_DIRNAME = "yield_results"
MAX_PNG_PANELS = 24
MAX_LOT_WAFERS = 25  # one raw bin map PNG per lot, 5x5
MAX_LOT_PNGS = 12
MAX_TITLE_LABEL = 40
MANIFEST = "artifacts.json"
MANIFEST_VERSION = 1
API_PREFIX = "/api/plugins/yield"
MAP_KINDS = {"wafer-map", "matrix"}
LABEL_ESCAPED = set("\\`*_{}[]<>!&")


def results_root(task_id: str | None = None, workdir: Path | None = None) -> Path:
    """Where results are written and where the dashboard API reads them: the employee's Files root under
    the dashboard, for chat and background (run_tool.py) calls alike, so neither an agent ``cd`` nor the
    runner's cwd moves results out of the API's reach. Outside the dashboard: the runner's fixed
    ``workdir``, else the CLI's session working directory."""
    files_root = os.environ.get("HERMES_DASHBOARD_FILES_ROOT")
    if files_root:
        return Path(files_root) / RESULTS_DIRNAME
    if workdir is not None:
        return Path(workdir) / RESULTS_DIRNAME
    from . import resolve_workdir

    return resolve_workdir(task_id) / RESULTS_DIRNAME


@dataclass
class TableRef:
    table_id: str
    title: str
    columns: list[str]
    total_rows: int
    complete: bool
    units: dict = field(default_factory=dict)
    missing_reason: str | None = None


@dataclass
class Observation:
    result_id: str
    session_id: str
    run_id: str
    tool_name: str
    status: str
    summary: str
    scope: dict
    source_result_ids: list[str]
    tables: list[TableRef]


class LocalResultStore:
    """The subset of the harness store API the vendored tools call."""

    def __init__(self, root: Path):
        self.root = root

    def _dir(self, result_id: str) -> Path:
        if not re.fullmatch(r"[0-9a-f]{32}", result_id or ""):
            raise KeyError(result_id)
        return self.root / result_id

    def save(self, *, session_id, run_id, tool_name, status, summary, scope, source_result_ids,
             tables, result_id=None) -> tuple[Observation, dict[str, Path]]:
        result_id = result_id or uuid.uuid4().hex
        directory = self._dir(result_id)
        directory.mkdir(parents=True, exist_ok=False)
        refs, csv_paths = [], {}
        for table in tables:
            rows_path = directory / f"{_slug(table.table_id)}.jsonl"
            columns, total = _write_rows(table, rows_path)
            csv_paths[table.table_id] = _write_csv(rows_path, columns, directory / f"{_slug(table.table_id)}.csv")
            refs.append(TableRef(table.table_id, table.title, columns, total, table.complete,
                                 dict(table.units), table.missing_reason))
        obs = Observation(result_id, session_id, run_id, tool_name, status, summary, scope,
                          list(source_result_ids), refs)
        meta = {**obs.__dict__, "tables": [ref.__dict__ for ref in refs]}
        (directory / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, default=str), encoding="utf-8")
        return obs, csv_paths

    def _load(self, session_id, result_id) -> Observation:
        path = self._dir(result_id) / "meta.json"
        if not path.is_file():
            raise KeyError(result_id)
        meta = json.loads(path.read_text(encoding="utf-8"))
        if meta["session_id"] != session_id:
            raise PermissionError("result belongs to another session")
        meta["tables"] = [TableRef(**ref) for ref in meta["tables"]]
        return Observation(**meta)

    async def observation(self, principal_id, session_id, result_id):
        return self._load(session_id, result_id)

    async def iter_table_rows(self, principal_id, session_id, result_id, *, table_id):
        obs = self._load(session_id, result_id)
        if table_id not in {t.table_id for t in obs.tables}:
            raise KeyError(table_id)
        with (self._dir(result_id) / f"{_slug(table_id)}.jsonl").open(encoding="utf-8") as rows:
            for line in rows:
                yield json.loads(line)

    async def rows(self, principal_id, session_id, result_id, *, table_id):
        return [row async for row in self.iter_table_rows(principal_id, session_id, result_id, table_id=table_id)]

    async def put_result(self, principal_id, session_id, observation, *_unused, tables):
        obs, _ = self.save(session_id=session_id, run_id=observation["run_id"],
                           tool_name=observation["tool_name"], status=observation["status"],
                           summary=observation.get("summary", ""), scope=observation.get("scope", {}),
                           source_result_ids=observation.get("source_result_ids", []), tables=tables)
        return SimpleNamespace(result_id=obs.result_id)


def _slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", text)[:80] or "item"


def _write_rows(table: ResultTable, path: Path) -> tuple[list[str], int]:
    columns = list(table.columns)
    total = 0
    with path.open("w", encoding="utf-8") as out:
        if isinstance(table, StreamedResultTable):
            try:
                for raw in table.source:
                    row = json.loads(raw)
                    columns.extend(key for key in row if key not in columns)
                    out.write(json.dumps(row, ensure_ascii=False) + "\n")
                    total += 1
            finally:
                table.source.close()
        else:
            for row in table.rows:
                columns.extend(key for key in row if key not in columns)
                out.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
                total += 1
    return columns, total


def _write_csv(rows_path: Path, columns: list[str], csv_path: Path) -> Path:
    with rows_path.open(encoding="utf-8") as rows, csv_path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for line in rows:
            writer.writerow(json.loads(line))
    return csv_path


def _artifact_bytes(data) -> bytes:
    if isinstance(data, str):
        return data.encode("utf-8")
    try:
        return data.read()
    finally:
        data.close()


@dataclass
class PublicFile:
    """A file the result exposes through the API, before its artifact id is assigned."""
    title: str
    mime: str
    kind: str
    path: Path
    table_id: str | None = None
    matrix_panels: Any = None  # packed matrix coordinates: a Path or an open binary stream


def write_artifacts(directory: Path, artifacts: list[dict], tool_name: str) -> list[PublicFile]:
    files = []
    for index, artifact in enumerate(artifacts, 1):
        title = artifact.get("title") or f"artifact {index}"
        path = directory / f"{index:02d}_{_slug(title)}.html"
        path.write_bytes(_artifact_bytes(artifact["data"]))
        kind = artifact.get("kind") or ("wafer-map" if tool_name == "load_wafer_maps" else "html")
        files.append(PublicFile(title, "text/html", kind, path, matrix_panels=artifact.get("matrix_panels")))
    return files


def artifact_href(artifact_id: str, session_id: str) -> str:
    return f"{API_PREFIX}/artifacts/{quote(artifact_id, safe='')}?{urlencode({'session_id': session_id})}"


def _label(title: str) -> str:
    flat = title.replace("\r", " ").replace("\n", " ")
    return "".join("\\" + char if char in LABEL_ESCAPED else char for char in flat)


def artifact_ref(result_id: str, session_id: str, number: int, file: PublicFile) -> dict:
    artifact_id = f"{result_id}.{number:02d}"
    href = artifact_href(artifact_id, session_id)
    image = "!" if file.mime.startswith("image/") else ""
    return {"artifact_id": artifact_id, "result_id": result_id, "session_id": session_id, "title": file.title,
            "filename": file.path.name, "mime": file.mime, "kind": file.kind, "href": href,
            "markdown": f"{image}[{_label(file.title)}]({href})"}


def _read_jsonl(path: Path):
    with path.open(encoding="utf-8") as rows:
        for line in rows:
            yield json.loads(line)


def render_wafer_pngs(directory: Path, obs: Observation) -> list[PublicFile]:
    """Static PNG wafer maps for the die table (pass/fail per die) and the cummap cells (fail rate)."""
    tables = {t.table_id for t in obs.tables if t.total_rows}
    refs = []
    if "wafer_map_dies" in tables:
        from .tools.load_wafer_maps import (FAIL_COLOR_TESTS, OTHER_COLOR, OTHER_LABEL, PASS_COLOR, PASS_LABEL,
                                            fail_class)

        # Maps of one lot called for different fails or tests are told apart by the call's map_label and test.
        filters = obs.scope.get("filters") or {}
        label, oper = filters.get("map_label"), filters.get("oper")
        # Decomposed Hangul (NFD, e.g. from a macOS file name) has jamo no font here draws: compose before cutting.
        label = label and unicodedata.normalize("NFC", label)
        if label and len(label) > MAX_TITLE_LABEL:
            label = label[:MAX_TITLE_LABEL - 1] + "…"
        test = FAIL_COLOR_TESTS.get(oper, oper)
        plain_lead = f"{test} · " if test else ""
        named = test and label and re.search(rf"(?<![A-Za-z0-9]){re.escape(test)}(?![A-Za-z0-9])", label,
                                   re.IGNORECASE)
        lead = f"{label} · {'' if named else plain_lead}" if label else plain_lead
        fail_colors = obs.scope.get("bin_fail_colors") or {}
        applied = fail_colors.get("status") == "applied"
        lots: dict[str, dict[int, list[tuple[int, int, Any]]]] = {}
        all_lots = set()
        for row in _read_jsonl(directory / "wafer_map_dies.jsonl"):
            all_lots.add(row["lot_id"])
            if row["lot_id"] in lots or len(lots) < MAX_LOT_PNGS:
                value = fail_class(row, fail_colors["codes"]) if applied else (
                    0.0 if row["bin"] == PASS_BIN * 2 else 1.0)
                lots.setdefault(row["lot_id"], {}).setdefault(row["wf_id"], []).append((row["row"], row["col"], value))
        for number, (lot, wafers) in enumerate(lots.items(), 1):
            shown = sorted(wafers)[:MAX_LOT_WAFERS]
            panels = {f"{lot} / WF {wf}": wafers[wf] for wf in shown}
            legend = None
            if applied:
                # Legend (and category index) covers only what these panels draw: pass, fails by PRMT_SEQ, unclassified.
                fails = fail_colors["fails"]
                counts = Counter(cell[2] for cells in panels.values() for cell in cells)
                names = sorted((n for n in counts if n in fails), key=lambda n: (fails[n]["seq"], n))
                names = [PASS_LABEL] * (PASS_LABEL in counts) + names + [OTHER_LABEL] * (OTHER_LABEL in counts)
                colors = {**{n: fails[n]["color"] for n in fails}, PASS_LABEL: PASS_COLOR, OTHER_LABEL: OTHER_COLOR}
                english = {PASS_LABEL: "PASS", OTHER_LABEL: "OTHER (unclassified)"}
                legend = [(f"{english.get(n, n)} ({counts[n]})", colors[n]) for n in names]
                index = {n: i for i, n in enumerate(names)}
                panels = {key: [(r, c, index[n]) for r, c, n in cells] for key, cells in panels.items()}
            title = f"{lot} wafer bin maps by fail name" if applied else f"{lot} wafer bin maps (red = fail)"
            if len(wafers) > len(shown):
                title += f" ({len(shown)}/{len(wafers)} wafers)"
            if number == len(lots) and len(all_lots) > len(lots):
                title += f" (PNG {len(lots)}/{len(all_lots)} lots)"
            refs.append(_render_panels(directory / f"wafer_binmaps_{number:02d}_{_slug(lot)}.png", lead + title,
                                       panels, legend, max_cols=5, plain_title=plain_lead + title))
    if "wafer_map_cells" in tables:
        labels = {g.get("group_id"): str(g.get("label") or g.get("group_id"))
                  for g in _read_jsonl(directory / "wafer_map_groups.jsonl")} if "wafer_map_groups" in tables else {}
        panels = {}
        for row in _read_jsonl(directory / "wafer_map_cells.jsonl"):
            key = labels.get(row.get("group_id"), str(row.get("group_id", "all")))
            if key in panels or len(panels) < MAX_PNG_PANELS:
                rate = row["fail_count"] / row["observation_count"] if row.get("observation_count") else 0.0
                panels.setdefault(key, []).append((row["row"], row["col"], rate))
        refs.append(_render_panels(directory / "wafer_cummap.png", "Cumulative fail rate", panels))
    return refs


HANGUL_FONTS = ("Malgun Gothic", "Apple SD Gothic Neo", "AppleGothic", "NanumGothic", "Nanum Gothic",
                "Noto Sans CJK KR", "Noto Sans KR")
# Shipped with the plugin (OFL, see fonts/OFL.txt) because a pod may have no Hangul font installed.
BUNDLED_HANGUL_FONT = Path(__file__).parent / "fonts" / "NanumGothic-Regular.ttf"


def _wide(char: str) -> bool:
    # From Hangul Jamo up: glyphs DejaVu Sans lacks, drawn about twice as wide as Latin.
    return ord(char) >= 0x1100


@lru_cache(maxsize=1)
def _hangul_font() -> str | None:
    from matplotlib import font_manager

    try:
        font_manager.fontManager.addfont(BUNDLED_HANGUL_FONT)
        return font_manager.FontProperties(fname=BUNDLED_HANGUL_FONT).get_name()
    except (OSError, RuntimeError):
        pass
    installed = {font.name for font in font_manager.fontManager.ttflist}
    return next((name for name in HANGUL_FONTS if name in installed), None)


def _render_panels(path: Path, title: str, panels: dict[str, list[tuple[int, int, float]]],
                   legend: list[tuple[str, str]] | None = None, max_cols: int = 6,
                   plain_title: str | None = None) -> PublicFile:
    """``title`` names the file; without a Hangul font a title with Hangul is drawn as ``plain_title``, not boxes."""
    import math

    import numpy as np
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.colors import ListedColormap
    from matplotlib.figure import Figure
    from matplotlib.patches import Patch

    count = max(len(panels), 1)
    cols = min(count, max_cols)
    rows = math.ceil(count / cols)
    legend_rows = math.ceil(len(legend) / 3) if legend else 0
    wide = any(_wide(char) for char in title)
    font = _hangul_font() if wide else None
    drawn = title if not wide or font else (plain_title or title)
    width = sum(2 if _wide(char) else 1 for char in drawn)
    figure = Figure(figsize=(max(2.6 * cols, 7.8 if legend else 0, 0.1 * width), 2.8 * rows + 0.22 * legend_rows),
                    dpi=110)
    shading = dict(cmap="RdYlGn_r", vmin=0, vmax=1)
    if legend:
        shading = dict(cmap=ListedColormap([color for _, color in legend]), vmin=-0.5, vmax=len(legend) - 0.5)
    FigureCanvasAgg(figure)
    for index, (label, cells) in enumerate(panels.items()):
        axis = figure.add_subplot(rows, cols, index + 1)
        r = [c[0] for c in cells]
        c = [c[1] for c in cells]
        grid = np.full((max(r) - min(r) + 1, max(c) - min(c) + 1), np.nan)
        for row, col, value in cells:
            grid[row - min(r), col - min(c)] = value
        axis.imshow(grid, interpolation="nearest", **shading)
        axis.set_title(label, fontsize=8)
        axis.set_xticks([])
        axis.set_yticks([])
    figure.suptitle(drawn, fontsize=10, parse_math=False, **({"fontfamily": ["DejaVu Sans", font]} if font else {}))
    if legend:
        figure.legend(handles=[Patch(color=color, label=label) for label, color in legend],
                      loc="lower center", ncol=3, fontsize=7, frameon=False)
    figure.tight_layout(rect=(0, 0.22 * legend_rows / figure.get_figheight(), 1, 1 - 0.3 / figure.get_figheight()))
    figure.savefig(path, format="png")
    return PublicFile(title, "image/png", "wafer-map", path)


def _copy_panels(source, destination: Path) -> None:
    if isinstance(source, (str, Path)):
        shutil.copyfile(source, destination)
        return
    try:
        with destination.open("wb") as out:
            shutil.copyfileobj(source, out)
    finally:
        source.close()


def write_manifest(directory: Path, obs: Observation, files: list[PublicFile]) -> list[dict]:
    """Assign ``<result_id>.<NN>`` in ``files`` order, store matrix sidecars, then publish ``artifacts.json``
    with one atomic replace as the last step: until then the API does not see the result at all."""
    entries = []
    for number, file in enumerate(files, 1):
        ref = artifact_ref(obs.result_id, obs.session_id, number, file)
        panels = None
        if file.matrix_panels is not None:
            panels = f"{number:02d}.matrix-panels.deflate"
            _copy_panels(file.matrix_panels, directory / panels)
        entries.append({"ref": ref, "relative_path": file.path.name, "matrix_panels_path": panels,
                        "table_id": file.table_id})
    temp = directory / f".{MANIFEST}.tmp"
    temp.write_text(json.dumps({"version": MANIFEST_VERSION, "files": entries}, ensure_ascii=False),
                    encoding="utf-8")
    os.replace(temp, directory / MANIFEST)
    return entries


def is_wafer_map(tool_name: str, refs: list[dict]) -> bool:
    """The refs decide, whichever tool drew them: a report's BIN maps belong in the gallery like any other map."""
    return any(ref["kind"] in MAP_KINDS for ref in refs)


def csv_artifact_ids(entries: list[dict]) -> dict[str, str]:
    return {entry["table_id"]: entry["ref"]["artifact_id"] for entry in entries if entry.get("table_id")}


def model_view(obs: Observation, csv_paths: dict[str, Path], entries: list[dict], directory: Path) -> dict:
    """What the model sees: summary, scope, table previews with full-CSV paths (and CSV artifact ids),
    the map/report artifact markdown. CSV downloads stay out of ``artifact_refs`` so the model pastes maps."""
    scope = dict(obs.scope)
    scope.pop("table_projections", None)
    if "bin_fail_colors" in scope:  # the code lists are for the PNG renderer, not the model
        colors = {k: v for k, v in scope["bin_fail_colors"].items() if k != "codes"}
        counts = colors.get("die_counts", {})
        colors["fails"] = {name: fail for name, fail in colors["fails"].items() if name in counts}
        scope["bin_fail_colors"] = colors
    csv_ids = csv_artifact_ids(entries)
    tables = []
    for ref in obs.tables:
        limit = 25 if ref.total_rows <= 25 else 10
        preview = list(_head(_read_jsonl(directory / f"{_slug(ref.table_id)}.jsonl"), limit))
        tables.append({**ref.__dict__, "preview_rows": preview, "truncated": ref.total_rows > len(preview),
                       "csv_path": str(csv_paths[ref.table_id].resolve()), "csv_artifact_id": csv_ids[ref.table_id]})
    refs = [entry["ref"] for entry in entries if not entry.get("table_id")]
    return {"result_id": obs.result_id, "session_id": obs.session_id, "tool_name": obs.tool_name,
            "status": obs.status, "summary": obs.summary[:1200], "source_result_ids": obs.source_result_ids,
            "scope": scope, "tables": tables, "artifact_refs": refs, "is_wafer_map": is_wafer_map(obs.tool_name, refs),
            "result_dir": str(directory.resolve())}


def _head(iterable, limit):
    for index, item in enumerate(iterable):
        if index >= limit:
            return
        yield item


def publish(store: LocalResultStore, *, session_id: str, run_id: str, tool_name: str, result: Any,
            result_id: str) -> dict:
    obs, csv_paths = store.save(session_id=session_id, run_id=run_id, tool_name=tool_name,
                                status=result.status or "success", summary=result.summary, scope=result.scope,
                                source_result_ids=result.source_result_ids, tables=result.tables,
                                result_id=result_id)
    directory = store.root / obs.result_id
    html = write_artifacts(directory, result.artifacts, tool_name)
    pngs = render_wafer_pngs(directory, obs) if tool_name == "load_wafer_maps" else []
    csvs = [PublicFile(f"{ref.title} (CSV)", "text/csv", "file", csv_paths[ref.table_id], table_id=ref.table_id)
            for ref in obs.tables]
    entries = write_manifest(directory, obs, pngs + html + csvs)
    return model_view(obs, csv_paths, entries, directory)
