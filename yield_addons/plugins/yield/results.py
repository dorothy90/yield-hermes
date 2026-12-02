"""Publish vendored-tool results as files under the session working directory.

Replaces the harness result store (MongoDB) with plain files. Each call gets
``<workdir>/yield_results/<result_id>/``: ``meta.json``, one ``<table>.jsonl`` + ``<table>.csv``
per table, and the HTML/PNG artifacts. Later calls in the same session resolve ``result_id``
references (``lot_result_id``, ``report_scope_id``, table memberships) from those files.
"""
from __future__ import annotations

import csv
import json
import re
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from .domain.bin_mapping import PASS_BIN
from .tools.types import ResultTable, StreamedResultTable

RESULTS_DIRNAME = "yield_results"
MAX_PNG_PANELS = 24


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


def write_artifacts(directory: Path, artifacts: list[dict]) -> list[dict]:
    refs = []
    for index, artifact in enumerate(artifacts, 1):
        title = artifact.get("title") or f"artifact {index}"
        path = directory / f"{index:02d}_{_slug(title)}.html"
        path.write_bytes(_artifact_bytes(artifact["data"]))
        refs.append(_ref(title, "text/html", path))
    return refs


def _ref(title: str, mime: str, path: Path) -> dict:
    uri = path.resolve().as_uri()
    markdown = f"![{title}]({uri})" if mime == "image/png" else f"[{title}]({uri})"
    return {"title": title, "mime": mime, "path": str(path.resolve()), "markdown": markdown}


def _read_jsonl(path: Path):
    with path.open(encoding="utf-8") as rows:
        for line in rows:
            yield json.loads(line)


def render_wafer_pngs(directory: Path, obs: Observation) -> list[dict]:
    """Static PNG wafer maps for the die table (pass/fail per die) and the cummap cells (fail rate)."""
    tables = {t.table_id for t in obs.tables if t.total_rows}
    refs = []
    if "wafer_map_dies" in tables:
        panels: dict[str, list[tuple[int, int, float]]] = {}
        for row in _read_jsonl(directory / "wafer_map_dies.jsonl"):
            key = f"{row['lot_id']} / WF {row['wf_id']}"
            if key in panels or len(panels) < MAX_PNG_PANELS:
                panels.setdefault(key, []).append((row["row"], row["col"], 0.0 if row["bin"] == PASS_BIN * 2 else 1.0))
        refs.append(_render_panels(directory / "wafer_binmaps.png", "Wafer bin maps (red = fail)", panels))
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


def _render_panels(path: Path, title: str, panels: dict[str, list[tuple[int, int, float]]]) -> dict:
    import math

    import numpy as np
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    count = max(len(panels), 1)
    cols = min(count, 6)
    rows = math.ceil(count / cols)
    figure = Figure(figsize=(2.6 * cols, 2.8 * rows), dpi=110)
    FigureCanvasAgg(figure)
    for index, (label, cells) in enumerate(panels.items()):
        axis = figure.add_subplot(rows, cols, index + 1)
        r = [c[0] for c in cells]
        c = [c[1] for c in cells]
        grid = np.full((max(r) - min(r) + 1, max(c) - min(c) + 1), np.nan)
        for row, col, value in cells:
            grid[row - min(r), col - min(c)] = value
        axis.imshow(grid, cmap="RdYlGn_r", vmin=0, vmax=1, interpolation="nearest")
        axis.set_title(label, fontsize=8)
        axis.set_xticks([])
        axis.set_yticks([])
    figure.suptitle(title, fontsize=10)
    figure.tight_layout()
    figure.savefig(path, format="png")
    return _ref(title, "image/png", path)


def model_view(obs: Observation, csv_paths: dict[str, Path], artifact_refs: list[dict], directory: Path) -> dict:
    """What the model sees: summary, scope, table previews with full-CSV paths, artifact markdown."""
    scope = dict(obs.scope)
    scope.pop("table_projections", None)
    tables = []
    for ref in obs.tables:
        limit = 25 if ref.total_rows <= 25 else 10
        preview = list(_head(_read_jsonl(directory / f"{_slug(ref.table_id)}.jsonl"), limit))
        tables.append({**ref.__dict__, "preview_rows": preview, "truncated": ref.total_rows > len(preview),
                       "csv_path": str(csv_paths[ref.table_id].resolve())})
    return {"result_id": obs.result_id, "tool_name": obs.tool_name, "status": obs.status,
            "summary": obs.summary[:1200], "source_result_ids": obs.source_result_ids, "scope": scope,
            "tables": tables, "artifact_refs": artifact_refs, "result_dir": str(directory.resolve())}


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
    refs = write_artifacts(directory, result.artifacts)
    if tool_name == "load_wafer_maps":
        refs = render_wafer_pngs(directory, obs) + refs
    return model_view(obs, csv_paths, refs, directory)
