"""Yield HTML table renderer, vendored from yield_viz.py and common.py.

Only ``_build_html_table`` (used by render_yield_table) and what it needs are kept.
"""

from __future__ import annotations

from html import escape

from .yield_table_renderer import (
    ReportCell,
    ReportColumn,
    ReportGroup,
    ReportRow,
    render_report_html,
)

# ── common.py 공유 상수 ──────────────────────────────────────
PARA_COLUMNS: list[str] = [
    "VTH",
    "IDSAT",
    "IDLIN",
    "IOFF",
    "ION",
    "IGATE",
    "IDDQ",
    "VMIN",
    "FMAX",
    "TPD",
    "GM_MAX",
    "SS",
    "DIBL",
    "RON",
    "RDS_ON",
    "BVDS",
    "LEAK_ID",
    "LEAK_IG",
    "CGB",
    "CGS",
    "CGD",
    "CDS",
    "RSH",
    "RD",
    "RS",
]

PT1C_COLUMNS: list[str] = ["PT1C", "CFTA"]
GMS_COLUMNS: list[str] = ["cum0", "cum2", "fab", "prb", "pnt"]
GMS_HIGHER_IS_BETTER: set[str] = set(GMS_COLUMNS)  # gms는 전부 높을수록 좋음
HIGHER_IS_BETTER: set[str] = {"VTH", "IDSAT", "PT1C", "CFTA"}


def _fmt_count(val) -> str:
    """count value → 정수 포맷."""
    if val in (None, "-", ""):
        return "-"
    try:
        return f"{float(val):.0f}"
    except (TypeError, ValueError):
        return "-"



_PERIOD_LABEL = {"weekly": "WEEK", "monthly": "MONTH", "daily": "DATE", "lot": "LOT"}


def _build_html_table(
    weeks_data: list[dict],
    lotcd: str,
    filter_params=None,
    anomaly_params=None,
    unit: str = "weekly",
    *,
    period_label: str | None = None,
    parameter_formats: dict[str, tuple[str, int]] | None = None,
    comparison: tuple[int, int] | None = None,
    parameter_columns: dict[str, list[str]] | None = None,
    displayed_rows: list[dict] | None = None,
    unavailable_delta_keys: frozenset[str] = frozenset(),
) -> str:
    """n기간치 데이터를 동적 HTML 테이블로 변환 (pt1h + pt1c + gms, 제품에 있으면 gms 앞에 pt2h)"""
    cols = (
        [c for c in PARA_COLUMNS if c in filter_params]
        if filter_params
        else PARA_COLUMNS
    )
    later_tests = {"pt1c": PT1C_COLUMNS}
    if parameter_columns is not None:
        cols = parameter_columns.get("pt1h", cols)
        later_tests["pt1c"] = parameter_columns.get("pt1c", PT1C_COLUMNS)
        later_tests["pt2h"] = parameter_columns.get("pt2h", [])
    later_keys = [f"{test}_{col}" for test, test_cols in later_tests.items() for col in test_cols]
    gms_cols = GMS_COLUMNS
    blue_cols = {"VTH", "IDSAT"}
    anomaly_map = {a["key"]: a for a in anomaly_params} if anomaly_params else {}

    def displayed_number(value):
        number = float(value)
        return round(number, 1)

    def format_number(value, key):
        if value in (None, "-", ""):
            return "-"
        try:
            if parameter_formats is not None:
                kind, decimals = parameter_formats.get(key, ("number", 2))
                number = float(value) * (100 if kind in {"ratio", "scaled"} else 1)
                return f"{number:.{decimals}f}" + ("%" if kind in {"ratio", "percent"} else "")
            number = displayed_number(value)
        except (TypeError, ValueError):
            return "-"
        return f"{number:.1f}"

    delta_pt1h: dict = {}
    delta_later: dict = {}
    delta_gms: dict = {}
    if len(weeks_data) >= 2:
        prev, curr = weeks_data[-2], weeks_data[-1]
        for col in cols:
            pv = prev.get(col)
            cv = curr.get(col)
            if pv in (None, "-", "") or cv in (None, "-", ""):
                delta_pt1h[col] = None
            else:
                try:
                    delta_pt1h[col] = displayed_number(cv) - displayed_number(pv)
                except (TypeError, ValueError):
                    delta_pt1h[col] = None
        for test, test_cols in later_tests.items():
            for col in test_cols:
                pv = prev.get(f"{test}_{col}")
                cv = curr.get(f"{test}_{col}")
                if pv in (None, "-", "") or cv in (None, "-", ""):
                    delta_later[f"{test}_{col}"] = None
                else:
                    try:
                        delta_later[f"{test}_{col}"] = displayed_number(cv) - displayed_number(pv)
                    except (TypeError, ValueError):
                        delta_later[f"{test}_{col}"] = None
        for col in gms_cols:
            pv = prev.get(f"gms_{col}")
            cv = curr.get(f"gms_{col}")
            if pv in (None, "-", "") or cv in (None, "-", ""):
                delta_gms[col] = None
            else:
                try:
                    delta_gms[col] = displayed_number(cv) - displayed_number(pv)
                except (TypeError, ValueError):
                    delta_gms[col] = None

    def anomaly_presentation(key):
        anomaly = anomaly_map.get(key)
        if anomaly is None:
            return "", None
        badge = (
            '<span class="badge-d">↓</span>'
            if anomaly["direction"] == "열화"
            else '<span class="badge-i">↑</span>'
        )
        title = (
            f'{anomaly["prev_val"]} → {anomaly["curr_val"]} '
            f'({anomaly["change_pct"]:+.1f}%)'
        )
        return badge, title

    pt1h_columns = []
    for col in cols:
        badge, title = anomaly_presentation(col)
        pt1h_columns.append(
            ReportColumn(
                label=escape(col) if parameter_columns is not None else col,
                css_class="th-blue" if col in blue_cols else "th-amber",
                title=title,
                badge=badge,
            )
        )

    later_groups = []
    for test, test_cols in later_tests.items():
        test_columns = []
        for index, col in enumerate(test_cols):
            badge, title = anomaly_presentation(f"{test}_{col}")
            test_columns.append(
                ReportColumn(
                    label=escape(col) if parameter_columns is not None else col,
                    css_class=f"th-amber-{test}",
                    style="border-left: 2px solid #bfbfbf;" if index == 0 else "",
                    title=title,
                    badge=badge,
                )
            )
        later_groups.append(ReportGroup(test, f"th-section-{test}", test_columns))

    gms_columns = [
        ReportColumn(
            label=escape(col) if parameter_columns is not None else col,
            css_class="th-gms",
            style="border-left: 2px solid #bfbfbf;" if index == 0 else "",
        )
        for index, col in enumerate(gms_cols)
    ]
    groups = [
        ReportGroup("pt1h", "th-section-pt1h", pt1h_columns),
        *later_groups,
        ReportGroup("gms", "th-section-gms", gms_columns),
    ]

    if parameter_columns is not None:
        groups = [group for group in groups if group.columns]

    report_rows = []
    last_idx = len(weeks_data) - 1
    for index, wd in enumerate(weeks_data):
        values = []
        for col in cols:
            css_class = ""
            title = None
            if index == last_idx and col in anomaly_map:
                anomaly = anomaly_map[col]
                css_class = "degraded" if anomaly["direction"] == "열화" else "improved"
                title = (
                    f"{anomaly['prev_val']} → {anomaly['curr_val']} "
                    f"({anomaly['change_pct']:+.1f}%)"
                )
            values.append(ReportCell(
                format_number(wd.get(col, "-"), col),
                css_class,
                title,
            ))

        for test, test_cols in later_tests.items():
            for param_index, col in enumerate(test_cols):
                key = f"{test}_{col}"
                css_class = f"td-{test}-sep" if param_index == 0 else ""
                title = None
                if index == last_idx and key in anomaly_map:
                    anomaly = anomaly_map[key]
                    anomaly_class = (
                        "degraded" if anomaly["direction"] == "열화" else "improved"
                    )
                    css_class = f"{css_class} {anomaly_class}".strip()
                    title = (
                        f"{anomaly['prev_val']} → {anomaly['curr_val']} "
                        f"({anomaly['change_pct']:+.1f}%)"
                    )
                values.append(ReportCell(
                    format_number(wd.get(key, "-"), key),
                    css_class,
                    title,
                ))

        for param_index, col in enumerate(gms_cols):
            values.append(
                ReportCell(
                    format_number(wd.get(f"gms_{col}", "-"), f"gms_{col}"),
                    "td-gms-sep" if param_index == 0 else "",
                )
            )

        report_rows.append(
            ReportRow(
                metadata=[
                    ReportCell(escape(str(wd.get("week", "?"))), "td-week"),
                    ReportCell(_fmt_count(wd.get("lotcount", "-"))),
                    ReportCell(_fmt_count(wd.get("wfCount", "-"))),
                ],
                values=values,
            )
        )

    delta_row = None
    if len(weeks_data) >= 2:
        delta_row = [
            ReportCell("Δ", "delta-week"),
            ReportCell("—"),
            ReportCell("—"),
        ]
        for col in cols:
            delta = delta_pt1h.get(col)
            if delta is None:
                delta_row.append(ReportCell("—"))
            elif abs(delta) < 0.05:
                delta_row.append(ReportCell("0.0"))
            else:
                is_better = (col in HIGHER_IS_BETTER and delta > 0) or (
                    col not in HIGHER_IS_BETTER and delta < 0
                )
                delta_row.append(
                    ReportCell(
                        f"{delta:+.1f}",
                        "delta-pos" if is_better else "delta-neg",
                    )
                )

        for test, test_cols in later_tests.items():
            for index, col in enumerate(test_cols):
                delta = delta_later.get(f"{test}_{col}")
                separator = f"td-{test}-sep" if index == 0 else ""
                if delta is None:
                    delta_row.append(ReportCell("—", separator))
                elif abs(delta) < 0.05:
                    delta_row.append(ReportCell("0.0", separator))
                else:
                    css_class = "delta-pos"
                    if separator:
                        css_class += f" {separator}"
                    delta_row.append(ReportCell(
                        f"{delta:+.1f}",
                        css_class,
                    ))

        for index, col in enumerate(gms_cols):
            delta = delta_gms.get(col)
            separator = "td-gms-sep" if index == 0 else ""
            if delta is None:
                delta_row.append(ReportCell("—", separator))
            elif abs(delta) < 0.05:
                delta_row.append(ReportCell("0.0", separator))
            else:
                is_better = col in GMS_HIGHER_IS_BETTER and delta > 0
                css_class = "delta-pos" if is_better else "delta-neg"
                if separator:
                    css_class += f" {separator}"
                delta_row.append(ReportCell(
                    f"{delta:+.1f}", css_class,
                ))

    if parameter_formats is not None:
        delta_row = None
        if comparison is not None:
            baseline, current = (weeks_data[index] for index in comparison)
            label = f"Δ {current.get('week', '?')} − {baseline.get('week', '?')}"
            delta_row = [ReportCell(escape(label), "delta-week"), ReportCell("—"), ReportCell("—")]
            keys = list(cols) + later_keys + [f"gms_{col}" for col in gms_cols]
            separators = {f"{test}_{test_cols[0]}": f"td-{test}-sep" for test, test_cols in later_tests.items() if test_cols}
            separators[f"gms_{gms_cols[0]}"] = "td-gms-sep"
            for key in keys:
                before, after = baseline.get(key), current.get(key)
                kind, decimals = parameter_formats.get(key, ("number", 2))
                try:
                    difference = (float(after) - float(before)) * (100 if kind in {"ratio", "scaled"} else 1)
                    text = f"{difference:+.{decimals}f}"
                    if float(text) == 0:
                        text = f"{0:.{decimals}f}"
                    if kind in {"ratio", "percent"}:
                        text += "%p"
                except (TypeError, ValueError):
                    text = "—"
                if key in unavailable_delta_keys:
                    text = "-"
                delta_row.append(ReportCell(text, separators.get(key, "")))

    if displayed_rows is not None:
        # Use the very same ReportCell strings as HTML; raw delta is in source units.
        keys = ["lotcount", "wfCount", *cols, *later_keys,
                *(f"gms_{c}" for c in gms_cols)]
        names = ["lot", "wf", *(f"PT1H TEST/{c}" for c in cols),
                 *(f"{test.upper()} TEST/{c}" for test, test_cols in later_tests.items() for c in test_cols),
                 *(f"GMS/{c}" for c in gms_cols)]
        for source, rendered in zip(weeks_data, report_rows):
            for key, name, cell in zip(keys, names, rendered.metadata[1:] + rendered.values):
                raw = source.get(key)
                displayed_rows.append({"row": source["week"], "column": name,
                                       "raw": None if raw in (None, "-", "") else raw,
                                       "shown": cell.text})
        if delta_row is not None:
            for key, name, cell in zip(keys, names, delta_row[1:]):
                raw = None
                if comparison is not None and key not in {"lotcount", "wfCount"}:
                    before, after = (weeks_data[i].get(key) for i in comparison)
                    if before not in (None, "-", "") and after not in (None, "-", ""):
                        raw = float(after) - float(before)
                displayed_rows.append({"row": "Δ", "column": name, "raw": raw, "shown": cell.text})

    return render_report_html(
        report_rows,
        groups,
        metadata_columns=["LOT", "WF"],
        period_label=escape(period_label) if period_label is not None else _PERIOD_LABEL.get(unit, "WEEK"),
        delta_row=delta_row,
    )
