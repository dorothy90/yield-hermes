import { expect, it } from 'vitest'
import type { BinMap, DefectItem } from './defect-wafers-api'
import { filterItems, fullDate, itemPrompt, itemStats, operOptions, shortDate, waferPrompt, yieldPercent } from './defect-wafers-model'

function item(id: string, title: string, oper: string | null, pairs: [string, number][]): DefectItem {
  const wafers = pairs.map(([lot_id, wf_id], i) => ({ seq: i + 1, order: i + 1, lot_id, wf_id, registered_at: null })).reverse()
  return { id, title, oper, last_registered_at: null, wafers }
}
const edge = item('t_1', 'Edge Ring', 'STEP-B', [['SYN1A', 1], ['SYN1A', 2], ['SYN2B', 3]])
const spot = item('t_2', '중앙 스팟', 'STEP-A', [['SYN2B', 7]])
const scratch = item('t_3', '스크래치', null, [['QQ9', 1]])
const all = [edge, spot, scratch]

it('finds items by title or LOT in any case, within the chosen process, in the given order', () => {
  expect(filterItems(all, '', '')).toEqual(all)
  expect(filterItems(all, ' edge ', '')).toEqual([edge])
  expect(filterItems(all, 'syn2b', '')).toEqual([edge, spot])
  expect(filterItems(all, 'syn2b', 'STEP-A')).toEqual([spot])
  expect(filterItems(all, 'nothing', '')).toEqual([])
})

it('offers exactly the processes the items have', () => {
  expect(operOptions([...all, edge])).toEqual(['STEP-A', 'STEP-B'])
  expect(operOptions([scratch])).toEqual([])
})

it('counts wafers and distinct LOTs', () => {
  expect(itemStats(edge)).toEqual({ waferCount: 3, lotCount: 2 })
})

it('writes dates in local time and a dash for an unknown one', () => {
  const local = new Date(2026, 0, 5, 9).toISOString()
  expect([shortDate(local), fullDate(local)]).toEqual(['01.05', '2026.01.05'])
  expect([shortDate(null), fullDate(null)]).toEqual(['—', '—'])
})

it('shows the pass share with one decimal', () => {
  expect(yieldPercent({ pass_count: 790, die_count: 812 } as BinMap)).toBe('97.3%')
})

it('asks about a whole item by its id, wafers in registration order', () => {
  const prompt = itemPrompt(edge)
  expect(prompt).toContain("'Edge Ring'(wafer_item_id=t_1)")
  expect(prompt).toContain('공정: STEP-B')
  expect(prompt).toContain('등록 웨이퍼 3장: SYN1A W01·W02, SYN2B W03')
  expect(prompt).toContain('load_wafer_maps(wafer_item_id="t_1")')
  expect(itemPrompt(scratch)).not.toContain('공정')
})

it('names at most 30 wafers of a large item', () => {
  const prompt = itemPrompt(item('t_4', '많음', null, Array.from({ length: 33 }, (_, i) => ['L', i + 1])))
  expect(prompt).toContain('등록 웨이퍼 33장')
  expect(prompt).toContain('W30 외 3장')
  expect(prompt).not.toContain('W31')
})

it('asks about one wafer by its exact pair, with the measured process when the item has none', () => {
  const prompt = waferPrompt(edge, edge.wafers[0], 'ignored')
  expect(prompt).toContain('LOT SYN2B 웨이퍼 3')
  expect(prompt).toContain('wafer_groups=[{"label":"Edge Ring","lot_id":"SYN2B","wf_ids":[3]}], oper="STEP-B"')
  expect(prompt).not.toContain('SYN1A')
  expect(waferPrompt(scratch, scratch.wafers[0], 'STEP-C')).toContain('oper="STEP-C"')
  expect(waferPrompt(scratch, scratch.wafers[0], null)).not.toMatch(/공정|oper/)
})
