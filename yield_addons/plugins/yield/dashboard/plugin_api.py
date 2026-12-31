"""Yield dashboard API, mounted by Hermes under ``/api/plugins/yield/`` inside one employee's dashboard.

Read-only views of the results the yield tools published (``results.publish``): product codes, the
results of a stored session, table pages, artifact files and packed matrix-panel byte ranges.
Two parts change user data, and the router checks Origin on those methods. ``/wafer-items`` lists the wafers
this employee registered in chat (``wafer_items.py``) with their maps: rename, delete, unregister.
``/learning/pending`` lists the skill and memory writes Hermes staged for approval: approve, reject.
``/results/{id}/wafers`` writes one derived cache, ``wafer_tiles.*``, inside the result's own directory when the
result was published without it.

Isolation: each employee has a dashboard of their own, so this process only sees that employee's
results root and ``state.db``. On top of that every result is served only when its ``meta.session_id``
equals the requested stored session id exactly and that session exists in this ``state.db``; anything
else, including traversal and symlink escapes, is 404, so another employee's ids reveal nothing.
Results without the versioned ``artifacts.json`` (older ``file://`` results) are not served.
"""
from __future__ import annotations

import asyncio
import functools
import importlib
import importlib.util
import json
import re
import sqlite3
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from pydantic import BaseModel

router = APIRouter()

PLUGIN_DIR = Path(__file__).resolve().parent.parent
RESULT_ID = re.compile(r"[0-9a-f]{32}")
ARTIFACT_ID = re.compile(r"([0-9a-f]{32})\.[0-9]{2,3}")
MAX_PANEL_SLICE = 1024 * 1024
MAX_LINEAGE_HOPS = 20
LINE_MARK_STRIDE = 256
INLINE_MIMES = {"text/html", "image/png", "image/jpeg"}
HTML_CSP = ("sandbox allow-scripts; frame-ancestors 'self'; object-src 'none'; base-uri 'none'; "
            "form-action 'none'")
# WADS report originals are static documents: no script at all, images only from data: URIs.
SCRIPT_FREE_HTML_CSP = ("sandbox; default-src 'none'; img-src data:; style-src 'unsafe-inline'; "
                        "frame-ancestors 'self'; base-uri 'none'; form-action 'none'")
HTML_CSP_BY_KIND = {"wads-report": SCRIPT_FREE_HTML_CSP}
PRIVATE = {"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"}
MAP_WORKERS = ThreadPoolExecutor(max_workers=2, thread_name_prefix="yield-item-maps")  # slow maps starve nothing else
TILES_LOCK = threading.Lock()  # sidecar builds are rare: one at a time is enough
PENDING_ID = re.compile(r"[0-9a-f]{8}")
MAX_PREVIEW_CHARS = 20_000
LEARNING_LOCK = threading.Lock()  # one decision at a time: a double click must not apply a record twice


@functools.cache
def _plugin_module(name: str):
    """A module of the yield plugin package (``hermes_plugins.yield``), loaded the way Hermes and
    run_tool.py load it: this file is imported on its own, outside the package."""
    spec = importlib.util.spec_from_file_location("yield_run_tool", PLUGIN_DIR / "run_tool.py")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    runner.load_plugin()
    return importlib.import_module(f"hermes_plugins.yield.{name}")


def _results():
    return _plugin_module("results")


def _not_found() -> HTTPException:
    return HTTPException(status_code=404, detail="Not found")


def _within(path: Path, root: Path) -> Path:
    """``path`` resolved, when it is a file inside ``root`` (symlinks followed); else 404."""
    resolved = path.resolve()
    if not resolved.is_relative_to(root) or not resolved.is_file():
        raise _not_found()
    return resolved


class Sessions:
    """This employee's stored sessions (exact id lookups only: no title or prefix resolution)."""

    def __init__(self):
        from hermes_constants import get_hermes_home
        from hermes_state import SessionDB

        path = get_hermes_home() / "state.db"
        if not path.is_file():
            raise _not_found()
        try:
            self.db = SessionDB(db_path=path, read_only=True)
        except sqlite3.Error as exc:
            raise HTTPException(status_code=503, detail="Session store unavailable") from exc

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.db.close()

    def get(self, session_id: str) -> dict | None:
        try:
            return self.db.get_session(session_id)
        except sqlite3.Error as exc:
            raise HTTPException(status_code=503, detail="Session store unavailable") from exc

    def lineage(self, session_id: str) -> list[str]:
        """``session_id`` and its parent chain (compression splits continue a conversation in a child)."""
        chain, row = [session_id], self.get(session_id)
        if row is None:
            raise _not_found()
        while (parent := row.get("parent_session_id")) and parent not in chain and len(chain) <= MAX_LINEAGE_HOPS:
            row = self.get(parent)
            if row is None:
                break
            chain.append(parent)
        return chain


@functools.lru_cache(maxsize=64)
def line_marks(path: str, mtime_ns: int, size: int) -> tuple[int, ...]:
    """Byte offset of every ``LINE_MARK_STRIDE``-th line of a table's JSONL, computed once per file version
    (published tables never change; the mtime/size key drops a stale index anyway). Paged full-table reads
    then cost one seek plus at most a stride of skipped lines instead of a rescan from line 0."""
    marks, position = [], 0
    with open(path, "rb") as lines:
        for index, line in enumerate(lines):
            if index % LINE_MARK_STRIDE == 0:
                marks.append(position)
            position += len(line)
    return tuple(marks)


class Result:
    """One published result: its directory, ``meta.json`` and ``artifacts.json``."""

    def __init__(self, root: Path, result_id: str):
        if not RESULT_ID.fullmatch(result_id):
            raise _not_found()
        self.directory = (root / result_id).resolve()
        if self.directory.parent != root:
            raise _not_found()
        meta_path = _within(self.directory / "meta.json", self.directory)
        manifest_path = _within(self.directory / _results().MANIFEST, self.directory)
        try:
            self.meta = json.loads(meta_path.read_text(encoding="utf-8"))
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            published = manifest["version"] == _results().MANIFEST_VERSION and self.meta["result_id"] == result_id
            self.files = manifest["files"]
        except (ValueError, KeyError, TypeError) as exc:  # unreadable or foreign files are not a result
            raise _not_found() from exc
        if not published:
            raise _not_found()
        self.mtime = meta_path.stat().st_mtime

    def entry(self, artifact_id: str) -> dict:
        for entry in self.files:
            if entry["ref"]["artifact_id"] == artifact_id:
                return entry
        raise _not_found()

    def file(self, name: str | None) -> Path:
        if not name:
            raise _not_found()
        return _within(self.directory / name, self.directory)

    def summary(self) -> dict:
        refs = [entry["ref"] for entry in self.files]
        csv_ids = _results().csv_artifact_ids(self.files)
        tables = [{**table, "csv_artifact_id": csv_ids.get(table["table_id"])} for table in self.meta["tables"]]
        keys = ("result_id", "session_id", "run_id", "tool_name", "status", "summary", "scope", "source_result_ids")
        return {**{key: self.meta.get(key) for key in keys}, "tables": tables, "artifact_refs": refs,
                "is_wafer_map": _results().is_wafer_map(self.meta.get("tool_name"), refs)}

    def page(self, table_id: str, offset: int, limit: int) -> dict:
        table = next((t for t in self.meta["tables"] if t["table_id"] == table_id), None)
        if table is None:
            raise _not_found()
        path = self.file(f"{_results()._slug(table_id)}.jsonl")
        stat = path.stat()
        marks = line_marks(str(path), stat.st_mtime_ns, stat.st_size)
        rows = []
        with path.open("rb") as lines:
            index = 0
            if marks:  # jump to the last indexed line at or before ``offset``
                mark = min(offset // LINE_MARK_STRIDE, len(marks) - 1)
                lines.seek(marks[mark])
                index = mark * LINE_MARK_STRIDE
            for line in lines:
                if index >= offset + limit:
                    break
                if index >= offset:
                    rows.append(json.loads(line))
                index += 1
        total = table["total_rows"]
        return {"result_id": self.meta["result_id"], "table_id": table_id, "title": table["title"],
                "columns": table["columns"], "units": table.get("units") or {}, "rows": rows, "offset": offset,
                "total_rows": total, "complete": table["complete"], "missing_reason": table.get("missing_reason"),
                "truncated": offset > 0 or offset + len(rows) < total, "scope": self.meta.get("scope") or {}}

    def wafers(self, offset: int, limit: int) -> dict:
        """One page of per-wafer tiles, in display order. 404 for a result without individual wafer maps."""
        table = next((t for t in self.meta["tables"] if t["table_id"] == "wafer_map_dies"), None)
        if table is None or not table["total_rows"]:
            raise _not_found()
        tiles = _plugin_module("wafer_tiles")
        head = tiles.header(self.directory)
        if head is None:
            self.file(tiles.DIES)
            with TILES_LOCK:
                head = tiles.header(self.directory) or tiles.build(self.directory, self.meta.get("scope") or {})
        if head is None:
            raise _not_found()
        self.file(tiles.HEADER)
        self.file(tiles.TILES)
        rows = tiles.page(self.directory, offset, limit)
        return {"result_id": self.meta["result_id"], "session_id": self.meta["session_id"], "total": head["total"],
                "offset": offset, "limit": limit, "color_mode": head["color_mode"], "legend": head["legend"],
                "wafers": [dict(row, index=offset + i) for i, row in enumerate(rows)]}


def _root() -> Path:
    """The results root the tools write to (``results.results_root``, read per request), resolved. The
    workspace that holds it is resolved on its own first and stays the boundary: a ``yield_results``
    symlink or junction pointing outside the employee's workspace is 404, never followed."""
    root = _results().results_root()
    workspace = root.parent.resolve()
    resolved = root.resolve()
    if not resolved.is_relative_to(workspace):
        raise _not_found()
    return resolved


def owned_result(result_id: str, session_id: str) -> Result:
    """The result, when ``session_id`` is its exact owning session and that session is this employee's."""
    result = Result(_root(), result_id)
    if result.meta.get("session_id") != session_id:
        raise _not_found()
    with Sessions() as sessions:
        if sessions.get(session_id) is None:
            raise _not_found()
    return result


def session_results(session_id: str) -> dict:
    with Sessions() as sessions:
        lineage = set(sessions.lineage(session_id))
    root = _root()
    found = []
    for manifest in root.glob(f"*/{_results().MANIFEST}"):
        try:
            result = Result(root, manifest.parent.name)
        except HTTPException:
            continue
        if result.meta.get("session_id") in lineage:
            found.append(result)
    found.sort(key=lambda r: (r.mtime, r.meta["result_id"]))
    return {"session_id": session_id, "results": [r.summary() for r in found]}


def _disposition(ref: dict, download: bool) -> str:
    name = ref["filename"]
    fallback = re.sub(r'[^A-Za-z0-9._-]', "_", name.encode("ascii", "replace").decode("ascii")) or "download"
    kind = "inline" if ref["mime"] in INLINE_MIMES and not download else "attachment"
    return f"{kind}; filename=\"{fallback}\"; filename*=UTF-8''{quote(name, safe='')}"


@router.get("/products")
async def products():
    from_data = _plugin_module("tools.yield_report_data")
    try:
        codes = await asyncio.to_thread(from_data.fetch_product_codes)
    except Exception as exc:  # health: allow BLE001 -- any Oracle/driver failure means the catalog is unavailable
        raise HTTPException(status_code=503, detail="Product catalog unavailable") from exc
    trimmed = (str(code).strip() for code in codes if code is not None)
    return {"products": list(dict.fromkeys(code for code in trimmed if code))}


@router.get("/sessions/{session_id}")
async def session_listing(session_id: str):
    return await asyncio.to_thread(session_results, session_id)


@router.get("/results/{result_id}")
async def result(result_id: str, session_id: str, table_id: str | None = None,
                 offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=1000)):
    found = await asyncio.to_thread(owned_result, result_id, session_id)
    if table_id is None:
        return found.summary()
    return await asyncio.to_thread(found.page, table_id, offset, limit)


@router.get("/results/{result_id}/wafers")
async def result_wafers(result_id: str, session_id: str,
                        offset: int = Query(0, ge=0), limit: int = Query(24, ge=1, le=60)):
    found = await asyncio.to_thread(owned_result, result_id, session_id)
    try:
        body = await asyncio.to_thread(found.wafers, offset, limit)
    except OSError as exc:  # the sidecar cannot be written, e.g. a read-only results root
        raise _not_found() from exc
    return JSONResponse(body, headers=PRIVATE)


@router.api_route("/artifacts/{artifact_id}", methods=["GET", "HEAD"])
async def artifact(artifact_id: str, session_id: str, request: Request, download: int = Query(0, ge=0, le=1)):
    match = ARTIFACT_ID.fullmatch(artifact_id)
    if not match:
        raise _not_found()
    found = await asyncio.to_thread(owned_result, match.group(1), session_id)
    entry = found.entry(artifact_id)
    path = found.file(entry["relative_path"])
    ref = entry["ref"]
    headers = {**PRIVATE, "Content-Disposition": _disposition(ref, bool(download))}
    if ref["mime"] == "text/html":
        headers["Content-Security-Policy"] = HTML_CSP_BY_KIND.get(ref.get("kind"), HTML_CSP)
    if request.method == "HEAD":
        headers["Content-Length"] = str(path.stat().st_size)
        return Response(b"", media_type=ref["mime"], headers=headers)
    return FileResponse(path, media_type=ref["mime"], headers=headers)


@router.get("/artifacts/{artifact_id}/matrix-panels")
async def matrix_panels(artifact_id: str, session_id: str, offset: int, length: int):
    match = ARTIFACT_ID.fullmatch(artifact_id)
    if not match:
        raise _not_found()
    found = await asyncio.to_thread(owned_result, match.group(1), session_id)
    path = found.file(found.entry(artifact_id).get("matrix_panels_path"))
    if offset < 0 or not 1 <= length <= MAX_PANEL_SLICE or offset + length > path.stat().st_size:
        raise HTTPException(status_code=416, detail="Invalid matrix panel range")
    with path.open("rb") as panels:
        panels.seek(offset)
        data = panels.read(length)
    return Response(data, media_type="application/octet-stream",
                    headers={**PRIVATE, "Content-Length": str(length)})


class ItemTitle(BaseModel):
    title: str


async def _wafer_items(action: str, *args):
    """``wafer_items.<action>(*args)`` off the event loop, its failures as HTTP errors."""
    store = _plugin_module("wafer_items")
    try:
        return await asyncio.to_thread(getattr(store, action), *args)
    except LookupError as exc:
        raise _not_found() from exc
    except store.TitleTaken as exc:
        raise HTTPException(status_code=409, detail="같은 이름의 불량 항목이 이미 있습니다.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="이름은 1~100자로 입력해 주세요.") from exc
    except sqlite3.Error as exc:
        raise HTTPException(status_code=503, detail="Wafer item store unavailable") from exc


@router.get("/wafer-items")
async def wafer_items():
    return JSONResponse({"items": await _wafer_items("list_items")}, headers=PRIVATE)


@router.patch("/wafer-items/{item_id}")
async def rename_wafer_item(item_id: str, body: ItemTitle):
    return JSONResponse(await _wafer_items("rename_item", item_id, body.title), headers=PRIVATE)


@router.delete("/wafer-items/{item_id}")
async def delete_wafer_item(item_id: str):
    await _wafer_items("delete_item", item_id)
    return JSONResponse({"deleted": True}, headers=PRIVATE)


@router.delete("/wafer-items/{item_id}/wafers/{seq}")
async def unregister_wafer(item_id: str, seq: int):
    return JSONResponse({"item": await _wafer_items("remove_member", item_id, seq)}, headers=PRIVATE)


@router.get("/wafer-items/{item_id}/maps")
async def wafer_item_maps(item_id: str, limit: int = Query(24, ge=1, le=60), offset: int = Query(0, ge=0)):
    """Always 200 for a saved item: a wafer whose map cannot be read now says so in its own ``status``."""
    item = await _wafer_items("saved_item", item_id)
    maps = _plugin_module("wafer_item_maps")
    query = item["wafers"][offset:offset + limit], item["oper"], maps.cache_dir()
    loading = asyncio.get_running_loop().run_in_executor(MAP_WORKERS, maps.load_maps, *query)
    try:
        wafers, source = await asyncio.wait_for(loading, maps.REQUEST_TIMEOUT_S)
    except TimeoutError:  # the worker goes on and fills the cache for the next request
        wafers, source = await asyncio.to_thread(maps.cached_maps, *query), maps.SOURCE_TIMEOUT
    return JSONResponse({"item_id": item["id"], "total": len(item["wafers"]), "offset": offset, "source": source,
                         "wafers": wafers}, headers=PRIVATE)


def _as_replayed(op: dict) -> dict:
    """``patch`` with ``content`` replays as a full rewrite; Hermes' diff would call it a failing patch."""
    return {**op, "action": "edit"} if op.get("action") == "patch" and op.get("content") else op


def _memory_preview(op: dict) -> str:
    """One memory op as diff lines. ``matched_entry`` is the whole entry approval is pinned to."""
    action, entry = op.get("action"), op.get("matched_entry")
    old, new = op.get("old_text") or "", op.get("content") or op.get("new_text") or ""
    if action == "patch":
        lines = [f"  {entry}"] if entry else []
        return "\n".join([*lines, f"- {old}", f"+ {new}"])
    lines = [f"- {entry or old}"] if action in ("remove", "replace") else []
    return "\n".join(lines if action == "remove" else [*lines, f"+ {new}"])


def _pending_item(record: dict) -> dict:
    from tools import write_approval as wa

    payload = record["payload"]
    batch = payload.get("action") == "batch"
    if record["subsystem"] == wa.SKILLS:
        payload = {**payload, "operations": [_as_replayed(op) for op in payload["operations"]]} if batch \
            else _as_replayed(payload)
        names = [op.get("name") or "" for op in payload["operations"]] if batch else [payload["name"]]
        target = ", ".join(dict.fromkeys(names))
        preview = wa.skill_pending_diff({"payload": payload})
    else:
        target = payload["target"]
        preview = "\n".join(map(_memory_preview, payload["operations"] if batch else [payload]))
    return {**{key: record[key] for key in ("id", "subsystem", "origin", "created_at", "summary")},
            "action": payload["action"], "target": target, "preview": preview[:MAX_PREVIEW_CHARS],
            "preview_truncated": len(preview) > MAX_PREVIEW_CHARS}


def pending_learning() -> dict:
    from tools import write_approval as wa

    subsystems = (wa.SKILLS, wa.MEMORY)
    records = [record for subsystem in subsystems for record in wa.list_pending(subsystem)]
    return {"gates": {subsystem: wa.write_approval_enabled(subsystem) for subsystem in subsystems},
            "items": [_pending_item(record) for record in sorted(records, key=lambda r: r["created_at"])]}


def _check_pending_id(subsystem: str, pending_id: str) -> None:
    """Both parts name a file under ``pending/``, so nothing but a known store and a Hermes id gets there."""
    if subsystem not in ("skills", "memory") or not PENDING_ID.fullmatch(pending_id):
        raise _not_found()


def approve_pending(subsystem: str, pending_id: str) -> None:
    """Replay the staged write, then drop its record. A replay that fails keeps the record (409)."""
    from tools import write_approval as wa

    _check_pending_id(subsystem, pending_id)
    with LEARNING_LOCK:
        record = wa.get_pending(subsystem, pending_id)
        if record is None:
            raise _not_found()
        if subsystem == wa.SKILLS:
            from tools.skill_manager_tool import apply_skill_pending
            result = json.loads(apply_skill_pending(record["payload"]))
        else:
            from tools.memory_tool import apply_memory_pending, load_on_disk_store
            result = apply_memory_pending(record["payload"], load_on_disk_store())
        if not result.get("success"):
            raise HTTPException(status_code=409, detail=str(result.get("error") or "apply failed"))
        wa.discard_pending(subsystem, pending_id)


def reject_pending(subsystem: str, pending_id: str) -> None:
    from tools import write_approval as wa

    _check_pending_id(subsystem, pending_id)
    with LEARNING_LOCK:
        if not wa.discard_pending(subsystem, pending_id):
            raise _not_found()


@router.get("/learning/pending")
async def learning_pending():
    return JSONResponse(await asyncio.to_thread(pending_learning), headers=PRIVATE)


@router.post("/learning/pending/{subsystem}/{pending_id}/approve")
async def approve_learning(subsystem: str, pending_id: str):
    await asyncio.to_thread(approve_pending, subsystem, pending_id)
    return JSONResponse({"approved": True}, headers=PRIVATE)


@router.post("/learning/pending/{subsystem}/{pending_id}/reject")
async def reject_learning(subsystem: str, pending_id: str):
    await asyncio.to_thread(reject_pending, subsystem, pending_id)
    return JSONResponse({"rejected": True}, headers=PRIVATE)
