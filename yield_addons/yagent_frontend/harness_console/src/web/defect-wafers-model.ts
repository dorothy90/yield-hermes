import type { BinMap, DefectItem, DefectWafer } from './defect-wafers-api'

const PROMPT_WAFERS = 30
export const NONE = '—'

export function operOptions(items: DefectItem[]): string[] {
  return [...new Set(items.flatMap(item => item.oper ?? []))].sort()
}

/** Items whose title or any LOT contains `query`, in the given order. An empty `oper` means every process. */
export function filterItems(items: DefectItem[], query: string, oper: string): DefectItem[] {
  const needle = query.trim().toLowerCase()
  return items.filter(item => (!oper || item.oper === oper) &&
    [item.title, ...item.wafers.map(wafer => wafer.lot_id)].some(text => text.toLowerCase().includes(needle)))
}

export function itemStats(item: DefectItem) {
  return { waferCount: item.wafers.length, lotCount: new Set(item.wafers.map(wafer => wafer.lot_id)).size }
}

function dateParts(iso: string) {
  const date = new Date(iso)
  const two = (value: number) => String(value).padStart(2, '0')
  return [String(date.getFullYear()), two(date.getMonth() + 1), two(date.getDate())]
}
export const fullDate = (iso: string | null) => iso ? dateParts(iso).join('.') : NONE
export const shortDate = (iso: string | null) => iso ? dateParts(iso).slice(1).join('.') : NONE

export const yieldPercent = (map: BinMap) => (100 * map.pass_count / map.die_count).toFixed(1) + '%'
export const waferName = (wafer: DefectWafer) => `LOT ${wafer.lot_id} · WF ${wafer.wf_id}`

export function itemPrompt(item: DefectItem): string {
  const oldestFirst = [...item.wafers].reverse()
  const byLot = new Map<string, string[]>()
  for (const wafer of oldestFirst.slice(0, PROMPT_WAFERS)) {
    byLot.set(wafer.lot_id, [...(byLot.get(wafer.lot_id) ?? []), 'W' + String(wafer.wf_id).padStart(2, '0')])
  }
  const rest = oldestFirst.length - PROMPT_WAFERS
  const wafers = [...byLot].map(([lot, names]) => `${lot} ${names.join('·')}`).join(', ') + (rest > 0 ? ` 외 ${rest}장` : '')
  return [
    `저장된 불량 항목 '${item.title}'(wafer_item_id=${item.id})을 분석해 줘.`,
    ...(item.oper ? [`공정: ${item.oper}`] : []),
    `등록 웨이퍼 ${item.wafers.length}장: ${wafers}`,
    `load_wafer_maps(wafer_item_id=${JSON.stringify(item.id)})로 맵을 불러온 뒤 공통 불량 패턴과 의심 원인을 정리해 줘.`,
  ].join('\n')
}

/** `measuredOper` is the process of the shown map, for items registered without one. */
export function waferPrompt(item: DefectItem, wafer: DefectWafer, measuredOper: string | null): string {
  const oper = item.oper ?? measuredOper
  const groups = JSON.stringify([{ label: item.title, lot_id: wafer.lot_id, wf_ids: [wafer.wf_id] }])
  return [
    `'${item.title}' 항목의 LOT ${wafer.lot_id} 웨이퍼 ${wafer.wf_id}를 분석해 줘.`,
    ...(oper ? [`공정: ${oper}`] : []),
    `load_wafer_maps(wafer_groups=${groups}${oper ? `, oper=${JSON.stringify(oper)}` : ''})로 이 웨이퍼 맵을 불러와 불량 분포와 의심 원인을 정리해 줘.`,
  ].join('\n')
}
