"""One compact tile per wafer measurement of a published map result, in display order.

``wafer_map_dies.jsonl`` holds one row per die, about 300 MB for 500 wafers, so a page of wafers cannot be read from
it per request. ``build`` derives a sidecar once: ``wafer_tiles.jsonl`` (one tile per line) and ``wafer_tiles.json``
(order, legend and byte offsets). ``results.publish`` builds it; the dashboard API builds it on first request for a
result published before this module existed. The map PNGs and the web gallery both draw these tiles.
"""
from __future__ import annotations

import base64
import json
import os
import uuid
from functools import lru_cache
from itertools import groupby
from operator import itemgetter
from pathlib import Path

from .domain.bin_mapping import PASS_BIN
from .tools.load_wafer_maps import OTHER_COLOR, OTHER_LABEL, PASS_COLOR, PASS_LABEL, fail_class

DIES = "wafer_map_dies.jsonl"
TILES = "wafer_tiles.jsonl"
HEADER = "wafer_tiles.json"  # written last with os.replace: its presence means the sidecar is complete
VERSION = 1
FAIL_LABEL = "불량"
PASS_FAIL_COLORS = ("#006837", "#a50026")  # RdYlGn_r at 0.0 and 1.0: what the pass/fail PNG draws
MAX_CLASSES = 255  # one byte per cell, 0 = no die
IDENTITY = ("lot_id", "wf_id", "measurement_id", "lot_cd", "oper", "start_tm", "end_tm")


def classes(fail_colors: dict | None) -> tuple[str, list[tuple[str, str]]]:
    """The color mode and its (name, color) classes; a cell holds the position in this list plus 1."""
    if fail_colors and fail_colors.get("status") == "applied":
        fails = fail_colors["fails"]
        names = sorted(fails, key=lambda name: (fails[name]["seq"], name))
        if len(names) + 2 <= MAX_CLASSES:
            return "fail_name", [(PASS_LABEL, PASS_COLOR), *((name, fails[name]["color"]) for name in names),
                                 (OTHER_LABEL, OTHER_COLOR)]
    return "pass_fail", list(zip((PASS_LABEL, FAIL_LABEL), PASS_FAIL_COLORS, strict=True))


def _order(tile: dict) -> tuple:
    return tile["lot_id"], tile["wf_id"], tile["end_tm"] or "", tile["start_tm"] or "", tile["measurement_id"]


def _tile(dies: list[dict], class_index) -> tuple[dict, bytearray]:
    top, left = min(die["row"] for die in dies), min(die["col"] for die in dies)
    rows, cols = max(die["row"] for die in dies) - top + 1, max(die["col"] for die in dies) - left + 1
    grid = bytearray(rows * cols)
    for die in dies:
        grid[(die["row"] - top) * cols + die["col"] - left] = class_index(die)
    return {**{key: dies[0].get(key) for key in IDENTITY}, "die_count": len(dies),
            "pass_count": sum(die["bin"] == PASS_BIN * 2 for die in dies), "rows": rows, "cols": cols,
            "grid": base64.b64encode(grid).decode("ascii")}, grid


def _replace(directory: Path, name: str, data: bytes) -> None:
    temp = directory / f".{name}.{uuid.uuid4().hex}.tmp"
    try:
        temp.write_bytes(data)
        os.replace(temp, directory / name)
    finally:
        temp.unlink(missing_ok=True)


def build(directory: Path, scope: dict) -> dict | None:
    """Write the sidecar from the die rows (contiguous per measurement). Returns its header, None without dies."""
    if not (directory / DIES).is_file():
        return None
    fail_colors = scope.get("bin_fail_colors")
    color_mode, palette = classes(fail_colors)
    if color_mode == "fail_name":
        index = {name: position for position, (name, _) in enumerate(palette, 1)}

        def class_index(die):
            return index[fail_class(die, fail_colors["codes"])]
    else:
        def class_index(die):
            return 1 if die["bin"] == PASS_BIN * 2 else 2

    counts = [0] * (len(palette) + 1)
    encoded = []
    with (directory / DIES).open(encoding="utf-8") as lines:
        for _, rows in groupby(map(json.loads, lines), key=itemgetter("measurement_id")):
            tile, grid = _tile(list(rows), class_index)
            for position in range(1, len(counts)):
                counts[position] += grid.count(position)
            encoded.append((_order(tile), json.dumps(tile, ensure_ascii=False, separators=(",", ":")).encode() + b"\n"))
    if not encoded:
        return None
    encoded.sort(key=itemgetter(0))
    offsets = [0]
    for _, line in encoded:
        offsets.append(offsets[-1] + len(line))
    head = {"version": VERSION, "total": len(encoded), "color_mode": color_mode,
               "legend": [{"index": position, "name": name, "color": color, "count": counts[position]}
                          for position, (name, color) in enumerate(palette, 1) if counts[position]],
               "offsets": offsets}
    _replace(directory, TILES, b"".join(line for _, line in encoded))
    _replace(directory, HEADER, json.dumps(head, ensure_ascii=False, separators=(",", ":")).encode())
    return head


@lru_cache(maxsize=32)
def _read_header(path: str, mtime_ns: int, size: int) -> dict | None:
    try:
        found = json.loads(Path(path).read_bytes())
    except ValueError:
        return None
    return found if isinstance(found, dict) and found.get("version") == VERSION else None


def header(directory: Path) -> dict | None:
    """The header of a complete sidecar of this version, else None: the caller builds it (again)."""
    path = directory / HEADER
    try:
        stat, size = path.stat(), (directory / TILES).stat().st_size
    except FileNotFoundError:
        return None
    found = _read_header(str(path), stat.st_mtime_ns, stat.st_size)
    return found if found and found["offsets"][-1] == size else None


def page(directory: Path, offset: int, limit: int) -> list[dict]:
    """``limit`` tiles from display position ``offset``: one seek and one read."""
    offsets = header(directory)["offsets"]
    first = min(offset, len(offsets) - 1)
    last = min(offset + limit, len(offsets) - 1)
    with (directory / TILES).open("rb") as tiles:
        tiles.seek(offsets[first])
        return [json.loads(line) for line in tiles.read(offsets[last] - offsets[first]).splitlines()]


def cells(tile: dict) -> list[tuple[int, int, int]]:
    """``(row, col, class index)`` of every die of a tile, from its own top left corner."""
    return [(*divmod(position, tile["cols"]), value)
            for position, value in enumerate(base64.b64decode(tile["grid"])) if value]
