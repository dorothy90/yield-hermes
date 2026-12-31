"""Aggregate a filtered Oracle DF_BIN_JSON cursor without writing intermediate die rows."""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
import json
import re

from pydantic import Field

from ..domain.bin_mapping import PASS_BIN
from .types import WAFER_MAP_CONTRACT_VERSION
from .types import Contract, ResultTable
from .map_matrix import MapMatrix, _expression, matrix_sql, resolve_matrix
from .process_names import canonical_process_sql
from .registry import ToolResult


class CummapAggregation(Contract):
    matrix: MapMatrix | None = Field(default=None, description=(
        'Grouping of the cumulative map. rows alone gives one map per observed value (for example legend EQP_ID '
        'with its operation for one map per equipment); add columns for a rows × columns grid with one map per '
        'observed pair. Omit matrix for one combined map of the whole selection.'))
    selected_bins: list[str] = Field(default_factory=list,
        description='Optional exact combined MAP bin strings (left_bin + right_bin) to count. Empty counts all defined failures.')


def _group_query(args, matrix):
    from .load_wafer_maps import _filters

    where, binds = _filters(args)
    base = f'(SELECT * FROM DF_BIN_JSON WHERE {where or "1=1"}) m'
    if 'columns' in matrix:
        return matrix_sql(base, binds, matrix)
    axis = matrix.get('rows')
    joins, group, variants = '', "'All'", '1'
    if axis and axis['source'] == 'legend':
        operation_filter = 'h.LOT_CD = :lot_cd' if args.lot_cd else '1=1'
        binds['legend_oper_id'] = axis['operation']
        value = _expression('h', axis)
        joins = f'''LEFT JOIN (SELECT h.LOT_CD, h.LOT_ID, h.WF_ID, MIN({value}) AS group_id,
                        COUNT(DISTINCT {value}) AS variants
                 FROM DF_WF_LEGEND h WHERE h.OPER_ID = :legend_oper_id AND {operation_filter}
                 GROUP BY h.LOT_CD, h.LOT_ID, h.WF_ID) l
                 ON l.LOT_CD=m.LOT_CD AND l.LOT_ID=m.LOT_ID AND l.WF_ID=TO_CHAR(m.WF_ID)'''
        group, variants = 'l.group_id', 'NVL(l.variants, 0)'
    elif axis:
        group = _expression('m', axis)
    return f'''SELECT m.LOT_CD, {canonical_process_sql('m.OPER_DET_DESC')} AS oper, m.LOT_ID, m.WF_ID, m.START_TM, m.END_TM,
                      {group} AS group_id, {variants} AS variants, m.MAP_VAL_JSON
               FROM {base} {joins}''', binds


def _fail_rule(spec, patterns):
    compiled = {pair: {name: re.compile(expr) for name, expr in definitions.items()}
                for pair, definitions in patterns.items()}
    selected = set(spec.selected_bins)

    @lru_cache(maxsize=4096)
    def is_fail(pair, symbol):
        if selected:
            return int(symbol in selected)
        definitions = compiled.get(pair, {})
        if symbol == PASS_BIN * 2:
            return 0
        if not any(rule.fullmatch(symbol) for rule in definitions.values()):
            raise ValueError(f'No defined fail bin matches MAP symbol {symbol!r} for {pair}.')
        return 1

    return is_fail


@dataclass
class _Tally:
    seen: set = field(default_factory=set)
    wafers: set = field(default_factory=set)
    group_wafers: defaultdict = field(default_factory=lambda: defaultdict(set))
    coordinates: defaultdict = field(default_factory=lambda: defaultdict(dict))
    measurement_counts: Counter = field(default_factory=Counter)
    members: list = field(default_factory=list)
    missing: int = 0
    conflicts: int = 0
    duplicates: int = 0


def _tally(rows, is_fail, evidence, source_result_id):
    from .load_wafer_maps import _measurement_id, _parse_payload

    tally = _Tally()
    for row in rows:
        canonical, observations = _parse_payload(row['map_val_json'])
        identity = _measurement_id(row, canonical)
        if identity in tally.seen:
            tally.duplicates += 1
            continue
        tally.seen.add(identity)
        wafer = row['lot_cd'], row['lot_id'], int(row['wf_id'])
        tally.wafers.add(wafer)
        if row['variants'] > 1:
            tally.conflicts += 1
            continue
        if not row['variants'] or row['group_id'] is None:
            tally.missing += 1
            continue
        group = str(row['group_id'])
        tally.group_wafers[group].add(wafer)
        tally.measurement_counts[group] += 1
        tally.members.append(dict(**evidence, group_id=group, source_result_id=source_result_id,
                                  lot_id=row['lot_id'], wf_id=wafer[-1], measurement_id=identity))
        counts = tally.coordinates[group]
        pair = (row['lot_cd'], row['oper'])
        for y, x, left, right in observations:
            coord = y, x
            count = counts.get(coord)
            if count is None:
                count = counts[coord] = [0, 0]
            count[0] += 1
            count[1] += is_fail(pair, left + right)
    return tally


def _group_rows(tally, spec, evidence, source_result_id, combined):
    selected = set(spec.selected_bins)
    cells, groups, manifest = [], [], []
    for group in sorted(tally.coordinates):
        group_coordinates = tally.coordinates.pop(group)
        observed = failed = 0
        for (y, x), (n, k) in sorted(group_coordinates.items()):
            cells.append(dict(**evidence, group_id=group, row=y, col=x, observation_count=n,
                              fail_count=k, fail_rate=k/n))
            observed += n
            failed += k
        measurements = tally.measurement_counts[group]
        groups.append(dict(group_id=group, wafer_count=len(tally.group_wafers[group]), measurement_count=measurements,
                           observation_count=observed, fail_count=failed, fail_rate=failed/observed if observed else None))
        manifest.append(dict(**evidence, map_type='cummap', group_id=group, member_count=measurements,
            grouping_mode='selection_set' if combined else 'explicit_groups',
            measurement_policy='All distinct DF_BIN_JSON measurements, including retests',
            numerator_mode='selected_bins' if selected else 'defined_fail_bins',
            numerator_bins_json=json.dumps(sorted(selected)), source_result_ids_json=json.dumps([source_result_id])))
    return cells, groups, manifest


def _summarize(rows, spec, patterns, source_result_id, *, lot_ids=(), wf_ids=(), matrix=None, spool_dir=None):
    is_fail = _fail_rule(spec, patterns)
    if matrix and 'columns' in matrix:
        from .map_matrix_counts import summarize_matrix
        return summarize_matrix(rows, spec, is_fail, source_result_id, matrix, lot_ids, wf_ids, spool_dir)

    evidence = dict(contract_version=WAFER_MAP_CONTRACT_VERSION, selection_id=source_result_id)
    tally = _tally(rows, is_fail, evidence, source_result_id)
    cells, groups, manifest = _group_rows(tally, spec, evidence, source_result_id, combined=not matrix)
    missing, conflicts, members = tally.missing, tally.conflicts, tally.members
    found = {(lot, wf) for _, lot, wf in tally.wafers}
    missing_lots = sorted(set(lot_ids) - {lot for lot, _ in found})
    missing_wafers = sorted(set(wf_ids) - {wf for _, wf in found})
    missing_pairs = [[lot, wf] for lot in lot_ids for wf in wf_ids if (lot, wf) not in found]
    coverage_gaps = bool(missing or conflicts or missing_lots or missing_wafers or missing_pairs)
    facts = dict(missing_requests=dict(lot_ids=missing_lots, wf_ids=missing_wafers, lot_wafers=missing_pairs),
                 source_exhausted=True, grouping_complete=not (missing or conflicts), matrix=matrix or None,
                 wafer_count=len(tally.wafers), measurement_count=len(tally.seen), included_measurement_count=len(members),
                 included_wafer_count=len(set().union(*tally.group_wafers.values())),
                 missing_group_measurements=missing, conflicting_group_measurements=conflicts,
                 duplicate_measurement_count=tally.duplicates, die_observations=sum(g['observation_count'] for g in groups))
    tables = [ResultTable(table_id=table_id, title=table_id, rows=records, complete=True)
              for table_id, records in [('wafer_map_groups', groups), ('wafer_map_cells', cells),
                                        ('wafer_map_members', members), ('wafer_map_manifest', manifest)]]
    status = 'partial' if coverage_gaps else ('success' if members else 'empty')
    return ToolResult(scope={'map_aggregate': facts}, tables=tables,
                      summary=f'Cummap: {len(groups)} groups, {len(members)}/{len(tally.seen)} measurements grouped; '
                              f'{missing} missing and {conflicts} ambiguous group assignments.',
                      status=status)


def aggregate_wafer_maps(args, source_result_id='oracle:DF_BIN_JSON', *, spool_dir=None):
    from .load_wafer_maps import _connection, _configure_cursor, _filters, _load_symbol_patterns
    from .map_aggregate_plot import cummap_artifact
    from .map_page_result import map_conditions, map_period, partial_reasons

    with _connection() as connection, connection.cursor() as cursor:
        _configure_cursor(cursor)
        matrix = resolve_matrix(cursor, args) if args.aggregate.matrix else {}
        sql, binds = _group_query(args, matrix)
        if args.lot_cd and args.oper:
            dimensions = [(args.lot_cd, args.oper)]
        else:
            where, filters = _filters(args)
            cursor.execute(f"SELECT DISTINCT LOT_CD, {canonical_process_sql('OPER_DET_DESC')} FROM DF_BIN_JSON WHERE "
                           + (where or '1=1'), filters)
            dimensions = cursor.fetchall()
        patterns = _load_symbol_patterns(cursor, [dict(lot_cd=p, oper=t) for p, t in dimensions])
        cursor.execute(sql, binds)
        columns = [entry[0].lower() for entry in cursor.description]
        result = _summarize((dict(zip(columns, values)) for values in cursor), args.aggregate, patterns,
                            source_result_id, lot_ids=args.lot_ids, wf_ids=args.wf_ids, matrix=matrix,
                            spool_dir=spool_dir)
    conditions = map_conditions(args)
    result.scope['applied_conditions'] = conditions
    result.scope['map_aggregate'] = {'period': map_period(args), **result.scope['map_aggregate']}
    result.scope['filters'] = args.model_dump(mode='json', exclude={'max_measurements', 'max_dies', 'measurement_offset'})
    reasons = partial_reasons(result.scope['map_aggregate'])
    result.summary = (f'{conditions} {result.summary}'
                      + (' 부분 결과 이유: ' + '; '.join(reasons) + '.' if reasons else ''))
    tables = {t.table_id: t.rows for t in result.tables}
    if 'columns' not in matrix and tables['wafer_map_cells']:
        result.artifacts.append(cummap_artifact(tables['wafer_map_cells'], tables['wafer_map_groups']))
    return result
