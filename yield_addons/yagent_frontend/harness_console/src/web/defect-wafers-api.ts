import { useMutation, useQueries, useQuery, useQueryClient } from '@tanstack/react-query'
import { atom } from 'nanostores'
import { YIELD_API, employeeKey, requestJson } from './yield-api'

/** One registered wafer. `seq` is its stable id, `order` its registration rank inside the item. */
export interface DefectWafer { seq: number; order: number; lot_id: string; wf_id: number; registered_at: string | null }
/** One defect name with its wafers, newest first. */
export interface DefectItem { id: string; title: string; oper: string | null; last_registered_at: string | null; wafers: DefectWafer[] }
export interface FailBin { name: string; count: number }
/** `grid` holds one string per map row: `.` no die, `p` pass, `f` fail. */
export interface BinMap {
  oper: string | null; lot_cd: string | null; end_tm: string | null; measurement_count: number
  min_row: number; min_col: number; grid: string[]
  die_count: number; pass_count: number; fail_count: number; top_fail_bins: FailBin[]
}
export type WaferMap =
  | { status: 'ready'; stale: boolean; map: BinMap }
  | { status: 'missing' | 'unavailable' | 'loading'; stale: false; map: null }
interface ItemMaps {
  source: { status: 'ok' | 'unavailable' | 'timeout'; detail: string | null }
  wafers: (WaferMap & { seq: number })[]
}

const ITEMS = `${YIELD_API}/wafer-items`
const itemPath = (id: string) => `${ITEMS}/${encodeURIComponent(id)}`
const MAPS_FRESH_MS = 5 * 60 * 1000
export const MAPS_PAGE = 24
const LOADING: WaferMap = { status: 'loading', stale: false, map: null }
const UNAVAILABLE: WaferMap = { status: 'unavailable', stale: false, map: null }

export const defectItemsKey = () => ['yield-defect-items', employeeKey()] as const
/** The open item survives leaving for a chat and coming back. */
export const $selectedDefectId = atom<string | null>(null)

export function useDefectItems(fetcher: typeof fetch) {
  return useQuery({
    queryKey: defectItemsKey(),
    queryFn: async ({ signal }) => {
      const { items } = await requestJson<{ items: DefectItem[] }>(fetcher, ITEMS, 'GET', undefined, signal)
      if (!Array.isArray(items)) throw new Error('불량 웨이퍼 목록을 읽지 못했습니다.')
      return items
    },
  })
}

// A slow map source holds each request for many seconds. Browsers open about six connections per host, so map
// requests take at most three and leave the rest to the list and the changes. The latest request goes first.
const MAP_CONNECTIONS = 3
let openMapRequests = 0
const waitingMapRequests: (() => void)[] = []
async function inMapConnection<T>(request: () => Promise<T>): Promise<T> {
  if (openMapRequests < MAP_CONNECTIONS) openMapRequests += 1
  else await new Promise<void>(resolve => waitingMapRequests.push(resolve))
  try {
    return await request()
  } finally {
    const next = waitingMapRequests.pop()
    if (next) next()
    else openMapRequests -= 1
  }
}

/** Maps of the item's newest `count` wafers, read in pages of `limit`. */
export function useDefectMaps(fetcher: typeof fetch, item: DefectItem, limit: number, count = limit) {
  const offsets = Array.from({ length: Math.ceil(Math.min(count, item.wafers.length) / limit) }, (_, page) => page * limit)
  const pages = useQueries({ queries: offsets.map(offset => ({
    // The wafers of the page are part of the key: registering or unregistering one asks for the page again.
    queryKey: ['yield-defect-maps', employeeKey(), item.id, item.oper, limit, offset,
      item.wafers.slice(offset, offset + limit).map(wafer => wafer.seq).join()],
    queryFn: ({ signal }: { signal: AbortSignal }) => inMapConnection(() =>
      requestJson<ItemMaps>(fetcher, `${itemPath(item.id)}/maps?limit=${limit}&offset=${offset}`, 'GET', undefined, signal)),
    retry: false,
    staleTime: (query: { state: { data?: ItemMaps } }) => query.state.data?.source.status === 'ok' ? MAPS_FRESH_MS : 0,
  })) })
  const maps = new Map(pages.flatMap(page => page.data?.wafers ?? []).map(wafer => [wafer.seq, wafer]))
  const troubled = pages.filter(page => page.isError || (page.data && page.data.source.status !== 'ok'))
  return {
    mapOf: (wafer: DefectWafer): WaferMap => maps.get(wafer.seq)
      ?? (pages[Math.floor(item.wafers.indexOf(wafer) / limit)]?.isError ? UNAVAILABLE : LOADING),
    failed: troubled.length > 0,
    retrying: troubled.some(page => page.isFetching),
    retry: () => troubled.forEach(page => void page.refetch()),
  }
}

export function useDefectMutations(fetcher: typeof fetch) {
  const client = useQueryClient()
  const onSuccess = () => client.invalidateQueries({ queryKey: defectItemsKey() })
  return {
    rename: useMutation({ onSuccess, mutationFn: ({ id, title }: { id: string; title: string }) =>
      requestJson<DefectItem>(fetcher, itemPath(id), 'PATCH', { title }) }),
    remove: useMutation({ onSuccess, mutationFn: (id: string) =>
      requestJson<{ deleted: true }>(fetcher, itemPath(id), 'DELETE') }),
    unregister: useMutation({ onSuccess, mutationFn: ({ id, seq }: { id: string; seq: number }) =>
      requestJson<{ item: DefectItem | null }>(fetcher, `${itemPath(id)}/wafers/${seq}`, 'DELETE') }),
  }
}
