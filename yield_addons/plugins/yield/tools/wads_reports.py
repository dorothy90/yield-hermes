"""Show WADS report originals (DF_WADS_REPORT.HTML) on screen as sanitized HTML artifacts.

The model sees the report keys and, for each shown report, its text (headings, table rows, captions; no images,
styles or markup), capped per report and per call. The HTML goes to artifact files only. Counts, lists and
trends of reports stay with query_db.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timedelta
from typing import Annotated

from pydantic import AfterValidator, Field, StringConstraints, model_validator

from .query_db import _connection, _serialize
from .registry import ToolResult, ToolSpec
from .types import Contract, IsoTime, ResultTable, check_period_order, plant_local
from .wads_html import has_content, report_text, sanitize_report_html

MAX_REPORTS = 10
MAX_HTML_CHARS = 4 * 1024 * 1024  # a larger original is listed but not read or shown
KIND = "wads-report"  # the dashboard serves this kind under a script-free CSP
TEXT_CHARS = 3000         # per report; real reports are about 2,000 characters of text
TOTAL_TEXT_CHARS = 15000  # per call
COLUMNS = ["lotcd", "category", "parameter", "end_tm", "displayed", "html_bytes", "note", "text"]
SELECT = ("SELECT LOTCD, CATEGORY, PARAMETER, END_TM, HTML FROM DF_WADS_REPORT "
          "WHERE LOTCD = :lot_cd AND END_TM >= :start_time AND END_TM < :end_time{parameters} "
          "ORDER BY END_TM DESC, PARAMETER, CATEGORY")

LotCode = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=10)]
Parameter = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)]
KST_OFFSET = timedelta(hours=9)
KST_RULE = ("KST wall time without an offset, e.g. 2026-11-01T00:00:00 (+09:00 is also accepted). "
            "Z, +00:00 or any other offset is refused.")


def _kst_wall_time(value: datetime) -> datetime:
    """Report END_TM is KST wall time. A model that appends Z to a KST time would shift the period by nine hours,
    so only naive or +09:00 bounds are accepted; the shared PlantTime conversion stays for the other tools."""
    offset = value.utcoffset()
    if offset is not None and offset != KST_OFFSET:
        wall = value.replace(tzinfo=None).isoformat()
        raise ValueError(f"start_time/end_time must be KST wall time without an offset; got offset {offset}. "
                         f"Resend the same KST wall time without Z or offset, e.g. '{wall}', and keep every other "
                         "argument unchanged.")
    return plant_local(value)


KstTime = Annotated[IsoTime, AfterValidator(_kst_wall_time)]


class WadsReportsInput(Contract):
    lot_cd: LotCode = Field(description="Product LOT code (DF_WADS_REPORT.LOTCD), exact, e.g. 4SS.")
    start_time: KstTime = Field(description="Inclusive report END_TM. " + KST_RULE)
    end_time: KstTime = Field(description="Exclusive report END_TM. " + KST_RULE)
    parameters: list[Parameter] = Field(default_factory=list, max_length=20, description=(
        "Exact PARAMETER names as stored, e.g. 'IGATE(P)'. Omit for every parameter."))
    max_reports: int = Field(default=5, ge=1, le=MAX_REPORTS, description=(
        f"Reports to show, newest END_TM first (default 5, at most {MAX_REPORTS})."))

    @model_validator(mode="after")
    def validate_period(self):
        check_period_order(self.start_time, self.end_time)
        return self


def _read(args):
    """(rows for the key table, [(title, sanitized html)]) for the newest ``max_reports`` matching reports."""
    binds = {"lot_cd": args.lot_cd, "start_time": args.start_time, "end_time": args.end_time}
    names = list(dict.fromkeys(args.parameters))
    binds.update({f"p{index}": name for index, name in enumerate(names)})
    in_list = (" AND PARAMETER IN (" + ", ".join(f":p{index}" for index in range(len(names))) + ")") if names else ""
    rows, shown = [], []
    with _connection() as connection, connection.cursor() as cursor:
        cursor.execute("SET TRANSACTION READ ONLY")
        cursor.execute(SELECT.format(parameters=in_list), binds)
        for lotcd, category, parameter, end_tm, html in cursor:
            row = {"lotcd": lotcd, "category": category, "parameter": parameter, "end_tm": _serialize(end_tm),
                   "displayed": False, "html_bytes": None, "note": "", "text": ""}
            if len(shown) < args.max_reports:
                # A CLOB locator knows its length: check it before reading the whole original.
                size = html.size() if callable(getattr(html, "size", None)) else len(html or "")
                if size > MAX_HTML_CHARS:
                    row["note"] = f"원문이 {MAX_HTML_CHARS // 1024 // 1024}M자를 넘어 표시하지 않음"
                else:
                    text = _serialize(html) or ""
                    row["html_bytes"] = len(text.encode("utf-8"))
                    document = sanitize_report_html(text)
                    if has_content(document):
                        row["displayed"] = True
                        row["text"] = report_text(document)
                        shown.append((f"WADS {lotcd} {parameter} {row['end_tm']}", document))
                    else:
                        row["note"] = "원문이 비어 있거나 정제 후 남은 내용이 없어 표시하지 않음"
            rows.append(row)
    _cap_texts(rows)
    return rows, shown


def _cap_texts(rows):
    left = TOTAL_TEXT_CHARS
    for row in rows:
        text = row["text"]
        if not text:
            continue
        if left <= 0:
            row["text"] = f"[생략: 호출당 텍스트 상한 {TOTAL_TEXT_CHARS}자. max_reports를 줄이거나 parameters로 좁혀 다시 조회]"
            continue
        keep = min(len(text), TEXT_CHARS, left)
        if keep < len(text):
            row["text"] = text[:keep] + f"…[잘림: 전체 {len(text)}자 중 앞 {keep}자]"
        left -= keep


async def get_wads_reports(args, ctx):
    rows, shown = await asyncio.to_thread(_read, args)
    total = len(rows)
    summary = (f"WADS 리포트 {total}건 중 {len(shown)}건 표시(END_TM 최신순)." if total
               else "조건에 맞는 WADS 리포트 0건.")
    return ToolResult(
        tables=[ResultTable(table_id="wads_reports", title="WADS 리포트 키", columns=COLUMNS, rows=rows, complete=True)],
        artifacts=[{"title": title, "data": html, "kind": KIND} for title, html in shown],
        summary=summary, status="success" if total else "empty",
        scope={"get_wads_reports": {"lot_cd": args.lot_cd, "start_time": args.start_time.isoformat(sep=" "),
                                    "end_time": args.end_time.isoformat(sep=" "), "parameters": args.parameters,
                                    "matched": total, "displayed": len(shown)}})


def register(registry):
    registry.add(ToolSpec("get_wads_reports",
        "WADS 리포트(DF_WADS_REPORT) 원문을 화면에 보여 주는 전용 도구다. LOTCD와 리포트 END_TM 기간 [start, end)로 "
        "찾고 parameters로 PARAMETER를 정확히 거른다. END_TM 최신순 max_reports건(기본 5, 최대 10)의 원문을 "
        "정제한 HTML artifact로 저장하고, 표의 text 열에 리포트마다 원문의 글자 부분(제목, 표 행, 그림 설명. 그림 자체는 없음)을 "
        f"담는다(리포트당 {TEXT_CHARS}자, 호출당 {TOTAL_TEXT_CHARS}자 상한, 넘으면 잘림 표시). 리포트 요약·내용 질문은 이 text로 답한다. "
        "답변에는 artifact_refs의 markdown 줄을 그대로 넣는다. "
        "리포트 건수·목록·추이 같은 통계는 이 도구가 아니라 query_db로 조회한다. "
        "리포트 END_TM 기간은 맵 측정 기간이 아니다.",
        WadsReportsInput, get_wads_reports, read_only=True, effect="artifact"))
