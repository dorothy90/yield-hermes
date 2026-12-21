import { artifactUrl, requestJson, YIELD_API, type ResultSummary } from './yield-api'
type GroupRow = { group_id: string; wafer_count: number; fail_rate: number }
type CellRow = { group_id: string; row: number; col: number; fail_rate: number }
type MatrixAxis = { field?: string; bucket?: string }
const axisLabels: Record<string, string> = {
  RECIPE_ID: 'RCP', EQP_ID: '설비', EQP_CH: '챔버', STEPPER_RECIPE_ID: '스테퍼 RCP',
  LOT_ID: 'LOT', LOT_CD: '제품', OPER_DET_DESC: '검사', WF_ID: '웨이퍼 번호',
}
// Results saved before aggregate.matrix took over record group_by instead.
const legacyLabels: Record<string, string> = {
  recipe: 'RCP', equipment: '설비', chamber: '챔버', stepper_recipe: '스테퍼 RCP',
  lot: 'LOT', wafer: '웨이퍼', product: '제품', test: '검사', day: '일', week: '주', month: '월',
}
const bucketLabels: Record<string, string> = { day: '일', iso_week: '주', month: '월' }

export type WaferMapGroup = { id: string; waferCount: number; failRate: number; cells: CellRow[] }
export type WaferMaps = {
  groups: WaferMapGroup[]
  label?: string
  minCol: number
  minRow: number
  columns: number
  rows: number
  low: number
  high: number
}

async function readTable<T>(sessionId: string, resultId: string, tableId: string, signal: AbortSignal, fetcher: typeof fetch) {
  const rows: T[] = []
  let total: number | undefined
  const query = new URLSearchParams({ session_id: sessionId, table_id: tableId, limit: '1000' })
  const path = YIELD_API + '/results/' + encodeURIComponent(resultId)
  for (;;) {
    query.set('offset', String(rows.length))
    const page = await requestJson<any>(fetcher, path+'?'+query, 'GET', undefined, signal)
    if (page.result_id !== resultId || page.table_id !== tableId || page.offset !== rows.length ||
        !page.complete || !Number.isSafeInteger(page.total_rows) || page.total_rows < 0 ||
        (total !== undefined && total !== page.total_rows) || !Array.isArray(page.rows) || page.rows.length > 1000) {
      throw new Error('Incomplete wafer map page')
    }
    total = page.total_rows
    rows.push(...page.rows)
    if (rows.length === page.total_rows) return rows
    if (!page.rows.length || rows.length > page.total_rows) throw new Error('Invalid wafer map page')
  }
}

function axisLabel(axis?: MatrixAxis) {
  if (!axis?.field) return undefined
  return (axis.bucket && bucketLabels[axis.bucket]) || axisLabels[axis.field] || axis.field
}

function groupMaps(groups: GroupRow[], cells: CellRow[], label?: string): WaferMaps | null {
  const byId = new Map<string, WaferMapGroup>()
  const isRate = (rate: number) => Number.isFinite(rate) && rate >= 0 && rate <= 1
  for (const group of groups) {
    if (typeof group.group_id !== 'string' || byId.has(group.group_id) ||
        !Number.isSafeInteger(group.wafer_count) || group.wafer_count < 0 || !isRate(group.fail_rate)) return null
    byId.set(group.group_id, { id: group.group_id, waferCount: group.wafer_count, failRate: group.fail_rate, cells: [] })
  }
  let minCol = Infinity, minRow = Infinity, maxCol = -Infinity, maxRow = -Infinity
  let low = 1, high = 0
  for (const cell of cells) {
    const group = byId.get(cell.group_id)
    if (!group || !Number.isSafeInteger(cell.row) || !Number.isSafeInteger(cell.col) || !isRate(cell.fail_rate)) return null
    group.cells.push(cell)
    minCol = Math.min(minCol, cell.col)
    maxCol = Math.max(maxCol, cell.col)
    minRow = Math.min(minRow, cell.row)
    maxRow = Math.max(maxRow, cell.row)
    low = Math.min(low, cell.fail_rate)
    high = Math.max(high, cell.fail_rate)
  }
  const result = [...byId.values()]
  if (!result.length || result.some(group => !group.cells.length)) return null
  return { groups: result, label, minCol, minRow, columns: maxCol - minCol + 1, rows: maxRow - minRow + 1, low, high }
}


export async function readWaferMaps(src: string, signal: AbortSignal, fetcher: typeof fetch = fetch, summary?: ResultSummary): Promise<WaferMaps | null> {
  const url = artifactUrl(src)
  if (!url) return null
  const aid = url.pathname.split('/').at(-1)!
  const sid = url.searchParams.get('session_id')!
  const rid = aid.split('.')[0]
  const result = summary ?? await requestJson<ResultSummary>(fetcher, YIELD_API+'/results/'+encodeURIComponent(rid)+'?'+new URLSearchParams({session_id:sid}), 'GET', undefined, signal)
  if(result.result_id !== rid || result.session_id !== sid) throw Error('Invalid result owner')
  const ref=result.artifact_refs.find(ref => ref.artifact_id===aid)
  if(!ref || ref.kind!=='wafer-map' || !result.is_wafer_map) return null
  const complete=new Set(result.tables.filter(table => table.complete).map(table => table.table_id))
  if(!complete.has('wafer_map_groups') || !complete.has('wafer_map_cells')) return null
  const aggregate=result.scope?.map_aggregate as {group_by?:string;matrix?:{rows?:MatrixAxis;columns?:MatrixAxis}|null}|undefined
  const matrix=aggregate?.matrix
  if(matrix?.columns) return null
  const [groups,cells]=await Promise.all([
    readTable<GroupRow>(sid,rid,'wafer_map_groups',signal,fetcher),
    readTable<CellRow>(sid,rid,'wafer_map_cells',signal,fetcher),
  ])
  return groupMaps(groups,cells,axisLabel(matrix?.rows) ?? legacyLabels[aggregate?.group_by ?? ''])
}
