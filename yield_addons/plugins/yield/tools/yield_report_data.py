"""Product-scoped report aggregates over the latest test of each wafer and process.

A test is the rows sharing (LOT_ID, WFID, PROCESS, MEASURETIME_START, MEASURETIME_END). Only the newest
test of a wafer and process across the whole product counts, by START then END; full ties keep all
parameter rows, and rows with a NULL LOT_ID or WFID are never deduplicated. A period is a
MEASURETIME_START range; YEAR/MONTH/DAY name the same day (TRUNC(MEASURETIME_START)) and label buckets.
"""
import logging
import math
import re
import time as clock
from calendar import monthrange
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from typing import Annotated, Literal

from pydantic import Field, field_validator, model_validator

from .process_names import canonical_process, canonical_process_sql, bind_slots, spelling_binds
from .types import Contract

logger = logging.getLogger(__name__)

Grain = Literal['month', 'week', 'day']
GRAINS = {'month': ('months', 'monthly'), 'week': ('weeks', 'weekly'), 'day': ('days', 'daily')}
BASE_DATE_SOURCE = ("MAX(MEASURETIME_START) FROM DF_WF_ALL_PRB_V2 WHERE LOT_CD=:lot AND PROCESS IN ('PT1H','PT1H TEST'); "
                    "latest test measurement date, not LAST_UPDATE or host clock")


def latest_tests(tests, end):
    """SQL row source: rows of product :lot in `tests` whose test is the newest of its wafer and process
    and starts in [:win_start, :{end}). `tests` are bind slots holding every spelling of the wanted tests.

    PROCESS comes out canonical and ranks canonical, so 'PT1H' and 'PT1H TEST' rows are one test.

    One ranking pass, START DESC then END DESC with NULL newest, as Oracle orders DESC. Anything newer
    than a row starting at or after :win_start itself starts at or after :win_start or has no start, so
    ranking only those rows equals ranking the whole product and older rows are never read. A newer test
    past :{end} still excludes the row. A NULL LOT_ID or WFID equals nothing, so such rows always pass.
    """
    process = canonical_process_sql('PROCESS')
    return (
        f"(SELECT * FROM (SELECT LOT_CD, LOT_ID, WFID, GORUPKEY, {process} PROCESS, PARAM_NM, VALUE, MEASURETIME_START, "
        f"YEAR, MONTH, DAY, WEEK_HYNIX, DENSE_RANK() OVER (PARTITION BY LOT_ID, WFID, {process} "
        "ORDER BY MEASURETIME_START DESC NULLS FIRST, MEASURETIME_END DESC NULLS FIRST) test_rank "
        f"FROM DF_WF_ALL_PRB_V2 WHERE LOT_CD=:lot AND PROCESS IN ({tests}) "
        "AND (MEASURETIME_START>=:win_start OR MEASURETIME_START IS NULL)) "
        f"WHERE (test_rank=1 OR LOT_ID IS NULL OR WFID IS NULL) AND MEASURETIME_START<:{end})"
    )


class TtlCache:
    """Process-local values that expire after ``seconds``; a failed load is not kept."""

    def __init__(self, seconds):
        self.seconds = seconds
        self.clock = clock.monotonic
        self._values = {}

    def get(self, key, load):
        now = self.clock()
        hit = self._values.get(key)
        if hit is None or now - hit[0] >= self.seconds:
            hit = self._values[key] = (now, load())
        return hit[1]

    def clear(self):
        self._values.clear()


LATEST_MEASUREMENTS = TtlCache(60)
PRODUCT_CODES = TtlCache(300)


class RecentPeriod(Contract):
    kind: Literal['recent']
    weeks: int | None = Field(
        default=None, ge=1, le=26, strict=True,
        description='최근 N주 → weeks:N. PT1H TEST 최신 DB 측정일을 포함한 DB 주 단위다. '
                    '최근 4주 → {kind:"recent",weeks:4}; days:28로 환산하지 않는다.',
    )
    months: int | None = Field(
        default=None, ge=1, le=24, strict=True,
        description='최근 N개월/N달 → months:N. PT1H TEST 최신 DB 측정일을 포함한 DB 월 단위다. '
                    '최근 3개월 → months:3; days:90이나 weeks:12로 환산하지 않는다.',
    )
    days: int | None = Field(
        default=None, ge=1, le=92, strict=True,
        description='최근 N일 → days:N. PT1H TEST 최신 DB 측정일을 포함한 DB 일 단위다. '
                    '사용자가 말한 최근 28일은 days:28로 허용하며 주·개월을 일로 환산하지 않는다.',
    )
    grains: list[Grain] | None = Field(
        default=None, min_length=1, max_length=3,
        description='주별/월별/일별 표시 집계 단위(week/month/day)이며 기간 단위가 아니다. '
                    '최근 4주 주별 → {kind:"recent",weeks:4,grains:["week"]}.',
    )

    @model_validator(mode='after')
    def one_window(self):
        if sum(getattr(self, key) is not None for key, _ in GRAINS.values()) != 1:
            raise ValueError('recent requires exactly one of weeks/months/days to define one window')
        if self.grains is not None and len(set(self.grains)) != len(self.grains):
            raise ValueError('duplicate grain')
        return self


def _normalize_buckets(values, grain):
    normalized = []
    for value in values:
        value = value.strip()
        if grain == 'week':
            match = re.fullmatch(r'(\d{4})(?:-W?|-)?(\d{2})', value, re.IGNORECASE)
            if not match:
                raise ValueError('week must be YYYY-Www, YYYY-WW, or YYYYWW')
            year, week = map(int, match.groups())
            date.fromisocalendar(year, week, 1)
            normalized.append(f'{year:04d}-{week:02d}')
        else:
            fmt = r'\d{4}-\d{2}' if grain == 'month' else r'\d{4}-\d{2}-\d{2}'
            length = 6 if grain == 'month' else 8
            if re.fullmatch(r'\d{' + str(length) + '}', value):
                value = value[:4] + '-' + value[4:6] + ('-' + value[6:] if grain == 'day' else '')
            if not re.fullmatch(fmt, value):
                raise ValueError('invalid calendar bucket')
            date.fromisoformat(value + '-01' if grain == 'month' else value)
            normalized.append(value)
    if len(set(normalized)) != len(normalized):
        raise ValueError('duplicate bucket')
    return sorted(normalized)


class ExplicitWeeks(Contract):
    kind: Literal['weeks']
    weeks: list[str] = Field(min_length=1, max_length=26)

    @field_validator('weeks')
    @classmethod
    def normalized(cls, values):
        return _normalize_buckets(values, 'week')


class ExplicitMonths(Contract):
    kind: Literal['months']
    months: list[str] = Field(min_length=1, max_length=24)

    @field_validator('months')
    @classmethod
    def normalized(cls, values):
        return _normalize_buckets(values, 'month')


class ExplicitDays(Contract):
    kind: Literal['days']
    days: list[str] = Field(min_length=1, max_length=92)

    @field_validator('days')
    @classmethod
    def normalized(cls, values):
        return _normalize_buckets(values, 'day')


ReportPeriod = Annotated[RecentPeriod | ExplicitWeeks | ExplicitMonths | ExplicitDays, Field(discriminator='kind')]


def _bucket(day, grain):
    if grain == 'week':
        year, week, _ = day.isocalendar()
        return f'{year:04d}-{week:02d}'
    return day.isoformat()[:7] if grain == 'month' else day.isoformat()


def _bounds(bucket, grain):
    if grain == 'week':
        start = date.fromisocalendar(*map(int, bucket.split('-')), 1)
        return start, start + timedelta(days=6)
    start = date.fromisoformat(bucket + '-01' if grain == 'month' else bucket)
    return start, start.replace(day=monthrange(start.year, start.month)[1]) if grain == 'month' else start


def resolve_window(period, base: date | None = None):
    """DB MAX measurement date anchors consecutive buckets, including empty ones.

    Weeks are ISO Monday-start (Oracle IYYY-IW). Combined grains overlap the
    same closed date interval; leading/trailing weeks are clipped for aggregates.
    Explicit nonconsecutive buckets keep their gaps excluded via SQL IN.
    """
    if isinstance(period, RecentPeriod):
        if base is None:
            raise ValueError('No PT1H measurement date for this product')
        anchor = next(g for g, (key, _) in GRAINS.items() if getattr(period, key) is not None)
        count = getattr(period, GRAINS[anchor][0])
        if anchor == 'month':
            index = base.year * 12 + base.month - count
            start = date(index // 12, index % 12 + 1, 1)
        elif anchor == 'week':
            start = base - timedelta(days=base.weekday(), weeks=count - 1)
        else:
            start = base - timedelta(days=count - 1)
        end = base
        grains = period.grains or [anchor]
        buckets = {key: list(dict.fromkeys(_bucket(start + timedelta(days=i), grain)
                                         for i in range((end - start).days + 1)))
                   for grain, (key, _) in GRAINS.items() if grain in grains}
    else:
        grain = next(g for g, (key, _) in GRAINS.items() if key == period.kind)
        values = getattr(period, period.kind)
        buckets = {period.kind: values}
        start, end = _bounds(values[0], grain)[0], _bounds(values[-1], grain)[1]
    return {'start': start.isoformat(), 'end': end.isoformat(), **buckets,
            'base_date': base.isoformat() if base else None,
            'base_date_source': BASE_DATE_SOURCE if base else 'explicit user bucket list; no DB anchor',
            'selection': 'closed date range' if isinstance(period, RecentPeriod) else 'listed buckets only; gaps excluded'}


@contextmanager
def _report_cursor():
    from .query_db import _connection
    connection = cursor = None
    try:
        connection = _connection()
        connection.call_timeout = 60_000
        cursor = connection.cursor()
        yield cursor
    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            if connection is not None:
                connection.close()


def latest_measurement(lot_cd: str, process: str) -> datetime | None:
    """Newest MEASURETIME_START of one product and test: the one owner of "the latest measurement".

    The newest row overall is the newest test of its own wafer, so no ranking is needed. Both spellings
    of the process are read in one pass, so 'PT1H' and 'PT1H TEST' ask for and cache the same answer.
    """
    binds = spelling_binds('process', [process])

    def load():
        with _report_cursor() as cursor:
            cursor.execute("SELECT MAX(MEASURETIME_START) FROM DF_WF_ALL_PRB_V2 "
                           f"WHERE LOT_CD=:lot AND PROCESS IN ({bind_slots(binds)})", {'lot': lot_cd, **binds})
            return cursor.fetchone()[0]
    return LATEST_MEASUREMENTS.get((lot_cd, canonical_process(process)), load)


def fetch_product_codes() -> list[str]:
    """Products from the small parameter list; the wafer table is scanned only while that list is empty."""
    def load():
        with _report_cursor() as cursor:
            for table in ('DF_ALL_PARA_PRB', 'DF_WF_ALL_PRB_V2'):
                cursor.execute(f"SELECT DISTINCT TRIM(LOT_CD) AS LOT_CD FROM {table} "
                               "WHERE TRIM(LOT_CD) IS NOT NULL ORDER BY 1")
                codes = [code for code, in cursor]
                if codes:
                    return codes
                logger.warning("No product in %s", table)
            return []
    return PRODUCT_CODES.get('all', load)


def _parameter_metadata(cursor, lot_cd):
    cursor.execute(
        "SELECT PROC_GBN_CD, PARAM_NM, PARAM_SEQNO, PARAM_KIND_CD, YIELD_TABLE FROM DF_ALL_PARA_PRB "
        "WHERE LOT_CD=:lot "
        f"ORDER BY CASE {canonical_process_sql('PROC_GBN_CD')} WHEN 'PT1H TEST' THEN 0 WHEN 'PT1C TEST' THEN 1 "
        "WHEN 'PT2H TEST' THEN 2 ELSE 3 END, PARAM_SEQNO, PROC_GBN_CD",
        {'lot': lot_cd},
    )
    # A parameter listed under both spellings of its test is one parameter; a displayed ('o') listing wins.
    listed = {}
    for row in cursor.fetchall():
        key = canonical_process(row[0]), row[1]
        if key not in listed or (str(row[4]).strip() == 'o' and str(listed[key][4]).strip() != 'o'):
            listed[key] = row
    return list(listed.values())


def fetch_parameter_metadata(lot_cd: str) -> list[tuple]:
    with _report_cursor() as cursor:
        return _parameter_metadata(cursor, lot_cd)


@dataclass(frozen=True)
class PeriodReportData:
    lot_cd: str
    window: dict
    metadata: list[tuple]
    yield_long: list[dict]
    counts: dict[str, list[dict]]
    period_lot_count: int
    period_wafer_count: int
    gms: dict[str, list[dict]]
    lot_population: list[dict] = field(default_factory=list)
    lot_parameter_stats: list[dict] = field(default_factory=list)
    lot_wafer_members: list[dict] = field(default_factory=list)
    wafer_parameter_stats: list[dict] | None = None


def _bucket_sql(grain, prefix=''):
    if grain == 'week':
        return prefix + 'WEEK_HYNIX'
    value = f"{prefix}YEAR||'-'||LPAD({prefix}MONTH,2,'0')"
    return value + (f"||'-'||LPAD({prefix}DAY,2,'0')" if grain == 'day' else '')


def fetch_period_report(lot_cd: str, period, *, base=None, report_tests=None) -> PeriodReportData:
    """Two statements on DF_WF_ALL_PRB_V2: value sums at the finest unit, and wafer identities.

    Every lot, wafer and bucket figure of the report is added up from those rows here.
    """
    if base is None and isinstance(period, RecentPeriod):
        latest = latest_measurement(lot_cd, 'PT1H TEST')
        if latest is None:
            raise ValueError('No PT1H measurement date for this product')
        base = latest.date()
    window = resolve_window(period, base)
    if report_tests:
        window['base_date_source'] = 'Shared report date for selected product and tests'
    capture = report_tests is None
    # :end is an Oracle reserved bind name (ORA-01745); use win_start/win_end_next.
    binds = {'lot': lot_cd,
             'win_start': datetime.combine(date.fromisoformat(window['start']), time.min),
             'win_end_next': datetime.combine(date.fromisoformat(window['end']) + timedelta(days=1), time.min)}
    listed_only = ''
    if not isinstance(period, RecentPeriod):
        grain = next(g for g, (key, _) in GRAINS.items() if key == period.kind)
        listed = {f'b{i}': value for i, value in enumerate(window[period.kind])}
        binds.update(listed)
        listed_only = f"{_bucket_sql(grain)} IN ({', '.join(f':{name}' for name in listed)})"

    def scoped(tests):
        """Row source of the period's latest-test rows of `tests`, and its binds."""
        names = spelling_binds('test', tests)
        source = latest_tests(bind_slots(names), 'win_end_next')
        return f"(SELECT * FROM {source} WHERE {listed_only})" if listed_only else source, {**binds, **names}

    day, wafer = _bucket_sql('day', 'p.'), 'p.LOT_ID, p.WFID, ' if capture else ''
    with _report_cursor() as cursor:
        cursor.arraysize = 1000
        metadata = _parameter_metadata(cursor, lot_cd)
        if report_tests:
            metadata = [row for row in metadata if canonical_process(row[0]) in report_tests]
        value_rows, value_binds = scoped(report_tests or ['PT1H TEST', 'PT1C TEST', 'PT2H TEST'])
        cursor.execute(
            f"/* report_values */ SELECT {day}, p.WEEK_HYNIX, {wafer}p.PROCESS, p.PARAM_NM, "
            f"SUM(p.VALUE), COUNT(p.VALUE) FROM {value_rows} p "
            "WHERE ((p.PROCESS='PT1H TEST' AND p.PARAM_NM='PT1H') OR EXISTS "
            "(SELECT 1 FROM DF_ALL_PARA_PRB m WHERE m.LOT_CD=p.LOT_CD "
            f"AND {canonical_process_sql('m.PROC_GBN_CD')}=p.PROCESS AND m.PARAM_NM=p.PARAM_NM "
            "AND TRIM(m.YIELD_TABLE)='o')) "
            f"GROUP BY {day}, p.WEEK_HYNIX, {wafer}p.PROCESS, p.PARAM_NM", value_binds)
        values = cursor.fetchall() if capture else [(*row[:2], None, None, *row[2:]) for row in cursor.fetchall()]
        wafer_rows, wafer_binds = scoped(report_tests or ['PT1H TEST'])
        cursor.execute(
            f"/* report_wafers */ SELECT DISTINCT {day}, p.WEEK_HYNIX, p.LOT_ID, p.GORUPKEY, p.WFID "
            f"FROM {wafer_rows} p", wafer_binds)
        wafers = cursor.fetchall()
        all_gms = {}
        for grain, (key, unit) in GRAINS.items():
            if key not in window:
                continue
            buckets = window[key]
            cursor.execute(
                "SELECT PERIOD_DATE, FAB_YIELD, PRB_YIELD, CUM0_YIELD "
                f"FROM DF_GMS_YIELD_{unit.upper()} WHERE LOTCODE=:lot "
                f"AND PERIOD_DATE IN ({', '.join(f':b{i}' for i in range(len(buckets)))}) ORDER BY PERIOD_DATE",
                {'lot': lot_cd, **{f'b{i}': bucket.replace('-', '') for i, bucket in enumerate(buckets)}})
            by_period = {b.replace('-', ''): b for b in buckets}
            all_gms[grain] = [dict(**{grain: by_period[str(row[0])]},
                                   **dict(zip(('period_date', 'fab', 'prb', 'cum0'), row))) for row in cursor.fetchall()]
    return _report_from_rows(lot_cd, window, metadata, report_tests, values, wafers, all_gms)


def _in_grain(rows, grain, buckets):
    """(bucket, row) of the rows a grain shows; rows start with the day bucket and WEEK_HYNIX."""
    if grain == 'all':
        return [('', row) for row in rows]
    named = ((row[1] if grain == 'week' else row[0] if grain == 'day' else row[0].rsplit('-', 1)[0], row)
             for row in rows)
    return [(bucket, row) for bucket, row in named if bucket in buckets]


def _totals(bucketed, key):
    """{key: (sum, count)} of (bucket, value row); a group exists even when all of its values are NULL."""
    groups = {}
    for bucket, row in bucketed:
        group = groups.setdefault(key(bucket, row), [[], 0])
        if row[6] is not None:
            group[0].append(float(row[6]))
        group[1] += int(row[7])
    return {group: (math.fsum(parts), count) for group, (parts, count) in groups.items()}


def _order(key):
    return tuple((part is not None, part or '') for part in key)


def _report_from_rows(lot_cd, window, metadata, report_tests, values, wafers, all_gms):
    """values: (day, week, LOT_ID, WFID, PROCESS, PARAM_NM, sum, count); wafers: (day, week, LOT_ID, GORUPKEY, WFID)."""
    capture = report_tests is None
    displayed = {(canonical_process(row[0]), row[1]) for row in metadata if str(row[4]).strip() == 'o'}
    population, stats, members, wafer_stats, yield_long, all_counts = [], [], [], [], [], {}
    for grain in ['all', *(g for g, (key, _) in GRAINS.items() if key in window)]:
        buckets = () if grain == 'all' else window[GRAINS[grain][0]]
        grain_values = _in_grain(values, grain, set(buckets))
        grain_wafers = _in_grain(wafers, grain, set(buckets))
        if capture:
            lot_totals = _totals(grain_values, lambda bucket, row: (bucket, row[2], row[4], row[5]))
            stats += [dict(grain=grain, bucket=key[0], lot_id=key[1], process=key[2], param=key[3],
                           value_sum=total, value_count=count)
                      for key, (total, count) in sorted(lot_totals.items(), key=lambda item: _order(item[0]))]
            wafer_totals = _totals(grain_values, lambda bucket, row: (bucket, *row[2:6]))
            wafer_stats += [dict(grain=grain, bucket=key[0], lot_id=key[1], wf_id=key[2], process=key[3],
                                 param=key[4], value_sum=total, value_count=count)
                            for key, (total, count) in sorted(wafer_totals.items(), key=lambda item: _order(item[0]))]
            members += [dict(grain=grain, bucket=key[0], lot_id=key[1], gorupkey=key[2], wf_id=key[3])
                        for key in sorted({(bucket, *row[2:5]) for bucket, row in grain_wafers}, key=_order)]
        lots, keys, lot_keys = {}, {}, {}
        for bucket, row in grain_wafers:
            for found, name, value in ((lots, bucket, row[2]), (keys, bucket, row[3]), (lot_keys, row[2], row[3])):
                found.setdefault(name, set()).update(() if value is None else [value])
        if grain == 'all':
            lot_count, wafer_count = len(lots.get('', ())), len(keys.get('', ()))
            for lot in sorted(lots.get('', ())) if capture else ():
                total, count = lot_totals.get(('', lot, 'PT1H TEST', 'PT1H'), (0.0, 0))
                population.append(dict(lot_id=lot, wafer_count=len(lot_keys[lot]),
                                       pt1h_mean=total / count if count else None, pt1h_value_count=count))
            continue
        bucket_totals = _totals([item for item in grain_values if (item[1][4], item[1][5]) in displayed],
                                lambda bucket, row: (bucket, row[4], row[5]))
        rows = [dict(grain=grain, bucket=bucket, **{grain: bucket}, process=process, param=param,
                     value=total / count if count else None)
                for (bucket, process, param), (total, count) in sorted(bucket_totals.items())]
        yield_long.extend(rows)
        yield_buckets, gms_buckets = {r['bucket'] for r in rows}, {r[grain] for r in all_gms[grain]}
        all_counts[grain] = [dict(**{grain: bucket},
                                  lot_count=len(lots[bucket]) if bucket in lots else None,
                                  wafer_count=len(keys[bucket]) if bucket in keys else None,
                                  has_yield_data=bucket in yield_buckets, has_gms=bucket in gms_buckets)
                             for bucket in buckets]
    return PeriodReportData(lot_cd, window, metadata, yield_long, all_counts, lot_count, wafer_count, all_gms,
                            population, stats, members, wafer_stats)


def aggregate_groups(data, membership, group_ids, *, grain='all', bucket='', member_grain='lot'):
    """Aggregate solely from captured sufficient statistics and wafer identities."""
    rows, counts = [], []
    displayed = {(canonical_process(str(row[0])), row[1]) for row in data.metadata
                 if str(row[4]).strip() == 'o'}
    for group in group_ids:
        lots = {row['lot_id'] for row in membership if row['group_id'] == group}
        selected = [row for row in data.lot_parameter_stats
                    if row['grain'] == grain and row['bucket'] == bucket and row['lot_id'] in lots
                    and (row['process'], row['param']) in displayed]
        identities = [row for row in data.lot_wafer_members
                      if row['grain'] == grain and row['bucket'] == bucket and row['lot_id'] in lots]
        if member_grain == 'wafer':
            wafers = {(row['lot_id'], row['wf_id']) for row in membership if row['group_id'] == group}
            selected = [row for row in data.wafer_parameter_stats
                        if row['grain'] == grain and row['bucket'] == bucket
                        and (row['lot_id'], row['wf_id']) in wafers
                        and (row['process'], row['param']) in displayed]
            # Canonical wafer addition order makes capture and scope reuse identical.
            selected.sort(key=lambda row: tuple((row[key] is not None, row[key] or '')
                                                for key in ('lot_id', 'wf_id', 'process', 'param', 'bucket')))
            identities = [row for row in data.lot_wafer_members
                          if row['grain'] == grain and row['bucket'] == bucket
                          and (row['lot_id'], row['wf_id']) in wafers]
        totals = {}
        for row in selected:
            key = (row['process'], row['param'])
            value_sum, count = totals.get(key, (0, 0))
            totals[key] = (value_sum + (row['value_sum'] or 0), count + row['value_count'])
        for (process, param), (value_sum, count) in sorted(totals.items()):
            rows.append(dict(period=group, process=process, param=param, value=value_sum / count if count else None))
        counts.append(dict(period=group,
                           lot_count=len({r['lot_id'] for r in identities if r['lot_id'] is not None}),
                           wf_count=len({r['gorupkey'] for r in identities if r['gorupkey'] is not None}),
                           has_yield_data=bool(totals)))
    return dict(rows=rows, counts=counts)
