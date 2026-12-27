"""Bind schema-validated DF_BIN_JSON and process-history axes to each source measurement."""
from collections import defaultdict
from datetime import date
from functools import lru_cache
import hashlib
import json
import os
from typing import Literal

from pydantic import Field, model_validator

from .process_names import canonical_process_sql
from .types import Contract


class MatrixAxis(Contract):
    source: Literal['map', 'legend'] = Field(description='map = DF_BIN_JSON measurement, legend = DF_WF_LEGEND process visit.')
    field: str = Field(min_length=1, max_length=128, description=(
        'Exact scalar column name from list_tables for the source. Process history is legend RECIPE_ID (RCP), '
        'EQP_ID (equipment), EQP_CH (chamber) or STEPPER_RECIPE_ID; map LOT_ID, LOT_CD (product) and '
        'OPER_DET_DESC (test) group the measurements themselves. DF_BIN_JSON.WF_ID is the wafer slot across LOTs; '
        'rows LOT_ID with columns WF_ID gives one map per wafer.'))
    operation: str | None = Field(default=None, min_length=1, max_length=500, description=(
        'For legend only, the manufacturing process name or ID as requested. For the first call copy it verbatim '
        'from the user message, including any apparent misspelling; it matches DF_WF_LEGEND.OPER_DET_DESC '
        'case-insensitively or OPER_ID exactly within the product. On no unique match check its process list.'))
    bucket: Literal['day', 'iso_week', 'month'] | None = Field(default=None, description=(
        'Optional time bucket on an explicit date/time field. DF_BIN_JSON.END_TM uses the map measurement end, '
        'legend.END_TM uses the selected process visit end.'))

    @model_validator(mode='after')
    def operation_scope(self):
        if (self.source == 'legend') != bool(self.operation and self.operation.strip()):
            raise ValueError('An operation is required only for a legend axis.')
        return self


class MapMatrix(Contract):
    rows: MatrixAxis = Field(description='One cumulative map per observed value of this axis.')
    columns: MatrixAxis | None = Field(default=None, description=(
        'Optional second axis. With it, each observed rows × columns pair produces one map in a grid.'))


_TABLES = {'map': 'DF_BIN_JSON', 'legend': 'DF_WF_LEGEND'}
# Fields the former group_by option read without the dictionary: a table reached through a synonym or view
# has no USER_TAB_COLUMNS rows, and its grouped maps must keep working.
_KNOWN_FIELDS = {
    ('DF_BIN_JSON', 'LOT_ID'): 'text', ('DF_BIN_JSON', 'LOT_CD'): 'text', ('DF_BIN_JSON', 'OPER_DET_DESC'): 'text',
    ('DF_BIN_JSON', 'WF_ID'): 'number', ('DF_BIN_JSON', 'START_TM'): 'time', ('DF_BIN_JSON', 'END_TM'): 'time',
    ('DF_WF_LEGEND', 'RECIPE_ID'): 'text', ('DF_WF_LEGEND', 'EQP_ID'): 'text', ('DF_WF_LEGEND', 'EQP_CH'): 'text',
    ('DF_WF_LEGEND', 'STEPPER_RECIPE_ID'): 'text',
}
_TIME_FORMATS = {'day': 'YYYY-MM-DD', 'iso_week': 'IYYY-"W"IW', 'month': 'YYYY-MM'}


def resolve_operation(cursor, requested, product):
    terms = 'AND LOT_CD = :lot_cd' if product else ''
    binds = {'lot_cd': product} if product else {}
    cursor.execute(f'''SELECT DISTINCT OPER_ID FROM DF_WF_LEGEND
        WHERE (OPER_ID = :requested_oper OR UPPER(OPER_DET_DESC) = UPPER(:requested_oper)) {terms}''',
        dict(binds, requested_oper=requested.strip()))
    operations = cursor.fetchmany(2)
    if len(operations) != 1 or not operations[0][0]:
        raise ValueError('Expected one matching DF_WF_LEGEND process. Specify its exact OPER_ID or name.')
    return operations[0][0]


def _kind(data_type):
    if data_type == 'DATE' or data_type.startswith('TIMESTAMP'):
        return 'time'
    if data_type in ('NUMBER', 'FLOAT', 'BINARY_FLOAT', 'BINARY_DOUBLE'):
        return 'number'
    if data_type in ('CHAR', 'VARCHAR2', 'NCHAR', 'NVARCHAR2'):
        return 'text'
    return None


def _resolve_axis(cursor, axis, columns, operations, product):
    field = axis.field.strip().upper()
    table = _TABLES[axis.source]
    kind = columns.get((table, field))
    if not kind:
        available = ', '.join(name for owner, name in columns if table == owner)
        raise ValueError(f'Unsupported {table} axis {field!r}. Eligible fields: {available}.')
    legacy_time_text = (axis.source, field, kind) == ('legend', 'END_TM', 'text')
    if legacy_time_text:
        kind = 'time'
    if axis.bucket and kind != 'time':
        raise ValueError(f'Time bucket requires a date/time axis, got {table}.{field}.')
    descriptor = dict(source=axis.source, field=field, value_type=kind)
    if legacy_time_text:
        descriptor['legacy_time_text'] = True
    if axis.operation:
        if axis.operation not in operations:
            operations[axis.operation] = resolve_operation(cursor, axis.operation, product)
        descriptor.update(operation=operations[axis.operation], operation_name=axis.operation)
    if axis.bucket:
        descriptor['bucket'] = axis.bucket
    return descriptor


def resolve_matrix(cursor, args):
    """Resolve the requested axes; the result has a 'columns' key only for a two-axis grid."""
    cursor.execute("""SELECT table_name,column_name,data_type FROM USER_TAB_COLUMNS
        WHERE table_name IN ('DF_BIN_JSON','DF_WF_LEGEND') ORDER BY column_id""")
    columns = { (table, name): _kind(typ) for table, name, typ in cursor.fetchall() if _kind(typ) }
    owned = {table for table, _ in columns}
    columns.update({key: kind for key, kind in _KNOWN_FIELDS.items() if key[0] not in owned})
    operations = {}
    requested = args.aggregate.matrix
    matrix = {role: _resolve_axis(cursor, axis, columns, operations, args.lot_cd)
              for role, axis in (('rows', requested.rows), ('columns', requested.columns)) if axis is not None}
    if 'columns' in matrix and _axis_identity(matrix['rows']) == _axis_identity(matrix['columns']):
        raise ValueError('Choose two distinct axes.')
    return matrix


def _axis_identity(axis):
    return (axis['source'], axis['field'], axis.get('operation', ''), axis.get('bucket', ''), axis['value_type'])


def _expression(alias, axis):
    field = axis['field'].replace('"', '""')
    expr = f'{alias}."{field}"'
    if (axis['source'], axis['field']) == ('map', 'OPER_DET_DESC'):
        expr = canonical_process_sql(expr)  # one group per test, whichever way its rows spell it
    if axis['source'] == 'legend' and axis['field'] == 'END_TM' and axis.get('legacy_time_text'):
        expr = f"""TO_DATE({expr} DEFAULT NULL ON CONVERSION ERROR, 'YYYY-MM-DD HH24:MI:SS')"""
    if axis.get('bucket'):
        expr = f"""TO_CHAR({expr}, '{_TIME_FORMATS[axis["bucket"]]}')"""
    return expr


def matrix_sql(base, binds, matrix):
    values = {}
    by_operation = defaultdict(list)
    for key, name in [('rows', 'row_value'), ('columns', 'column_value')]:
        axis = matrix[key]
        if axis['source'] == 'legend':
            by_operation[axis['operation']].append((name, axis))
        else:
            values[name] = _expression('m', axis)
    joins, no_history, conflicts, missing = [], [], [], []
    for i, (operation, axes) in enumerate(by_operation.items()):
        alias = f'l{i}'
        bind = f'matrix_oper_{i}'
        binds[bind] = operation
        product = 'AND h.LOT_CD = :lot_cd' if 'lot_cd' in binds else ''
        distinct = ', '.join(f'{_expression("h", axis)} AS {name}' for name, axis in axes)
        present = ' AND '.join(f'{name} IS NOT NULL' for name, _ in axes)
        # MIN is read only when the complete distinct tuple is unique.
        picked = ', '.join(f'MIN({name}) AS {name}' for name, _ in axes)
        joins.append(f'''LEFT JOIN (
            SELECT lot_cd, lot_id, wf_id, {picked}, COUNT(*) AS visit_tuples,
                   COUNT(CASE WHEN {present} THEN 1 END) AS complete_tuples
            FROM (SELECT DISTINCT h.lot_cd,h.lot_id,h.wf_id,{distinct}
                  FROM DF_WF_LEGEND h WHERE h.OPER_ID=:{bind} {product})
            GROUP BY lot_cd,lot_id,wf_id
        ) {alias} ON {alias}.lot_cd=m.lot_cd AND {alias}.lot_id=m.lot_id AND {alias}.wf_id=TO_CHAR(m.wf_id)''')
        no_history.append(f'{alias}.visit_tuples IS NULL')
        conflicts.append(f'{alias}.complete_tuples > 1')
        missing.append(f'{alias}.visit_tuples > {alias}.complete_tuples')
        for name, _ in axes:
            values[name] = f'{alias}.{name}'
    missing.extend(f'{expr} IS NULL' for expr in values.values())
    cases = [(no_history, 'missing_history'), (conflicts, 'conflict'), (missing, 'missing_value')]
    state = 'CASE ' + ' '.join(f"WHEN {' OR '.join(terms)} THEN '{result}'" for terms, result in cases if terms) + ' END'
    return f'''SELECT m.LOT_CD, {canonical_process_sql('m.OPER_DET_DESC')} AS oper, m.LOT_ID, m.WF_ID, m.START_TM, m.END_TM,
        {values["row_value"]} AS row_value, {values["column_value"]} AS column_value,
        {state} AS group_issue, m.MAP_VAL_JSON FROM {base} {" ".join(joins)}''', binds


def matrix_grouping(matrix):
    axes = [_axis_identity(matrix[key]) for key in ('rows', 'columns')]

    @lru_cache(maxsize=8192)
    def identify(row_value, column_value):
        values = [v.isoformat() if isinstance(v, date) else v for v in (row_value, column_value)]
        key = json.dumps(sorted(zip(axes, values)), ensure_ascii=False, separators=(',', ':'))
        return hashlib.sha256(key.encode()).hexdigest(), values

    return identify


def coordinate_budget():
    setting = 'HARNESS_MAP_MATRIX_MAX_COORDINATES'
    try:
        budget = int(os.environ.get(setting, '500000'))
    except ValueError:
        budget = 0
    if budget < 1:
        raise ValueError(f'{setting} must be a positive integer.')
    return budget
