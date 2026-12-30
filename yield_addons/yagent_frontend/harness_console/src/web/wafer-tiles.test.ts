import { expect, it } from 'vitest'
import { CHUNK, decodeGrid, pageNumbers, paletteOf, parseChunk, tilePixels, yieldText, type WaferTile } from './wafer-tiles'

const owner = { result_id: 'a'.repeat(32), session_id: 's' }
const legend = [{ index: 1, name: '통과', color: '#c7d8ce', count: 2 }, { index: 7, name: 'EDGE(E)', color: '#102030', count: 1 }]
const tile = (index: number, grid = [1, 7, 0, 1]): WaferTile => ({ index, lot_id: 'LOTA', wf_id: 1, measurement_id: 'm', lot_cd: null, oper: null,
  start_tm: null, end_tm: null, die_count: 3, pass_count: 2, rows: 2, cols: 2, grid: btoa(String.fromCharCode(...grid)) })
const body = { ...owner, total: 25, offset: CHUNK, limit: CHUNK, color_mode: 'fail_name', legend, wafers: [tile(24)] }

it('turns class bytes into opaque legend colors and leaves places without a die transparent', () => {
  expect([...decodeGrid(tile(0))]).toEqual([1, 7, 0, 1])
  const bytes = new Uint8Array(tilePixels(tile(0), paletteOf(legend)).buffer)
  expect([...bytes]).toEqual([0xc7, 0xd8, 0xce, 255, 0x10, 0x20, 0x30, 255, 0, 0, 0, 0, 0xc7, 0xd8, 0xce, 255])
})
it('accepts the page it asked for', () => {
  expect(parseChunk(body, owner, 1).wafers).toHaveLength(1)
})
it.each([
  ['another result', { result_id: 'b'.repeat(32) }], ['another session', { session_id: 'other' }], ['another offset', { offset: 0 }],
  ['a missing wafer', { wafers: [] }], ['a grid of the wrong size', { wafers: [tile(24, [1, 7, 0])] }],
  ['a class the legend does not name', { wafers: [tile(24, [1, 2, 0, 1])] }], ['more passes than dies', { wafers: [{ ...tile(24), pass_count: 4 }] }],
  ['a color that is not one', { legend: [{ ...legend[0], color: 'url(//x)' }, legend[1]] }],
])('rejects %s', (_name, change) => {
  expect(() => parseChunk({ ...body, ...change }, owner, 1)).toThrow()
})
it('offers the ends and the neighbours of the page', () => {
  expect(pageNumbers(4, 21)).toEqual([0, '…', 3, 4, 5, '…', 20])
  expect(pageNumbers(0, 21)).toEqual([0, 1, '…', 20])
  expect(pageNumbers(20, 21)).toEqual([0, '…', 19, 20])
  expect(pageNumbers(1, 3)).toEqual([0, 1, 2])
  expect(pageNumbers(0, 1)).toEqual([0])
})
it('shows the yield to one decimal', () => {
  expect(yieldText({ pass_count: 2079, die_count: 2821 })).toBe('73.7%')
})
