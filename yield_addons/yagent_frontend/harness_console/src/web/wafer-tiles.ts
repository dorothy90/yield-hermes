import { queryOptions } from '@tanstack/react-query'
import { employeeKey, requestJson, YIELD_API, type ResultSummary } from './yield-api'

/** Tiles per request and per page: every view reads the same chunks, so one cache entry serves them all. */
export const CHUNK = 24

export interface LegendEntry { index: number; name: string; color: string; count: number }
/** One measurement of one wafer. `grid` is base64 of rows * cols class indexes, 0 where there is no die. */
export interface WaferTile {
  index: number; lot_id: string; wf_id: number; measurement_id: string; lot_cd: string | null; oper: string | null
  start_tm: string | null; end_tm: string | null; die_count: number; pass_count: number
  rows: number; cols: number; grid: string
}
export interface WaferChunk { total: number; legend: LegendEntry[]; wafers: WaferTile[] }

export const hasDieTable = (result: ResultSummary) =>
  result.tables.some(table => table.table_id === 'wafer_map_dies' && table.total_rows > 0)

const isCount = (value: unknown): value is number => Number.isSafeInteger(value) && (value as number) >= 0

export function decodeGrid(tile: WaferTile): Uint8Array {
  const grid = Uint8Array.from(atob(tile.grid), char => char.charCodeAt(0))
  if (grid.length !== tile.rows * tile.cols) throw Error('Invalid wafer grid')
  return grid
}

/** The one check of a server chunk; the views trust its result. */
export function parseChunk(data: unknown, owner: Pick<ResultSummary, 'result_id' | 'session_id'>, chunk: number): WaferChunk {
  const body = data as WaferChunk & { result_id: string; session_id: string; offset: number }
  if (body?.result_id !== owner.result_id || body.session_id !== owner.session_id || body.offset !== chunk * CHUNK ||
      !isCount(body.total) || !Array.isArray(body.legend) || !Array.isArray(body.wafers) ||
      body.wafers.length !== Math.min(CHUNK, Math.max(0, body.total - body.offset))) throw Error('Invalid wafer page')
  const known = new Uint8Array(256)
  known[0] = 1
  for (const entry of body.legend) {
    if (!isCount(entry.index) || entry.index < 1 || entry.index > 255 || typeof entry.name !== 'string' || !/^#[0-9a-f]{6}$/i.test(entry.color)) throw Error('Invalid wafer legend')
    known[entry.index] = 1
  }
  body.wafers.forEach((tile, i) => {
    if (tile.index !== body.offset + i || typeof tile.lot_id !== 'string' || !isCount(tile.wf_id) || !isCount(tile.rows) || !isCount(tile.cols) ||
        !isCount(tile.die_count) || !isCount(tile.pass_count) || tile.die_count < 1 || tile.pass_count > tile.die_count ||
        !decodeGrid(tile).every(value => known[value])) throw Error('Invalid wafer tile')
  })
  return body
}

/** A published result never changes, so a chunk never goes stale; it is dropped a minute after its last view. */
export const waferChunkQuery = (result: ResultSummary, chunk: number, fetcher: typeof fetch) => queryOptions({
  queryKey: [employeeKey(), result.session_id, result.result_id, 'wafers', chunk],
  staleTime: Infinity, gcTime: 60_000, retry: false,
  queryFn: async ({ signal }) => parseChunk(await requestJson(fetcher,
    `${YIELD_API}/results/${encodeURIComponent(result.result_id)}/wafers?` +
      new URLSearchParams({ session_id: result.session_id, offset: String(chunk * CHUNK), limit: String(CHUNK) }),
    'GET', undefined, signal), result, chunk),
})

/** Class index to a canvas pixel (ABGR, as ImageData reads it on a little-endian machine); 0 stays transparent. */
export function paletteOf(legend: LegendEntry[]): Uint32Array {
  const palette = new Uint32Array(256)
  for (const { index, color } of legend) {
    const rgb = parseInt(color.slice(1), 16)
    palette[index] = (0xff000000 | (rgb & 0xff) << 16 | rgb & 0xff00 | rgb >> 16) >>> 0
  }
  return palette
}
export const tilePixels = (tile: WaferTile, palette: Uint32Array) => Uint32Array.from(decodeGrid(tile), value => palette[value])

export const yieldText = (tile: Pick<WaferTile, 'pass_count' | 'die_count'>) => (100 * tile.pass_count / tile.die_count).toFixed(1) + '%'
export const tileLabel = (tile: WaferTile) => `${tile.lot_id} / WF ${tile.wf_id}`

/** Zero-based pages to offer: the ends and the neighbours of the current one. */
export function pageNumbers(page: number, pages: number): (number | '…')[] {
  const shown = [...new Set([0, page - 1, page, page + 1, pages - 1])].filter(n => n >= 0 && n < pages).sort((a, b) => a - b)
  return shown.flatMap((n, i) => i > 0 && n - shown[i - 1] > 1 ? ['…' as const, n] : [n])
}
