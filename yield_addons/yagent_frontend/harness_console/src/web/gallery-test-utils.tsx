import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render } from '@testing-library/react'
import { vi } from 'vitest'
import { ThreadRuntime } from '@/components/assistant-ui/test-utils'
import { MarkdownTextContent } from '@/components/assistant-ui/markdown-text'
import type { HermesGateway } from '@/api/client'
import { ArtifactPresentationProvider } from './artifact-presentation'
import { WebPresentationProvider } from './presentation'
import { GalleryBar, GalleryPanel } from './session-gallery'
import { SessionWaferListing } from './session-wafer-gallery'
import { WaferResultBlock } from './wafer-result-block'
import { CHUNK, type WaferTile } from './wafer-tiles'
import type { ArtifactRef, ResultSummary } from './yield-api'

export type RefSpec = [title: string, kind: ArtifactRef['kind'], mime: string]
export const png = (title: string): RefSpec => [title, 'wafer-map', 'image/png']
export const mapHtml = (title: string): RefSpec => [title, 'wafer-map', 'text/html']
export const matrixHtml = (title: string): RefSpec => [title, 'matrix', 'text/html']

export function mapResult(key: string, summary: string, refs: RefSpec[], isMap = true): ResultSummary {
  const result_id = key.repeat(32)
  return { result_id, session_id: 'parent', run_id: 'run', tool_name: 'load_wafer_maps', status: 'success', summary,
    scope: {}, source_result_ids: [], tables: [], is_wafer_map: isMap,
    artifact_refs: refs.map(([title, kind, mime], i) => {
      const artifact_id = `${result_id}.0${i + 1}`
      return { artifact_id, result_id, session_id: 'parent', title, filename: title, mime, kind, markdown: '',
        href: `/api/plugins/yield/artifacts/${artifact_id}?session_id=parent` }
    }) }
}

/** A result with `total` individual wafers, which `wafersPage` serves. */
export function dieResult(key: string, summary: string, total: number, refs: RefSpec[] = [png('PNG 1'), png('PNG 2'), mapHtml('전체 맵')]): ResultSummary {
  return { ...mapResult(key, summary, refs), tables: [{ table_id: 'wafer_map_dies', title: 'dies', columns: [], total_rows: total, complete: true, units: {}, missing_reason: null }] }
}

/** Wafer `index` of a fake result: 14 of LOTA, then LOTB. Only the first one has a die of class 3. */
export function tile(index: number): WaferTile {
  return { index, lot_id: index < 14 ? 'LOTA' : 'LOTB', wf_id: index < 14 ? index + 1 : index - 13, measurement_id: 'm' + index,
    lot_cd: '4SA', oper: 'PT1H TEST', start_tm: null, end_tm: '2026-12-27T07:17:56', die_count: 2821, pass_count: 2079,
    rows: 2, cols: 2, grid: btoa(String.fromCharCode(1, 2, 0, index === 0 ? 3 : 1)) }
}
export const legend = [
  { index: 1, name: '통과', color: '#c7d8ce', count: 100 }, { index: 2, name: 'EDGE(E)', color: '#b62020', count: 35 },
  { index: 3, name: 'SCRATCH(S)', color: '#2058b6', count: 1 },
]
/** What the server answers for a page of `total` wafers. */
export function wafersPage(result: Pick<ResultSummary, 'result_id' | 'session_id'>, total: number, offset = 0, limit = CHUNK) {
  return { result_id: result.result_id, session_id: result.session_id, total, offset, limit, color_mode: 'fail_name', legend,
    wafers: Array.from({ length: Math.max(0, Math.min(limit, total - offset)) }, (_, i) => tile(offset + i)) }
}
function answerWafers(url: URL, results: ResultSummary[]) {
  const result = results.find(item => url.pathname.endsWith(`/results/${item.result_id}/wafers`))!
  return Response.json(wafersPage(result, result.tables[0].total_rows, Number(url.searchParams.get('offset')), Number(url.searchParams.get('limit'))))
}
/** Offsets of the wafer pages requested so far. */
export const waferOffsets = (fetcher: { mock: { calls: unknown[][] } }) => fetcher.mock.calls.flatMap(([path]) =>
  String(path).includes('/wafers?') ? [Number(new URL(String(path), location.href).searchParams.get('offset'))] : [])

let width = 1200
/** Every observed element reports this width. jsdom has no layout. */
export const setElementWidth = (value: number) => { width = value }
class FixedWidthObserver {
  constructor(private report: ResizeObserverCallback) {}
  observe(target: Element) { this.report([{ target, contentRect: { width } } as ResizeObserverEntry], this as unknown as ResizeObserver) }
  unobserve() {}
  disconnect() {}
}

/** jsdom has no modal dialogs, layout, scrolling or media queries. */
export function stubGalleryDom() {
  HTMLDialogElement.prototype.showModal = function () { this.open = true }
  HTMLDialogElement.prototype.close = function () { this.open = false }
  HTMLElement.prototype.scrollIntoView = vi.fn()
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockReturnValue(null)
  vi.stubGlobal('ResizeObserver', FixedWidthObserver)
  setElementWidth(1200)
  vi.stubGlobal('matchMedia', (query: string) => ({ media: query, matches: false, addEventListener() {}, removeEventListener() {} }))
}

/** One result block with a server that knows its wafers. */
export function renderBlock(result: ResultSummary, answer?: (url: URL) => Response) {
  const fetcher = vi.fn(async (input: RequestInfo | URL, _init?: RequestInit) => {
    const url = new URL(String(input), location.href)
    return answer?.(url) ?? answerWafers(url, [result])
  })
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return { ...render(<QueryClientProvider client={client}><WaferResultBlock result={result} fetcher={fetcher} variant="inline"/></QueryClientProvider>), fetcher }
}

/** The listing, the bar and the panel as the app mounts them, beside an answer. `sessions` may change between listings. */
export function renderGallery(sessions: Record<string, ResultSummary[]>, answer = '') {
  const listeners = new Set<(event: { session_id: string }) => void>()
  const gateway = { on: (_name: string, listener: (event: { session_id: string }) => void) => {
    listeners.add(listener)
    return () => { listeners.delete(listener) }
  } } as unknown as HermesGateway
  const fetcher = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = new URL(String(input), location.href)
    if (init?.method === 'HEAD') return new Response(null, { headers: { 'Content-Type': 'text/html' } })
    if (url.pathname.endsWith('/wafers')) return answerWafers(url, Object.values(sessions).flat())
    if (url.pathname.includes('/results/')) {
      return Response.json(Object.values(sessions).flat().find(result => url.pathname.endsWith(result.result_id)))
    }
    const session_id = url.pathname.split('/').at(-1)!
    return Response.json({ session_id, results: sessions[session_id] })
  })
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  const tree = (storedId: string) => <QueryClientProvider client={client}><ArtifactPresentationProvider fetcher={fetcher}><WebPresentationProvider><ThreadRuntime messages={[]}>
    {answer && <MarkdownTextContent isRunning={false} text={answer}/>}
    <SessionWaferListing storedId={storedId} runtimeId="runtime" gateway={gateway} fetcher={fetcher}/>
    <GalleryBar storedId={storedId} fetcher={fetcher}/>
    <GalleryPanel storedId={storedId} fetcher={fetcher}/>
  </ThreadRuntime></WebPresentationProvider></ArtifactPresentationProvider></QueryClientProvider>
  const first = Object.keys(sessions)[0]
  const view = render(tree(first))
  return { ...view, fetcher,
    switchSession: (storedId: string) => view.rerender(tree(storedId)),
    completeTool: () => listeners.forEach(listener => listener({ session_id: 'runtime' })),
    listings: () => fetcher.mock.calls.filter(([path]) => String(path).includes('/sessions/')).length }
}
