"""Saved LOT/wafer items (불량 등 사용자가 이름 붙인 wafer 묶음), ported from yield-agent's web_kanban.

Each employee's dashboard runs with its own HERMES_HOME (router.py), so the store under get_hermes_home()
is that employee's alone. The tools keep the kanban_create/kanban_comment/kanban_list names because the
Y-Agent screen draws a wafer card from those results (yagent_frontend/.../wafer-item-card.tsx).
The functions after ``handle`` serve the 불량 웨이퍼 menu (dashboard/plugin_api.py) and are not model tools.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import closing
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from typing import Annotated

from pydantic import Field, ValidationError

from .tools.process_names import ProcessName, canonical_process
from .tools.types import Contract


class Pair(Contract):
    """The exact LOT/wafer pairs are the item; the product needs no saving (a LOT ID once landed there)."""

    lot_id: str = Field(min_length=1, max_length=100, description="Exact DF_BIN_JSON.LOT_ID.")
    wf_ids: list[Annotated[int, Field(strict=True, ge=0)]] = Field(min_length=1, max_length=100)


class Create(Contract):
    title: str = Field(min_length=1, max_length=100, description="Item name, e.g. 불량 or the name the user gave.")
    wafer_groups: list[Pair] = Field(min_length=1, max_length=100)
    oper: ProcessName | None = Field(default=None, min_length=1, max_length=100,
                                     description="Exact DF_BIN_JSON.OPER_DET_DESC the wafers were viewed with, if known.")


class Comment(Contract):
    task_id: str = Field(min_length=1, max_length=100)
    wafer_groups: list[Pair] = Field(min_length=1, max_length=100)


class ListItems(Contract):
    title: str | None = Field(default=None, description="Exact item name, if known.")


TOOLS = {
    "kanban_create": (Create, "Save a named group of exact LOT/wafer pairs (e.g. wafers the user calls 불량) as a "
                      "personal item that stays available in later chats. An existing item with the same title gets "
                      "the wafers added. Pass oper when known."),
    "kanban_comment": (Comment, "Add exact LOT/wafer pairs to a saved item by its id."),
    "kanban_list": (ListItems, "Find saved wafer items across chats: id, title, wafer count, oper. "
                    "Show an item's maps with load_wafer_maps(wafer_item_id=id)."),
}


SCHEMA = (
    "CREATE TABLE IF NOT EXISTS items (id TEXT PRIMARY KEY, title TEXT NOT NULL, title_key TEXT UNIQUE NOT NULL,"
    " oper TEXT);"
    "CREATE TABLE IF NOT EXISTS members (item_id TEXT NOT NULL, lot_id TEXT NOT NULL, wf_id INTEGER NOT NULL,"
    " seq INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, UNIQUE (item_id, lot_id, wf_id));")


class TitleTaken(ValueError):
    """Another item already has this title."""


def store_path() -> Path:
    from hermes_constants import get_hermes_home

    return get_hermes_home() / "yield" / "wafer_items.db"


def _add_created_at(conn):
    """Stores made before registration times were kept: their wafers stay NULL, the true time is unknown."""
    if "created_at" in {row["name"] for row in conn.execute("PRAGMA table_info(members)")}:
        return
    try:
        conn.execute("ALTER TABLE members ADD COLUMN created_at TEXT")
    except sqlite3.OperationalError as exc:  # the agent and the dashboard can open an old store at the same moment
        if "duplicate column name" not in str(exc):
            raise


def _title_key(title: str) -> str:
    return title.strip().casefold()


def _connect():
    path = store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    _add_created_at(conn)
    return conn


def _groups(title, pairs):
    by_lot: dict[str, list[int]] = {}
    for lot, wf in pairs:
        by_lot.setdefault(lot, []).append(wf)
    return [dict(label=title, lot_id=lot, wf_ids=wfs) for lot, wfs in by_lot.items()]


def _item(conn, item_id, added=()):
    row = conn.execute("SELECT id, title, oper FROM items WHERE id=?", (item_id,)).fetchone()
    if row is None:
        raise LookupError(f"No saved wafer item {item_id!r}.")
    pairs = [(r["lot_id"], r["wf_id"]) for r in
             conn.execute("SELECT lot_id, wf_id FROM members WHERE item_id=? ORDER BY seq", (item_id,))]
    return dict(id=row["id"], title=row["title"], oper=row["oper"], wafer_count=len(pairs),
                wafer_groups=_groups(row["title"], pairs), added_wafer_groups=_groups(row["title"], added))


def read_item(item_id: str) -> dict:
    if not store_path().is_file():
        raise LookupError(f"No saved wafer item {item_id!r}.")
    with closing(_connect()) as conn:
        return _item(conn, item_id)


def _add(conn, item_id, groups):
    added, now = [], datetime.now(UTC).isoformat(timespec="seconds")
    for group in groups:
        for wf in group.wf_ids:
            if conn.execute("INSERT OR IGNORE INTO members (item_id, lot_id, wf_id, created_at) VALUES (?, ?, ?, ?)",
                            (item_id, group.lot_id, wf, now)).rowcount:
                added.append((group.lot_id, wf))
    return _item(conn, item_id, added)


def _create(conn, cmd: Create):
    key = _title_key(cmd.title)
    row = conn.execute("SELECT id, oper FROM items WHERE title_key=?", (key,)).fetchone()
    if row is None:
        item_id = "t_" + uuid.uuid4().hex[:8]
        conn.execute("INSERT INTO items VALUES (?, ?, ?, ?)", (item_id, cmd.title.strip(), key, cmd.oper))
    else:
        item_id = row["id"]
        if cmd.oper is not None and row["oper"] is not None and cmd.oper != canonical_process(row["oper"]):
            raise ValueError(f"Item {cmd.title!r} is saved with oper={row['oper']!r}; use another title.")
        conn.execute("UPDATE items SET oper=COALESCE(oper, ?) WHERE id=?", (cmd.oper, item_id))
    return _add(conn, item_id, cmd.wafer_groups)


def _list(conn, cmd: ListItems):
    where, binds = ("WHERE title_key=?", (_title_key(cmd.title),)) if cmd.title else ("", ())
    items = [_item(conn, row["id"]) for row in conn.execute(f"SELECT id FROM items {where} ORDER BY rowid DESC", binds)]
    return dict(status="success", items=[{k: v for k, v in item.items() if k != "added_wafer_groups"} for item in items])


def handle(name, args, **_):
    model, _ = TOOLS[name]
    try:
        cmd = model.model_validate(args)
        with closing(_connect()) as conn, conn:
            if isinstance(cmd, ListItems):
                result = _list(conn, cmd)
            else:
                item = _create(conn, cmd) if isinstance(cmd, Create) else _add(conn, _item(conn, cmd.task_id)["id"], cmd.wafer_groups)
                result = dict(status="success", task_id=item["id"], wafer_item=item)
    except (ValidationError, ValueError, LookupError) as exc:
        result = dict(status="error", error=str(exc))
    return json.dumps(result, ensure_ascii=False)


def _dashboard_item(conn, item_id) -> dict:
    """The menu's view of an item: wafers newest first, ``seq`` their stable id, ``order`` their rank in the item."""
    item = conn.execute("SELECT id, title, oper FROM items WHERE id=?", (item_id,)).fetchone()
    if item is None:
        raise LookupError(f"No saved wafer item {item_id!r}.")
    rows = conn.execute("SELECT seq, lot_id, wf_id, created_at FROM members WHERE item_id=? ORDER BY seq DESC",
                        (item_id,)).fetchall()
    wafers = [dict(seq=row["seq"], order=len(rows) - i, lot_id=row["lot_id"], wf_id=row["wf_id"],
                   registered_at=row["created_at"]) for i, row in enumerate(rows)]
    return dict(id=item["id"], title=item["title"], oper=item["oper"],
                last_registered_at=max((w["registered_at"] for w in wafers if w["registered_at"]), default=None),
                wafers=wafers)


def _open_store():
    if not store_path().is_file():
        raise LookupError("No saved wafer items.")
    return closing(_connect())


def list_items() -> list[dict]:
    """Every item, the one that received a wafer last first."""
    if not store_path().is_file():
        return []
    with _open_store() as conn:
        ids = conn.execute("SELECT item_id FROM members JOIN items ON items.id = item_id "
                           "GROUP BY item_id ORDER BY MAX(seq) DESC").fetchall()
        return [_dashboard_item(conn, row["item_id"]) for row in ids]


def saved_item(item_id: str) -> dict:
    with _open_store() as conn:
        return _dashboard_item(conn, item_id)


def rename_item(item_id: str, title: str) -> dict:
    title = title.strip()
    if not 1 <= len(title) <= 100:
        raise ValueError("Item title must be 1 to 100 characters.")
    with _open_store() as conn, conn:
        try:
            conn.execute("UPDATE items SET title=?, title_key=? WHERE id=?", (title, _title_key(title), item_id))
        except sqlite3.IntegrityError as exc:
            raise TitleTaken(title) from exc
        return _dashboard_item(conn, item_id)


def delete_item(item_id: str) -> None:
    with _open_store() as conn, conn:
        conn.execute("DELETE FROM members WHERE item_id=?", (item_id,))
        if not conn.execute("DELETE FROM items WHERE id=?", (item_id,)).rowcount:
            raise LookupError(f"No saved wafer item {item_id!r}.")


def remove_member(item_id: str, seq: int) -> dict | None:
    """The item without that wafer, or None: an item never stays empty, so its last wafer takes it along."""
    with _open_store() as conn, conn:
        if not conn.execute("DELETE FROM members WHERE item_id=? AND seq=?", (item_id, seq)).rowcount:
            raise LookupError(f"No wafer {seq} in saved wafer item {item_id!r}.")
        if conn.execute("DELETE FROM items WHERE id=? AND NOT EXISTS (SELECT 1 FROM members WHERE item_id=items.id)",
                        (item_id,)).rowcount:
            return None
        return _dashboard_item(conn, item_id)


def register(ctx, toolset):
    for name, (model, description) in TOOLS.items():
        schema = dict(name=name, description=description, parameters=model.model_json_schema())
        ctx.register_tool(name=name, toolset=toolset, schema=schema, handler=partial(handle, name),
                          description=description, override=True)
