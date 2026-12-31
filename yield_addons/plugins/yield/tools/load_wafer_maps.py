"""Read wafer DF_BIN_JSON payloads for a raw die table or an on-demand cumulative map."""
from __future__ import annotations

from collections import Counter
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta
import hashlib
from itertools import groupby, islice
import json
from operator import itemgetter
import re
from typing import Annotated, Literal
import uuid

from pydantic import Field, model_validator

from ..domain.bin_mapping import PASS_BIN
from .domain_process import run_blocking
from .types import PLANT_TIME_RULE, Contract, PlantTime, ResultTable, check_period_order
from .map_aggregate import CummapAggregation
from .process_names import ProcessName, canonical_process_sql, bind_slots, spelling_binds
from .map_page_result import (finalize_map_pages, map_conditions, map_period, map_selection, map_summary,
                              run_map_query)
from .registry import ToolResult, ToolSpec


DIE_COLUMNS = [
    "measurement_id", "lot_id", "wf_id", "lot_cd", "oper", "start_tm", "end_tm",
    "row", "col", "left_bin", "right_bin", "bin", "fail_bin_name",
]


def map_measurements(sources, *, members=None):
    """Summarize complete, contiguous normalized measurements, optionally selected by source member identity."""
    preview = []
    count = 0
    pass_pair = PASS_BIN * 2
    for source_id, dies in sources.items():
        for identity, group in groupby(dies, key=itemgetter("measurement_id")):
            first = next(group)
            key = (source_id, first["lot_id"], str(first["wf_id"]), identity)
            if members is not None and key not in members:
                continue
            count += 1
            if len(preview) >= 10:
                continue
            total, passed = 1, int(first["bin"] == pass_pair)
            for row in group:  # noqa: B031  one pass: next() took the first row, this loop takes the rest
                total += 1
                passed += row["bin"] == pass_pair
            values = {name: first.get(name) for name in (
                "lot_cd", "lot_id", "wf_id", "oper", "start_tm", "end_tm", "measurement_id")}
            if source_id is not None:
                values["source_result_id"] = source_id
            preview.append(dict(values, pass_die_count=passed, die_count=total, map_pass_fraction=passed / total))
    if members is not None and count != len(members):
        return {"selection_status": "unverified", "preview_rows": []}
    return {
        "source_table": "wafer_map_dies", "grain": "DF_BIN_JSON measurement with observed dies", "measurement_count": count,
        "preview_rows": preview, "truncated": count > len(preview),
        "metric": {"name": "map_pass_fraction", "unit": "fraction",
                   "numerator": "pass_die_count", "denominator": "die_count"},
        "wafer_yield_lookup": {"source": "DF_WF_ALL_PRB_V2", "value_column": "VALUE",
            "identity_columns": ["LOT_CD", "LOT_ID", "WFID", "PROCESS", "PARAM_NM", "MEASURETIME_START"],
            "time_reference": "For a corresponding test, DF_BIN_JSON.END_TM equals MEASURETIME_START.",
            "status": "requires independent PRB query"},
    }


SELECTION_COLUMNS = ["status", "lot_id", "wf_id", "candidate_lot_id"]


def compare_wafer_selection(groups, map_pairs, test=None):
    """Requested LOT/wafer pairs against the DF_BIN_JSON pairs of the same LOTs, test and period, by exact LOT_ID+WF_ID.

    matched: requested and in DF_BIN_JSON. missing: requested, not in DF_BIN_JSON. added: in DF_BIN_JSON, not requested (never drawn).
    alias_candidate: one row per (missing requested pair, DF_BIN_JSON pair of its alias LOT with the same wafer number),
    many-to-many and whether or not that DF_BIN_JSON pair was itself requested. Candidates are evidence for the caller,
    never a merge, and time never links wafers."""
    requested = {}
    for group in groups:
        for wf in group.wf_ids:
            requested.setdefault((group.lot_id, wf), set()).add(group.alias_lot_id)
    added = map_pairs - requested.keys()
    rows, relations = [], []
    for (lot, wf), aliases in sorted(requested.items()):
        found = (lot, wf) in map_pairs
        rows.append(dict(status="matched" if found else "missing", lot_id=lot, wf_id=wf, candidate_lot_id=None))
        if not found:
            relations += [((lot, wf), (alias, wf)) for alias in sorted(a for a in aliases if a not in (None, lot))
                          if (alias, wf) in map_pairs]
    rows += [dict(status="added", lot_id=lot, wf_id=wf, candidate_lot_id=None) for lot, wf in sorted(added)]
    rows += [dict(status="alias_candidate", lot_id=lot, wf_id=wf, candidate_lot_id=alias)
             for (lot, wf), (alias, _) in relations]
    count = Counter(row["status"] for row in rows)
    requested_with_candidate = {pair for pair, _ in relations}
    candidate_map = {pair for _, pair in relations}
    facts = {
        "basis": "exact LOT_ID+WF_ID within the same test and period; alias candidates are not merged",
        "test": test,
        "requested": len(requested), "map": len(map_pairs), "matched": count["matched"],
        "missing": count["missing"], "added": count["added"], "alias_candidates": len(relations),
        "requested_with_candidate": len(requested_with_candidate), "candidate_map_wafers": len(candidate_map),
        "unmatched_requested": count["missing"] - len(requested_with_candidate),
        "unmatched_map": len(added - candidate_map),
        "alias_candidate_preview": [{"requested": list(req), "map": list(cand)} for req, cand in relations[:10]],
    }
    return facts, rows


class RawMapPage(Contract):
    measurement_offset: int = Field(default=0, ge=0, le=1_000_000)
    max_measurements: int = Field(default=200, ge=1, le=1_000)
    max_dies: int = Field(default=500_000, ge=1, le=5_000_000)


class WaferGroup(Contract):
    label: str = Field(min_length=1, max_length=100)
    lot_id: str = Field(min_length=1, max_length=100)
    wf_ids: list[Annotated[int, Field(strict=True, ge=0)]] = Field(min_length=1, max_length=100)
    alias_lot_id: str | None = Field(default=None, min_length=1, max_length=100, description=(
        "The parent/alias LOT ID the selection source records for this lot_id (for example ALIAS_LOT_ID), "
        "when it differs. It only reports DF_BIN_JSON wafers of that LOT with the same wafer number as candidates; "
        "they are never drawn or merged automatically."))


class LoadWaferMapsInput(Contract):
    lot_result_id: str | None = Field(default=None, min_length=1, description=(
        "Use the result_id of a LOT history lookup in this chat to select every LOT in its "
        "complete lot_summary table and show individual binmaps in one continuous LOT, wafer, measurement-time "
        "order. Only LOT membership carries over; "
        "DF_BIN_JSON dates filter measurement times and should be set only when separately requested. "
        "The authoritative membership key is lot_summary.lot_id = DF_BIN_JSON.LOT_ID (exact); "
        "lot_map_coverage covers the full selection regardless of the raw map page size."
    ))
    wafer_item_id: str | None = Field(default=None, min_length=1, max_length=100, description=(
        "Id of a saved wafer item (kanban_create/kanban_list). Reads all of its saved LOT/wafer pairs and its "
        "oper; omit other wafer selectors."))
    wafer_groups: list[WaferGroup] = Field(default_factory=list, max_length=100, description=(
        "For individual maps of named or remembered groups, send each label and its exact LOT/wafer pairs. "
        "Repeat the label for different lots in the same group. Wafers chosen by an earlier lookup "
        "(query_db or another tool) go here as exactly those LOT/wafer pairs, together with the test (oper) and "
        "the measurement period used to choose them; do not widen them to lot_ids or drop the period. "
        "The result's wafer_selection compares requested and DF_BIN_JSON wafers (matched, missing, added, alias candidates). "
        "This contract overrides any skill or memory tip that says otherwise."
    ))
    aggregate: CummapAggregation | None = Field(default=None, description=(
        "Group with matrix.rows for one map per value, adding matrix.columns for a rows × columns grid, "
        "in a single call. DF_BIN_JSON.WF_ID groups the same wafer number across LOTs. "
        "list_tables can show the physical fields of DF_BIN_JSON or DF_WF_LEGEND when a field is unknown."
    ))
    lot_ids: list[str] = Field(default_factory=list, max_length=1000, description=(
        "For raw binmaps supply lot_ids or wafer_groups. For cumulative maps, omit for the whole selected population; "
        "pass lot IDs only for an explicitly selected subset."
    ))
    render_maps: bool = Field(default=False, description=(
        "Show individual wafer charts, one per wafer in LOT, wafer, measurement-time order, when passing explicit "
        "lot_ids. With lot_result_id or wafer_groups "
        "charts are already included. Data-only calls can omit this."
    ))
    map_label: str | None = Field(default=None, min_length=1, max_length=100, description=(
        "Short name put in front of the map image titles, e.g. the fail name, so separate calls for the same "
        "lot can be told apart. The test (oper) is added on its own; a wafer_item_id call defaults to the item title."))
    lot_cd: str | None = Field(default=None, min_length=1, max_length=100)
    wf_ids: list[int] = Field(default_factory=list, max_length=100)
    oper: ProcessName | None = Field(default=None, min_length=1, max_length=100, description=(
        "The measured test on the source wafer maps, exact DF_BIN_JSON.OPER_DET_DESC for this lot_cd. "
        "'PT1H' and 'PT1H TEST' are one test: either spelling finds rows stored under both. "
        "Applies to every selection (lot_ids, wafer_groups, lot_result_id); send it whenever a test is "
        "requested, because wafers measured by several tests are refused without it. "
        "Scope the manufacturing operation separately in each legend axis's operation."))
    recent_weeks: int | None = Field(default=None, strict=True, gt=0, description=(
        "Count of calendar weeks ending at the latest DF_BIN_JSON measurement for this product and test."))
    all_time: bool = Field(default=False, strict=True, description="True only for an explicitly unbounded period.")
    time_column: Literal["start_tm", "end_tm"] = "end_tm"
    start_time: PlantTime | None = Field(default=None, description=(
        "Inclusive start of the requested measurement period. " + PLANT_TIME_RULE))
    end_time: PlantTime | None = Field(default=None, description=(
        "Exclusive end of the measurement period. For an inclusive last calendar day use the following midnight. "
        + PLANT_TIME_RULE))
    raw_page: RawMapPage | None = Field(default=None, description=(
        "Optional batch sizes for reading individual maps. Starting at offset zero reads the full selection. "
        "Use a positive measurement_offset only to request a single continuation page. Omit for aggregate."
    ))

    @model_validator(mode="before")
    @classmethod
    def accept_legacy_raw_page(cls, value):
        if not isinstance(value, dict):
            return value
        keys = value.keys() & RawMapPage.model_fields.keys()
        if not keys:
            return value
        if value.get("aggregate") is not None or "raw_page" in value:
            raise ValueError(f"Conflicting raw paging parameters: {', '.join(sorted(keys))}")
        raw = dict(value)
        raw["raw_page"] = {key: raw.pop(key) for key in keys}
        return raw

    @model_validator(mode="after")
    def valid_range(self):
        if self.lot_result_id and (self.lot_ids or self.wafer_groups):
            raise ValueError("Choose only one LOT selection source.")
        if self.wafer_item_id and (self.lot_result_id or self.wafer_groups or self.lot_ids or self.wf_ids or self.aggregate):
            raise ValueError("wafer_item_id is the complete wafer selection; omit other selectors and aggregate.")
        if self.aggregate is None and not (self.lot_ids or self.wafer_groups or self.lot_result_id or self.wafer_item_id):
            raise ValueError("lot_ids or wafer_groups or a saved selection is required for raw wafer maps; use aggregate for a cumulative map.")
        if self.wafer_groups and (self.aggregate is not None or self.lot_ids or self.wf_ids):
            raise ValueError("Use wafer_groups alone to select individual LOT/wafer pairs.")
        dated = self.start_time is not None or self.end_time is not None
        if sum((self.recent_weeks is not None, self.all_time, dated)) > 1:
            raise ValueError("Choose one period: recent_weeks, start_time/end_time, or all_time.")
        if self.recent_weeks is not None and (self.time_column != "end_tm" or
                not (self.wafer_item_id or (self.lot_cd and self.oper))):
            raise ValueError("recent_weeks requires lot_cd, oper and time_column=end_tm.")
        if self.aggregate is not None and not (self.lot_ids or self.lot_result_id):
            if not self.lot_cd or not self.oper or not (self.recent_weeks or dated or self.all_time):
                raise ValueError("For a population cummap supply lot_cd, oper and its requested period "
                                 "(recent_weeks, start_time/end_time, or explicit all_time).")
        if self.aggregate is not None and self.raw_page is not None:
            raise ValueError("raw_page cannot be supplied for an aggregate")
        check_period_order(self.start_time, self.end_time)
        if len(set(self.lot_ids)) != len(self.lot_ids):
            raise ValueError("lot_ids must not contain duplicates")
        if len(set(self.wf_ids)) != len(self.wf_ids):
            raise ValueError("wf_ids must not contain duplicates")
        if self.aggregate is None and self.raw_page is None:
            self.raw_page = RawMapPage()
        return self

    @property
    def max_dies(self):
        return self.raw_page.max_dies

    @property
    def max_measurements(self):
        return self.raw_page.max_measurements

    @property
    def measurement_offset(self):
        return self.raw_page.measurement_offset


@dataclass(frozen=True)
class NormalizedMaps:
    die_rows: list[dict]
    measurement_count: int
    facts: dict


def _text(value):
    if callable(getattr(value, "read", None)):
        value = value.read()
    return value


def _time(value):
    if isinstance(value, datetime):
        return value.isoformat()
    return None if value is None else str(value)


def _measurement_id(row: dict, payload: str) -> str:
    identity = [
        row.get("lot_id"), row.get("wf_id"), row.get("lot_cd"), row.get("oper"),
        _time(row.get("start_tm")), _time(row.get("end_tm")), payload,
    ]
    return hashlib.sha256(json.dumps(identity, ensure_ascii=False, default=str).encode()).hexdigest()[:24]


def _parse_payload(payload) -> tuple[str, list[tuple[int, int, str, str]]]:
    payload = _text(payload)
    try:
        raw = json.loads(payload) if isinstance(payload, str) else payload
    except (TypeError, ValueError) as exc:
        raise ValueError("Malformed MAP_VAL_JSON") from exc
    if not isinstance(raw, dict) or not isinstance(raw.get("MAP"), list):
        raise ValueError("MAP_VAL_JSON must contain a MAP array")
    canonical = json.dumps(raw, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    cells, coordinates = [], set()
    for entry in raw["MAP"]:
        if not isinstance(entry, str):
            raise ValueError("MAP cells must be strings")
        parts = entry.split(",")
        if len(parts) < 4:
            raise ValueError("MAP cells require row, col, left bin and right bin")
        try:
            coordinate = (int(parts[0]), int(parts[1]))
        except (TypeError, ValueError) as exc:
            raise ValueError("MAP coordinates must be integers") from exc
        if coordinate in coordinates:
            raise ValueError(f"MAP contains duplicate coordinate {coordinate}")
        coordinates.add(coordinate)
        cells.append((*coordinate, parts[2], parts[3]))
    return canonical, cells


def normalize_map_rows(
    rows: list[dict], *, symbol_patterns: dict | None = None,
    max_measurements: int, max_dies: int, measurement_offset: int = 0,
    source_has_more: bool = False, seen_measurements: set[str] | None = None,
    allow_oversized_measurement: bool = False,
) -> NormalizedMaps:
    """Pure conversion of DF_BIN_JSON source rows into complete-measurement die rows."""
    compiled = {
        key: [(name, re.compile(pattern)) for name, pattern in patterns.items()]
        for key, patterns in (symbol_patterns or {}).items()
    }
    die_rows = []
    if seen_measurements is None:
        seen_measurements = set()
    duplicate_measurements = 0
    truncation_reason = None
    included_measurements = 0
    for source in rows:
        if included_measurements >= max_measurements:
            truncation_reason = "max_measurements"
            break
        canonical, cells = _parse_payload(source.get("map_val_json"))
        measurement_id = _measurement_id(source, canonical)
        if measurement_id in seen_measurements:
            duplicate_measurements += 1
            continue
        if len(die_rows) + len(cells) > max_dies and (included_measurements or not allow_oversized_measurement):
            truncation_reason = "max_dies"
            break
        seen_measurements.add(measurement_id)
        included_measurements += 1
        lot_cd = None if source.get("lot_cd") is None else str(source["lot_cd"])
        oper = None if source.get("oper") is None else str(source["oper"])
        definitions = compiled.get((lot_cd, oper), [])
        for row, col, left_bin, right_bin in cells:
            bin_value = left_bin + right_bin
            fail_bin_name = next(
                (name for name, pattern in definitions if pattern.fullmatch(bin_value)), None
            )
            die_rows.append({
                "measurement_id": measurement_id,
                "lot_id": str(source["lot_id"]),
                "wf_id": int(source["wf_id"]),
                "lot_cd": lot_cd,
                "oper": oper,
                "start_tm": _time(source.get("start_tm")),
                "end_tm": _time(source.get("end_tm")),
                "row": row,
                "col": col,
                "left_bin": left_bin,
                "right_bin": right_bin,
                "bin": bin_value,
                "fail_bin_name": fail_bin_name,
            })

    if truncation_reason is None and source_has_more:
        truncation_reason = "max_measurements"
    truncated = truncation_reason is not None
    lots = sorted({row["lot_id"] for row in die_rows})
    wafers = sorted({row["wf_id"] for row in die_rows})
    wafer_keys = {(row["lot_id"], row["wf_id"]) for row in die_rows}
    row_values = [row["row"] for row in die_rows]
    col_values = [row["col"] for row in die_rows]
    facts = {
        "wafer_count": len(wafer_keys),
        "measurement_count": included_measurements,
        "die_count": len(die_rows),
        "row_range": [min(row_values), max(row_values)] if row_values else None,
        "col_range": [min(col_values), max(col_values)] if col_values else None,
        "bin_value_counts": dict(sorted(Counter(row["bin"] for row in die_rows).items())),
        "lots_found": lots,
        "wafers_found": wafers,
        "duplicate_measurement_count": duplicate_measurements,
        "truncated": truncated,
        "truncation_reason": truncation_reason,
        "measurement_offset": measurement_offset,
        "next_measurement_offset": measurement_offset + included_measurements + duplicate_measurements if truncated else None,
    }
    return NormalizedMaps(die_rows, included_measurements, facts)


# Per Oracle round trip. The background runner (run_tool.py) raises it for its own process only.
ORACLE_CALL_TIMEOUT_MS = 60_000


def _connection():
    from ..oracle import get_oracle_connection

    connection = get_oracle_connection()
    if hasattr(connection, "call_timeout"):
        connection.call_timeout = ORACLE_CALL_TIMEOUT_MS
    return connection


def recent_map_window(lot_cd: str, oper: str, weeks: int) -> tuple[datetime, datetime]:
    """Anchor the requested week count at this product and test's latest DF_BIN_JSON measurement."""
    spellings = spelling_binds("oper_", [oper])
    with _connection() as connection, connection.cursor() as cursor:
        cursor.execute(
            f"SELECT TRUNC(MAX(END_TM)) FROM DF_BIN_JSON WHERE LOT_CD = :lot_cd AND OPER_DET_DESC IN ({bind_slots(spellings)})",
            {"lot_cd": lot_cd, **spellings},
        )
        anchor, = cursor.fetchone()
        if anchor is None:
            cursor.execute(
                "SELECT DISTINCT OPER_DET_DESC FROM DF_BIN_JSON WHERE LOT_CD = :lot_cd AND END_TM IS NOT NULL "
                "AND OPER_DET_DESC IS NOT NULL ORDER BY OPER_DET_DESC FETCH FIRST 12 ROWS ONLY",
                {"lot_cd": lot_cd},
            )
            options = [name for (name,) in cursor.fetchall()]
            raise ValueError(f"No DF_BIN_JSON measurement date for product {lot_cd} and test {oper}. "
                             f"Available DF_BIN_JSON.OPER_DET_DESC for this product (up to 12): "
                             f"{json.dumps(options, ensure_ascii=False)}")
    return anchor - timedelta(weeks=weeks - 1, days=anchor.weekday()), anchor + timedelta(days=1)


def _configure_cursor(cursor):
    cursor.arraysize = 64
    try:
        import oracledb
    except ImportError:
        return

    def output_type_handler(active_cursor, metadata):
        if metadata.type_code is oracledb.DB_TYPE_CLOB:
            return active_cursor.var(oracledb.DB_TYPE_LONG, arraysize=active_cursor.arraysize)
        return None

    cursor.outputtypehandler = output_type_handler


def _filters(args: LoadWaferMapsInput):
    binds, predicates = {}, []
    if args.wafer_groups:
        pair_predicates = []
        for i, group in enumerate(args.wafer_groups):
            binds[f"group_lot_{i}"] = group.lot_id
            slots = []
            for j, wf_id in enumerate(group.wf_ids):
                name = f"group_wf_{i}_{j}"
                binds[name] = wf_id
                slots.append(f":{name}")
            pair_predicates.append(f"(LOT_ID = :group_lot_{i} AND WF_ID IN ({', '.join(slots)}))")
        predicates.append("(" + " OR ".join(pair_predicates) + ")")
    lot_slots = []
    for index, value in enumerate(args.lot_ids):
        key = f"lot_{index}"
        binds[key] = value
        lot_slots.append(f":{key}")
    if lot_slots:
        # A stored result can exceed Oracle's 1,000 expressions per IN clause.
        clauses = [f"LOT_ID IN ({', '.join(lot_slots[i:i + 1000])})" for i in range(0, len(lot_slots), 1000)]
        predicates.append("(" + " OR ".join(clauses) + ")")
    if args.lot_cd is not None:
        predicates.append("LOT_CD = :lot_cd")
        binds["lot_cd"] = args.lot_cd
    if args.wf_ids:
        wafer_slots = []
        for index, value in enumerate(args.wf_ids):
            key = f"wf_{index}"
            binds[key] = value
            wafer_slots.append(f":{key}")
        predicates.append(f"WF_ID IN ({', '.join(wafer_slots)})")
    if args.oper is not None:
        spellings = spelling_binds("oper_", [args.oper])
        binds.update(spellings)
        predicates.append(f"OPER_DET_DESC IN ({bind_slots(spellings)})")
    time_column = args.time_column.upper()
    if args.start_time is not None:
        binds["start_time"] = args.start_time
        predicates.append(f"{time_column} >= :start_time")
    if args.end_time is not None:
        binds["end_time"] = args.end_time
        predicates.append(f"{time_column} < :end_time")
    return " AND ".join(predicates) or "1=1", binds


def _load_symbol_patterns(cursor, rows: list[dict]) -> dict:
    pairs = sorted({(str(row["lot_cd"]), str(row["oper"])) for row in rows if row.get("lot_cd") and row.get("oper")})
    if not pairs:
        return {}
    lot_codes = sorted({lot for lot, _ in pairs})
    processes = sorted({value for _, oper in pairs for value in (oper, oper.split(maxsplit=1)[0])})
    binds, lot_slots, process_slots = {}, [], []
    for index, value in enumerate(lot_codes):
        key = f"symbol_lot_{index}"
        binds[key] = value
        lot_slots.append(f":{key}")
    for index, value in enumerate(processes):
        key = f"symbol_process_{index}"
        binds[key] = value
        process_slots.append(f":{key}")
    cursor.execute(
        f"SELECT LOT_CD, {canonical_process_sql('PROCESS')}, PARAM_NM, REGEX_PATTERN FROM DF_SYMBOL_BIN "
        f"WHERE LOT_CD IN ({', '.join(lot_slots)}) AND PROCESS IN ({', '.join(process_slots)}) "
        "ORDER BY 1, 2, 3, PROCESS",  # both spellings define a name: the 'PT1H TEST' row is read last and wins
        binds,
    )
    definitions = cursor.fetchall()
    by_source = {}
    for lot_cd, process, name, pattern in definitions:
        pattern = _text(pattern)
        by_source.setdefault((str(lot_cd), str(process)), {})[str(name)] = str(pattern)
    result = {}
    for lot_cd, oper in pairs:
        available = by_source.get((lot_cd, oper)) or by_source.get((lot_cd, oper.split(maxsplit=1)[0]))
        if available:
            result[(lot_cd, oper)] = available
    return result


OPER = canonical_process_sql("OPER_DET_DESC")  # every map row carries its test's canonical name
FAIL_COLOR_SOURCE = "DF_BIN_SYMBOL_CD_REGEXP"
FAIL_COLOR_TESTS = {"PT1H TEST": "PT1H", "PT1C TEST": "PT1C", "PT2H TEST": "PT2H"}
PASS_LABEL, OTHER_LABEL = "통과", "기타/미분류"
PASS_COLOR, OTHER_COLOR = "#c7d8ce", "#9e9e9e"


def _fail_color(rank: int) -> str:
    # Golden-angle hues give each table-wide name rank its own color, the same in every map.
    import colorsys

    red, green, blue = colorsys.hls_to_rgb((rank * 0.381966) % 1, (0.42, 0.55, 0.32)[rank % 3], 0.7)
    return f"#{round(red * 255):02x}{round(green * 255):02x}{round(blue * 255):02x}"


def _load_fail_colors(cursor, pairs) -> dict:
    """Code → fail name (lowest PRMT_SEQ wins) per (LOT_CD, test) for the bin map colors, or why it falls back."""
    colors = dict(source=FAIL_COLOR_SOURCE, status="fallback", fallback_reason=None, fails={}, codes={})
    try:
        cursor.execute(f"SELECT DISTINCT LOT_CD, {canonical_process_sql('OPER_DESC')}, PRMT_NM, PRMT_SEQ, PRB_PRMT_SYM_CD "
                       f"FROM {FAIL_COLOR_SOURCE}")
        rows = cursor.fetchall()
    except Exception as exc:
        return dict(colors, fallback_reason=f"{FAIL_COLOR_SOURCE} 조회 실패: {str(exc).splitlines()[0][:200]}")
    lists = {}
    for lot_cd, oper, name, seq, codes in rows:
        seq0, members = lists.setdefault((str(lot_cd), str(oper)), {}).get(str(name), (int(seq), set()))
        members |= set(_text(codes).split(",")) if codes else set()
        lists[str(lot_cd), str(oper)][str(name)] = (min(seq0, int(seq)), members)
    ranks = {name: rank for rank, name in enumerate(sorted({str(row[2]) for row in rows}))}
    missing = []
    for lot_cd, test in sorted(pair for pair in pairs if all(pair)):
        fails = lists.get((str(lot_cd), str(test)))
        if not fails:
            missing.append(f"{lot_cd} {test}")
            continue
        by_code = colors["codes"][f"{lot_cd}|{test}"] = {}
        for name, (seq, members) in sorted(fails.items(), key=lambda item: (item[1][0], item[0])):
            for code in members:
                by_code.setdefault(code, name)
            known = colors["fails"].get(name)
            colors["fails"][name] = dict(seq=min(seq, known["seq"]) if known else seq, color=_fail_color(ranks[name]))
    if missing:
        return dict(colors, fails={}, codes={}, fallback_reason=f"{FAIL_COLOR_SOURCE}에 행 없음: {', '.join(missing)}")
    return dict(colors, status="applied") if colors["codes"] else dict(colors, fallback_reason="LOT_CD·검사 없음")


def fail_class(die: dict, codes: dict) -> str:
    if die["bin"] == PASS_BIN * 2:
        return PASS_LABEL
    return codes.get(f"{die['lot_cd']}|{die['oper']}", {}).get(die["bin"], OTHER_LABEL)


@contextmanager
def _open_map_source(args):
    where, binds = _filters(args)
    with closing(_connection()) as connection, closing(connection.cursor()) as cursor:
        _configure_cursor(cursor)
        cursor.execute("SET TRANSACTION READ ONLY")
        cursor.execute(f"SELECT DISTINCT LOT_ID, WF_ID, LOT_CD, {OPER} FROM DF_BIN_JSON WHERE {where}", binds)
        coverage = cursor.fetchall()
        tests = sorted({str(row[3]) for row in coverage if row[3] is not None})
        if args.oper is None and len(tests) > 1:
            raise ValueError(f"The selected wafers were measured by more than one DF_BIN_JSON test: "
                             f"{json.dumps(tests, ensure_ascii=False)}. A bin map shows one test; pass oper "
                             "with the exact DF_BIN_JSON.OPER_DET_DESC of the requested test.")
        if args.oper and not coverage:
            any_where, any_binds = _filters(args.model_copy(update={"oper": None}))
            cursor.execute("SELECT DISTINCT OPER_DET_DESC FROM DF_BIN_JSON WHERE OPER_DET_DESC IS NOT NULL AND "
                           f"{any_where} ORDER BY OPER_DET_DESC", any_binds)
            options = [str(name) for name, in cursor.fetchall()]
            if options:
                raise ValueError(f"No {args.oper!r} maps for this selection. Its exact DF_BIN_JSON.OPER_DET_DESC "
                                 f"values are {json.dumps(options, ensure_ascii=False)}.")
        found = {
            "lot_ids": sorted({str(row[0]) for row in coverage}),
            "wf_ids": sorted({int(row[1]) for row in coverage}),
        }
        if args.wafer_groups:
            # Same product, test and period over the whole requested and alias LOTs, so wafers outside the
            # selection are reported (added, alias candidates) without being drawn.
            groups = args.wafer_groups
            lots = sorted({g.lot_id for g in groups} | {g.alias_lot_id for g in groups if g.alias_lot_id})
            probe = args.model_copy(update={"wafer_groups": [], "lot_ids": lots,
                                            "oper": args.oper or (tests[0] if len(tests) == 1 else None)})
            probe_where, probe_binds = _filters(probe)
            cursor.execute(f"SELECT DISTINCT LOT_ID, WF_ID, {OPER} FROM DF_BIN_JSON WHERE {probe_where}", probe_binds)
            probed = cursor.fetchall()
            # With no oper and no requested wafer in DF_BIN_JSON, the widened LOTs can hold several tests: one comparison
            # must not count wafers of different tests together.
            probe_tests = sorted({str(row[2]) for row in probed if row[2] is not None})
            if len(probe_tests) > 1:
                raise ValueError(f"No requested wafer has a DF_BIN_JSON row, and the requested/alias LOTs were measured by more "
                                 f"than one DF_BIN_JSON test: {json.dumps(probe_tests, ensure_ascii=False)}. Pass oper with the "
                                 "exact DF_BIN_JSON.OPER_DET_DESC of the test used to choose the wafers, keeping every other "
                                 "argument unchanged.")
            found["wafer_selection"] = compare_wafer_selection(
                groups, {(str(lot), int(wf)) for lot, wf, _ in probed},
                test=probe.oper or (probe_tests[0] if probe_tests else None))
        pairs = {(row[2], row[3]) for row in coverage}
        try:
            patterns = _load_symbol_patterns(cursor, [{"lot_cd": prod, "oper": oper} for prod, oper in pairs])
        except Exception:
            patterns = {}
        found["fail_colors"] = _load_fail_colors(cursor, pairs)
        sql = (
            f"SELECT LOT_ID, WF_ID, LOT_CD, {OPER} AS OPER, START_TM, END_TM, MAP_VAL_JSON "
            f"FROM DF_BIN_JSON WHERE {where} ORDER BY LOT_ID, WF_ID, {args.time_column.upper()}, START_TM, ROWID"
        )
        if args.measurement_offset:
            sql += " OFFSET :offset ROWS"
            binds["offset"] = args.measurement_offset
        cursor.execute(sql, binds)
        names = [item[0].lower() for item in cursor.description]

        def source_rows():
            for values in cursor:
                row = dict(zip(names, values))
                row["map_val_json"] = _text(row["map_val_json"])
                yield row

        yield source_rows(), patterns, found


def _map_pages(args, source_id, *, added_groups=None):
    with _open_map_source(args) as (source, patterns, found):
        offset = args.measurement_offset
        pending = []
        seen = set()
        while True:
            pending.extend(islice(source, args.max_measurements + 1 - len(pending)))
            has_more = len(pending) > args.max_measurements
            normalized = normalize_map_rows(
                pending[:args.max_measurements], symbol_patterns=patterns,
                max_measurements=args.max_measurements, max_dies=args.max_dies,
                measurement_offset=offset, source_has_more=has_more,
                seen_measurements=seen, allow_oversized_measurement=not args.measurement_offset,
            )
            next_offset = normalized.facts["next_measurement_offset"]
            yield _map_page_result(args, source_id, normalized, found, added_groups=added_groups)
            if next_offset is None or args.measurement_offset:
                return
            del pending[:next_offset - offset]
            offset = next_offset
            del normalized


def _map_page_result(args, source_id, normalized, found, *, added_groups=None):
    missing = {
        "lot_ids": sorted(set(args.lot_ids) - set(found["lot_ids"])),
        "wf_ids": sorted(set(args.wf_ids) - set(found["wf_ids"])),
    }
    filters = args.model_dump(mode="json")
    artifacts, evidence_tables = [], []
    fail_colors = found["fail_colors"]
    if fail_colors["status"] == "applied":
        counts = Counter(fail_class(die, fail_colors["codes"]) for die in normalized.die_rows)
        counts.pop(PASS_LABEL, None)
        fail_colors = dict(fail_colors, die_counts=dict(counts))
    wafer_groups = filters["wafer_groups"]
    selection, selection_rows = found.get("wafer_selection") or (None, [])
    if args.wafer_groups:
        missing["lot_wafers"] = [[r["lot_id"], r["wf_id"]] for r in selection_rows if r["status"] == "missing"]
    if (wafer_groups or args.lot_result_id or args.render_maps) and normalized.die_rows:
        from .map_bin_plot import binmaps

        artifact, evidence_tables = binmaps(normalized.die_rows, wafer_groups, source_id,
                                            added_groups=added_groups, fail_colors=fail_colors)
        artifacts.append(artifact)
    if selection is not None:
        evidence_tables.append(ResultTable(
            table_id="wafer_selection_comparison", title="요청 wafer 대 DF_BIN_JSON wafer 비교",
            columns=SELECTION_COLUMNS, rows=selection_rows, complete=True))
    # Period, selection and gaps lead, so a cut-off long payload still carries what was and was not shown.
    bins = normalized.facts["bin_value_counts"]
    facts = {"period": map_period(args), "selection": map_selection(args), "missing_requests": missing,
             **({"wafer_selection": selection} if selection is not None else {}),
             **{key: value for key, value in normalized.facts.items() if key != "bin_value_counts"},
             "lots_found": found["lot_ids"], "wafers_found": found["wf_ids"]}
    incomplete = facts["truncated"]
    missing_any = any(missing.values())
    status = "empty" if normalized.measurement_count == 0 and not incomplete else (
        "partial" if incomplete or missing_any else "success"
    )
    reason = facts["truncation_reason"] if incomplete else None
    if args.lot_result_id:
        matched = set(found["lot_ids"])
        evidence_tables.append(ResultTable(
            table_id="lot_map_coverage", title="LOT별 DF_BIN_JSON 조회 결과", columns=["lot_id", "has_map"],
            rows=[{"lot_id": lot, "has_map": lot in matched} for lot in args.lot_ids], complete=True,
        ))
        # The complete, query-wide membership is readable from the table, even on a paged die result.
        filters.pop("lot_ids")
        facts.pop("lots_found")
        facts["missing_requests"] = {"lot_count": len(missing["lot_ids"]), "wf_ids": missing["wf_ids"]}
        facts["matched_lot_count"] = len(matched)
    return ToolResult(
        tables=[ResultTable(
            table_id="wafer_map_dies",
            title="Normalized wafer map dies",
            rows=normalized.die_rows,
            columns=DIE_COLUMNS,
            complete=not incomplete,
            missing_reason=reason,
        ), *evidence_tables],
        artifacts=artifacts,
        summary=map_summary(args, facts),
        scope={"applied_conditions": map_conditions(args), "wafer_maps": facts, "filters": filters,
               "map_measurements": map_measurements({None: normalized.die_rows}), "bin_value_counts": bins,
               "bin_fail_colors": fail_colors},
        status=status,
    )


def _load(args, source_id="oracle:DF_BIN_JSON", *, added_groups=None, spool_dir=None):
    with closing(_map_pages(args, source_id, added_groups=added_groups)) as pages:
        if spool_dir is None or args.measurement_offset:
            return next(pages)
        return finalize_map_pages(pages, args, spool_dir=spool_dir)


def _query_maps(args, source_id, *, spool_dir=None):
    # Explicit bounds are already KST wall time (PlantTime), the local time Oracle DATE columns hold.
    if args.recent_weeks is not None:
        start, end = recent_map_window(args.lot_cd, args.oper, args.recent_weeks)
        args = args.model_copy(update={"start_time": start, "end_time": end})
    if args.aggregate is not None:
        from .map_aggregate import aggregate_wafer_maps

        return aggregate_wafer_maps(args, source_id, spool_dir=spool_dir)
    return _load(args, source_id, spool_dir=spool_dir)


async def _run_maps(args, source_id):
    if args.aggregate:
        spool = args.aggregate.matrix is not None and args.aggregate.matrix.columns is not None
    else:
        spool = not args.measurement_offset
    if spool:
        return await run_map_query(run_blocking, _query_maps, args, source_id)
    return await run_blocking(_query_maps, args, source_id)


async def load_wafer_maps(args, ctx):
    source_id = "oracle:DF_BIN_JSON"
    if getattr(ctx, "invocation_id", None):
        source_id = str(uuid.uuid5(uuid.NAMESPACE_URL, ctx.run["run_id"] + ":" + ctx.invocation_id))
    if args.lot_result_id:
        owner = (ctx.run["principal_id"], ctx.run["session_id"], args.lot_result_id)
        obs = await ctx.store.observation(*owner)
        summary = next((table for table in obs.tables if table.table_id == "lot_summary"), None)
        if (obs.tool_name != "query_lot_history" or obs.status not in {"success", "empty"}
                or summary is None or not summary.complete or "lot_id" not in summary.columns):
            raise ValueError("Use a complete LOT history result from this chat.")
        lots = [row["lot_id"] async for row in ctx.store.iter_table_rows(*owner, table_id="lot_summary")]
        if len(lots) != summary.total_rows or any(not isinstance(lot, str) or not lot for lot in lots):
            raise ValueError("LOT history result has an invalid LOT selection.")
        if not lots:
            facts = {"period": map_period(args), "selection": map_selection(args),
                     "skipped_reason": "선정 LOT 0개라 DF_BIN_JSON 조회를 생략함"}
            conditions = map_conditions(args)
            return ToolResult(
                status="empty", source_result_ids=[args.lot_result_id],
                summary=f"{conditions} {facts['skipped_reason']}.",
                scope={"applied_conditions": conditions, "wafer_maps": facts, "filters": args.model_dump(mode="json"),
                       "selected_lot_count": 0})
        result = await _run_maps(args.model_copy(update={"lot_ids": lots}), source_id)
        result.source_result_ids = [args.lot_result_id]
        result.scope["selected_lot_count"] = len(lots)
        return result
    if args.wafer_item_id:
        from ..wafer_items import read_item

        item = read_item(args.wafer_item_id)
        args = LoadWaferMapsInput.model_validate({
            **args.model_dump(exclude={"wafer_item_id"}), "wafer_groups": item["wafer_groups"],
            "oper": args.oper or item["oper"], "map_label": args.map_label or item["title"]})
        result = await _run_maps(args, source_id)
        result.scope["wafer_item_id"] = item["id"]
        return result
    return await _run_maps(args, source_id)


MAP_CALL_TIMEOUT = 90


def register(registry):
    registry.add(ToolSpec(
        "load_wafer_maps",
        "공정별 누적 맵(cummap)은 공정명·ID의 오타까지 원문 그대로 먼저 조회하고, 공정이 하나로 식별되지 않을 때만 목록을 확인한다. "
        "누적 맵은 aggregate.matrix에 요청한 집계 기준을 지정해 한 번 호출한다. 기준이 하나면 rows만 지정해 값별 맵을, "
        "두 기준을 교차하면 rows와 columns에 각각 원본과 필드를 지정해 행×열 격자를 받는다. 전체 1장은 matrix를 생략한다. "
        "공정 이력별 기준은 source=legend에 이력 열(RCP=RECIPE_ID, 설비=EQP_ID, 챔버=EQP_CH, "
        "스테퍼 RCP=STEPPER_RECIPE_ID)과 operation에 DF_WF_LEGEND 공정명 또는 공정 ID를 넣는다. "
        "map은 DF_BIN_JSON의 측정값, legend는 지정한 operation에서의 DF_WF_LEGEND 값이다. "
        "oper는 원본 웨이퍼 맵을 측정한 검사(DF_BIN_JSON.OPER_DET_DESC)다. 도구가 전체 원본을 "
        "조회해 좌표별 불량·관측 횟수와 완성된 맵을 반환하므로 lot 목록 사전 조회, 페이지 순회, Python 재집계가 필요 없다. "
        "모집단 누적 맵에는 확정된 lot_cd, DF_BIN_JSON의 정확한 OPER_DET_DESC(oper), 기간을 직접 전달한다. "
        "최근 N주는 recent_weeks=N, 명시한 범위는 start_time/end_time, 전체 기간은 all_time=true다. "
        "다른 LOT 이력 조회에서 찾은 LOT들의 개별 맵은 lot_result_id에 그 결과 ID를 넣는다. "
        "개별 맵은 LOT별로 나누지 않고 LOT, wafer 번호, 측정 시각 순으로 이어서 그린다. 묶음은 wafer_groups로 "
        "명시했을 때만 생긴다. "
        "이력 발생 기간은 맵 측정 기간과 독립적이다. 기본 개별 맵 조회는 동일 조건의 마지막 측정까지 도구 안에서 읽는다. "
        "lot_ids/wf_ids는 특정 웨이퍼를 지정할 때의 선택 필터다. 개별 binmap은 aggregate를 생략하고 lot_ids로 "
        "원본 die 표와 측정별 DF_BIN_JSON 통과 비율을 읽는다. 명명한 개별 맵은 wafer_groups에 "
        "각 label, lot_id, wf_ids를 함께 전달하면 해당 조합의 완성된 맵을 반환한다. "
        "저장된 wafer 아이템(불량 등)의 맵은 wafer_item_id에 그 아이템 id를 넣는다. "
        "다른 조회(query_db 등)로 고른 wafer의 맵은 wafer_groups에 고른 LOT/wafer 쌍을 그대로 넣고, 고를 때 쓴 "
        "검사(oper)와 측정 기간(start_time/end_time)을 함께 넘긴다. lot_ids로 넓히거나 기간을 빼지 않는다. "
        "이 선정 계약은 스킬·메모리에 적힌 다른 요령보다 우선한다. 결과의 wafer_selection은 요청 wafer 대비 "
        "맵 wafer(일치·맵 없음·맵에만 있음·ALIAS lot 후보)를 보여 주며 후보는 자동으로 합치지 않는다. "
        "시각에 오프셋이 없으면 KST(공장 현지 시각)다. "
        "독립적인 wafer 수율은 DF_WF_ALL_PRB_V2에서 조회한다. "
        "오래 걸릴 요청이나 시간 제한으로 실패한 요청은 '오래 걸리는 Yield 도구 호출' 지침대로 백그라운드로 실행한다.",
        LoadWaferMapsInput,
        load_wafer_maps,
        read_only=True,
        timeout=MAP_CALL_TIMEOUT,
        effect="artifact",
        eager=True,
    ))
