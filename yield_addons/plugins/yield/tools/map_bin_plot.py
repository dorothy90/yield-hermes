"""Render individual DF_BIN_JSON measurements with their original coordinates and bin symbols."""
from collections import Counter, defaultdict
from html import escape
from itertools import groupby
import json
from operator import itemgetter

from plotly import graph_objects as go
from plotly.subplots import make_subplots

from ..domain.bin_mapping import PASS_BIN
from .types import WAFER_MAP_CONTRACT_VERSION
from .types import ResultTable
from .map_aggregate_plot import _coordinate_axis
from .load_wafer_maps import OTHER_COLOR, OTHER_LABEL, PASS_COLOR, PASS_LABEL, fail_class


UNGROUPED = 'all'  # selection_id / group_id of a call that named no groups
UNGROUPED_COLUMNS = 4


def _order(dies):
    d = dies[0]
    return d['lot_id'], d['wf_id'], d['end_tm'] or '', d['start_tm'] or '', d['measurement_id']


def _trace(dies, label, classes=None):
    x = _coordinate_axis(die['col'] for die in dies)
    y = _coordinate_axis(die['row'] for die in dies)
    xi = {coordinate: i for i, coordinate in enumerate(x)}
    yi = {coordinate: i for i, coordinate in enumerate(y)}
    z = [[None] * len(x) for _ in y]
    bins = [[None] * len(x) for _ in y]
    for die in dies:
        row, col = yi[die['row']], xi[die['col']]
        left, right = die['left_bin'], die['right_bin']
        z[row][col] = int(left != PASS_BIN) + 2 * int(right != PASS_BIN)
        bins[row][col] = [left, right]
        if classes is not None:
            name = classes['name'](die)
            z[row][col] = classes['index'][name]
            bins[row][col].append(name)
    hover = '좌측 BIN %{customdata[0]} · 우측 BIN %{customdata[1]}' + ('' if classes is None else '<br>%{customdata[2]}')
    meta = {k: dies[0][k] for k in ('lot_id', 'wf_id', 'oper', 'measurement_id', 'start_tm', 'end_tm')}
    return go.Heatmap(x=x, y=y, z=z, customdata=bins, meta=dict(label=label, **meta),
        coloraxis='coloraxis', hoverongaps=False,
        hovertemplate='행 %{y} · 열 %{x}<br>' + hover + '<extra></extra>')


def _fail_classes(panels, fail_colors):
    """One shared category index for the figure: pass, then the fails drawn here by PRMT_SEQ, then unclassified."""
    if not fail_colors or fail_colors['status'] != 'applied':
        return None
    fails, codes = fail_colors['fails'], fail_colors['codes']
    counts = Counter(fail_class(die, codes) for selected in panels.values() for dies in selected.values() for die in dies)
    names = sorted((name for name in counts if name in fails), key=lambda name: (fails[name]['seq'], name))
    names = [PASS_LABEL] * (PASS_LABEL in counts) + names + [OTHER_LABEL] * (OTHER_LABEL in counts)
    colors = {**{name: fails[name]['color'] for name in fails}, PASS_LABEL: PASS_COLOR, OTHER_LABEL: OTHER_COLOR}
    return dict(name=lambda die: fail_class(die, codes), index={name: i for i, name in enumerate(names)},
                colors=[colors[name] for name in names], ticktext=[f'{name} ({counts[name]})' for name in names])


def binmaps(die_rows, groups, source_id, *, added_groups=None, fail_colors=None):
    """One panel per measurement: by the caller's ``groups``, or without any in one LOT, wafer, time sequence."""
    measurements = defaultdict(list)
    for _, rows in groupby(die_rows, key=itemgetter('measurement_id')):
        dies = list(rows)
        measurements[dies[0]['lot_id'], dies[0]['wf_id']].append(dies)
    panels = {}
    for group in groups:
        selected = panels.setdefault(group['label'], {})
        for wf in group['wf_ids']:
            for dies in measurements[group['lot_id'], wf]:
                selected[dies[0]['measurement_id']] = dies
    if not groups:
        ordered = sorted((dies for wafer in measurements.values() for dies in wafer), key=_order)
        panels[UNGROUPED] = {dies[0]['measurement_id']: dies for dies in ordered}

    is_saved_item = added_groups is not None
    added = {(group['lot_id'], wf) for group in (added_groups or []) for wf in group['wf_ids']}
    max_columns = 3 if is_saved_item else 2 if groups else UNGROUPED_COLUMNS
    columns = min(max_columns, max(len(selected) for selected in panels.values()))
    classes = _fail_classes(panels, fail_colors)
    titles, traces, members, manifest = [], [], [], []
    for label, selected in panels.items():
        if not selected:
            continue
        evidence = dict(contract_version=WAFER_MAP_CONTRACT_VERSION, selection_id=label, group_id=label)
        for identity, dies in selected.items():
            d = dies[0]
            position = len(titles)
            trace = _trace(dies, label if groups else None, classes)
            traces.append((position // columns + 1, position % columns + 1, trace))
            title = f"{escape(label)} · {escape(d['lot_id'])} #{d['wf_id']}"
            if is_saved_item:
                title = f"{escape(d['lot_id'])} · W{int(d['wf_id']):02d}"
                if (d['lot_id'], d['wf_id']) in added:
                    title += ' · 신규'
            elif not groups:
                title = f"{escape(d['lot_id'])} / WF {d['wf_id']}"
            if len(measurements[d['lot_id'], d['wf_id']]) > 1:
                title += f"<br>{escape(str(d['oper']))} · {escape(str(d['end_tm']))}"
            titles.append(title)
            members.append(dict(**evidence, source_result_id=source_id, lot_id=d['lot_id'],
                                wf_id=d['wf_id'], measurement_id=identity))
        titles.extend([''] * (-len(titles) % columns))
        manifest.append(dict(**evidence, map_type='binmap', grouping_mode='selection_set',
            member_count=len(selected), measurement_policy='All distinct DF_BIN_JSON measurements, including retests',
            numerator_mode='defined_fail_bins', numerator_bins_json='[]', source_result_ids_json=json.dumps([source_id])))
    rows = len(titles) // columns
    figure = make_subplots(rows=rows, cols=columns, subplot_titles=titles, vertical_spacing=0.3 / rows)
    for row, col, trace in traces:
        figure.add_trace(trace, row=row, col=col)
    colors = ['#c7d8ce', '#e69443', '#697bd1', '#b14559']
    ticktext = ['통과', '좌측 불량', '우측 불량', '양측 불량']
    if classes is not None:
        colors, ticktext = classes['colors'], classes['ticktext']
    n = len(colors)
    scale = [(position, color) for i, color in enumerate(colors) for position in (i/n, (i+1)/n)]
    figure.update_xaxes(constrain='domain', showgrid=False, zeroline=False)
    figure.for_each_yaxis(lambda axis: axis.update(scaleanchor=axis.anchor, scaleratio=1,
        autorange='reversed', constrain='domain', showgrid=False, zeroline=False))
    operations = list(dict.fromkeys(d['oper'] for d in die_rows if d['oper']))
    title = f"{' · '.join(operations)} 웨이퍼 맵".strip()
    if is_saved_item:
        wafer_count = len({(m['lot_id'], m['wf_id']) for m in members})
        title = f"{groups[0]['label']} · {title} · {wafer_count}장"
    figure.update_layout(title=escape(title), template='plotly_white', autosize=True, height=120 + rows * 320,
        margin=dict(l=40, r=30, t=95, b=35), coloraxis=dict(cmin=-0.5, cmax=n - 0.5, colorscale=scale,
            colorbar=dict(tickvals=list(range(n)), ticktext=ticktext,
                          thickness=12, len=min(1, max(0.9, n * 0.05) / rows))))
    report_height = """document.body.style.margin = '0';
        const height = document.getElementById('{plot_id}').offsetHeight;
        window.parent.postMessage({type: 'yield-table-height', height}, '*');"""
    artifact = dict(title=title, mime='text/html', data=figure.to_html(include_plotlyjs=True, full_html=True,
        config={'responsive': True, 'displaylogo': False}, post_script=report_height))
    tables = [ResultTable(table_id=name, title=name, rows=records, complete=True)
              for name, records in [('wafer_map_members', members), ('wafer_map_manifest', manifest)]]
    return artifact, tables
