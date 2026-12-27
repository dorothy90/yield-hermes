"""Saved LOT/wafer items (불량 등 사용자가 이름 붙인 wafer 묶음), ported from yield-agent's web_kanban.

Each employee's dashboard runs with its own HERMES_HOME (router.py), so the store under get_hermes_home()
is that employee's alone. The tools keep the kanban_create/kanban_comment/kanban_list names because the
Y-Agent screen draws a wafer card from those results (yagent_frontend/.../wafer-item-card.tsx).
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import closing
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


def store_path() -> Path:
    from hermes_constants import get_hermes_home

    return get_hermes_home() / "yield" / "wafer_items.db"


def _connect():
    path = store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(
        "CREATE TABLE IF NOT EXISTS items (id TEXT PRIMARY KEY, title TEXT NOT NULL, title_key TEXT UNIQUE NOT NULL,"
        " oper TEXT);"
        "CREATE TABLE IF NOT EXISTS members (item_id TEXT NOT NULL, lot_id TEXT NOT NULL, wf_id INTEGER NOT NULL,"
        " seq INTEGER PRIMARY KEY AUTOINCREMENT, UNIQUE (item_id, lot_id, wf_id));")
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
    added = []
    for group in groups:
        for wf in group.wf_ids:
            if conn.execute("INSERT OR IGNORE INTO members (item_id, lot_id, wf_id) VALUES (?, ?, ?)",
                            (item_id, group.lot_id, wf)).rowcount:
                added.append((group.lot_id, wf))
    return _item(conn, item_id, added)


def _create(conn, cmd: Create):
    key = cmd.title.strip().casefold()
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
    where, binds = ("WHERE title_key=?", (cmd.title.strip().casefold(),)) if cmd.title else ("", ())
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


def register(ctx, toolset):
    for name, (model, description) in TOOLS.items():
        schema = dict(name=name, description=description, parameters=model.model_json_schema())
        ctx.register_tool(name=name, toolset=toolset, schema=schema, handler=partial(handle, name),
                          description=description, override=True)
