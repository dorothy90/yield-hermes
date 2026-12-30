"""Bin map and pass/fail counts of each registered wafer, for the 불량 웨이퍼 menu.

``load_wafer_maps`` draws one Plotly page per item, too heavy for one tile per wafer. This reads only the latest
measurement of each wafer and keeps the compact result under the employee's HERMES_HOME, so a wafer seen once is
still shown while Oracle is slow or down. Callers resolve ``cache_dir()`` themselves and pass it in, because
``load_maps`` runs on a worker thread.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import tempfile
import threading
import time
from collections import Counter
from contextlib import closing
from pathlib import Path

from .domain.bin_mapping import PASS_BIN
from .tools.domain_process import safe_error_message
from .tools.load_wafer_maps import (OPER, LoadWaferMapsInput, _configure_cursor, _connection, _filters,
                                    _load_fail_colors, _parse_payload, _text, _time, fail_class)

logger = logging.getLogger(__name__)

CACHE_VERSION = 1
READY_TTL_S = 24 * 3600  # a retest can add a newer measurement
MISSING_TTL_S = 10 * 60  # a wafer may simply not be measured yet
ORACLE_CALL_TIMEOUT_MS = 15_000
REQUEST_TIMEOUT_S = 20
TOP_FAIL_BINS = 5
SOURCE_OK = {"status": "ok", "detail": None}
SOURCE_UNAVAILABLE = {"status": "unavailable", "detail": "맵 원본에 연결하지 못했습니다."}
SOURCE_TIMEOUT = {"status": "timeout", "detail": "맵 조회가 오래 걸리고 있습니다."}

_query_lock = threading.Lock()  # a second request for the same wafers waits for the first one's cache entries


def cache_dir() -> Path:
    from hermes_constants import get_hermes_home

    return get_hermes_home() / "yield" / "wafer_item_maps"


def wafer_stats(row: dict, fail_colors: dict) -> dict | None:
    """Grid (``.`` no die, ``p`` pass, ``f`` fail), counts and top fail bins of one DF_BIN_JSON row; None without dies.

    Bins carry their DF_BIN_SYMBOL_CD_REGEXP fail name when that table covers the product and test, else the raw code."""
    _, cells = _parse_payload(row["map_val_json"])
    if not cells:
        return None
    rows, cols = [cell[0] for cell in cells], [cell[1] for cell in cells]
    min_row, min_col = min(rows), min(cols)
    grid = [["."] * (max(cols) - min_col + 1) for _ in range(max(rows) - min_row + 1)]
    fails = Counter()
    for y, x, left, right in cells:
        code = left + right
        passed = code == PASS_BIN * 2
        grid[y - min_row][x - min_col] = "p" if passed else "f"
        if not passed:
            die = {"bin": code, "lot_cd": row["lot_cd"], "oper": row["oper"]}
            fails[fail_class(die, fail_colors["codes"]) if fail_colors["status"] == "applied" else code] += 1
    fail_count = fails.total()
    top = sorted(fails.items(), key=lambda item: (-item[1], item[0]))[:TOP_FAIL_BINS]
    return dict(oper=row["oper"], lot_cd=row["lot_cd"], end_tm=_time(row["end_tm"]),
                measurement_count=row["measurement_count"], min_row=min_row, min_col=min_col,
                grid=["".join(line) for line in grid], die_count=len(cells), pass_count=len(cells) - fail_count,
                fail_count=fail_count, top_fail_bins=[dict(name=name, count=count) for name, count in top])


def _cache_file(directory: Path, wafer: dict, oper: str | None) -> Path:
    key = json.dumps([CACHE_VERSION, wafer["lot_id"], wafer["wf_id"], oper], ensure_ascii=False)
    return directory / f"{hashlib.sha256(key.encode()).hexdigest()[:32]}.json"


def _read_cache(path: Path) -> tuple[dict | None, bool]:
    """(entry, fresh). An entry whose ``map`` is None says the source had no map for that wafer."""
    try:
        entry = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return None, False
    ttl = READY_TTL_S if entry["map"] else MISSING_TTL_S
    return entry, time.time() - entry["saved_at"] < ttl


def _write_cache(path: Path, wafer_map: dict | None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, suffix=".tmp", delete=False) as file:
        json.dump({"saved_at": time.time(), "map": wafer_map}, file, ensure_ascii=False)
    os.replace(file.name, path)


def cached_maps(wafers: list[dict], oper: str | None, directory: Path) -> list[dict]:
    """Each wafer's state from the cache alone. An expired map is still shown, marked stale."""
    states = []
    for wafer in wafers:
        entry, fresh = _read_cache(_cache_file(directory, wafer, oper))
        wafer_map = entry["map"] if entry else None
        status = "ready" if wafer_map else "missing" if fresh else "unavailable"
        states.append(dict(seq=wafer["seq"], lot_id=wafer["lot_id"], wf_id=wafer["wf_id"], status=status,
                           stale=bool(wafer_map) and not fresh, map=wafer_map))
    return states


def _query(wafers: list[dict], oper: str | None, directory: Path) -> None:
    """Read the latest measurement of each wafer once and cache what the source answered for it."""
    args = LoadWaferMapsInput(oper=oper, all_time=True, wafer_groups=[
        dict(label="map", lot_id=wafer["lot_id"], wf_ids=[wafer["wf_id"]]) for wafer in wafers])
    where, binds = _filters(args)
    latest: dict[tuple[str, int], dict] = {}
    with closing(_connection()) as connection:
        connection.call_timeout = ORACLE_CALL_TIMEOUT_MS
        with closing(connection.cursor()) as cursor:
            _configure_cursor(cursor)
            cursor.execute("SET TRANSACTION READ ONLY")
            cursor.execute(f"SELECT LOT_ID, WF_ID, LOT_CD, {OPER}, END_TM, MAP_VAL_JSON FROM DF_BIN_JSON WHERE {where} "
                           "ORDER BY LOT_ID, WF_ID, END_TM NULLS FIRST, START_TM NULLS FIRST, ROWID", binds)
            for lot_id, wf_id, lot_cd, test, end_tm, payload in cursor:
                key = (str(lot_id), int(wf_id))
                seen = latest[key]["measurement_count"] if key in latest else 0
                latest[key] = dict(lot_cd=lot_cd, oper=test, end_tm=end_tm, map_val_json=_text(payload),
                                   measurement_count=seen + 1)
            # One lookup per product and test: a pair without fail names must not take them from the others.
            fail_colors = {pair: _load_fail_colors(cursor, [pair])
                           for pair in {(row["lot_cd"], row["oper"]) for row in latest.values()}}
    for wafer in wafers:
        row = latest.get((wafer["lot_id"], wafer["wf_id"]))
        try:
            wafer_map = wafer_stats(row, fail_colors[row["lot_cd"], row["oper"]]) if row else None
        except ValueError as exc:  # a malformed map is that wafer's problem only, and is not cached
            logger.warning("wafer item map: %s wafer %s: %s", wafer["lot_id"], wafer["wf_id"], exc)
            continue
        _write_cache(_cache_file(directory, wafer, oper), wafer_map)


def load_maps(wafers: list[dict], oper: str | None, directory: Path) -> tuple[list[dict], dict]:
    """(state per wafer, source status). Blocking; asks Oracle only for wafers without a fresh cache entry."""
    def unresolved():
        return [wafer for wafer in wafers if not _read_cache(_cache_file(directory, wafer, oper))[1]]

    source = SOURCE_OK
    if unresolved():
        with _query_lock:
            wanted = unresolved()  # the request that held the lock may have filled them
            try:
                if wanted:
                    _query(wanted, oper, directory)
            except Exception as exc:  # health: allow BLE001 -- settings, driver, network or SQL: the source is unavailable
                logger.warning("wafer item maps unavailable: %s: %s", type(exc).__name__, safe_error_message(exc))
                source = SOURCE_UNAVAILABLE
    return cached_maps(wafers, oper, directory), source
