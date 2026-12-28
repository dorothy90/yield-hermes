import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render } from '@testing-library/react'
import { vi } from 'vitest'
import { ThreadRuntime } from '@/components/assistant-ui/test-utils'
import { MarkdownTextContent } from '@/components/assistant-ui/markdown-text'
import type { HermesGateway } from '@/api/client'
import { ArtifactPresentationProvider } from './artifact-presentation'
import { WebPresentationProvider } from './presentation'
import { GalleryBar, GalleryPanel } from './session-gallery'
import type { ArtifactRef, ResultSummary } from './yield-api'

export type RefSpec = [title: string, kind: ArtifactRef['kind'], mime: string]
export const png = (title: string): RefSpec => [title, 'wafer-map', 'image/png']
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

/** jsdom has no modal dialogs, scrolling or media queries. */
export function stubGalleryDom({ wide }: { wide: boolean }) {
  HTMLDialogElement.prototype.showModal = function () { this.open = true }
  HTMLDialogElement.prototype.close = function () { this.open = false }
  HTMLElement.prototype.scrollIntoView = vi.fn()
  vi.stubGlobal('matchMedia', (query: string) => ({ media: query, matches: wide && query.includes('min-width'), addEventListener() {}, removeEventListener() {} }))
}

/** The bar and the panel as the app mounts them, beside an answer. `sessions` may change between listings. */
export function renderGallery(sessions: Record<string, ResultSummary[]>, answer = '') {
  const listeners = new Set<(event: { session_id: string }) => void>()
  const gateway = { on: (_name: string, listener: (event: { session_id: string }) => void) => {
    listeners.add(listener)
    return () => { listeners.delete(listener) }
  } } as unknown as HermesGateway
  const fetcher = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = new URL(String(input), location.href)
    if (init?.method === 'HEAD') return new Response(null, { headers: { 'Content-Type': 'text/html' } })
    if (url.pathname.includes('/results/')) {
      return Response.json(Object.values(sessions).flat().find(result => url.pathname.endsWith(result.result_id)))
    }
    const session_id = url.pathname.split('/').at(-1)!
    return Response.json({ session_id, results: sessions[session_id] })
  })
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  const tree = (storedId: string) => <QueryClientProvider client={client}><ArtifactPresentationProvider fetcher={fetcher}><WebPresentationProvider><ThreadRuntime messages={[]}>
    {answer && <MarkdownTextContent isRunning={false} text={answer}/>}
    <GalleryBar storedId={storedId} fetcher={fetcher}/>
    <GalleryPanel storedId={storedId} runtimeId="runtime" gateway={gateway} fetcher={fetcher}/>
  </ThreadRuntime></WebPresentationProvider></ArtifactPresentationProvider></QueryClientProvider>
  const first = Object.keys(sessions)[0]
  const view = render(tree(first))
  return { ...view, fetcher,
    switchSession: (storedId: string) => view.rerender(tree(storedId)),
    completeTool: () => listeners.forEach(listener => listener({ session_id: 'runtime' })),
    listings: () => fetcher.mock.calls.filter(([path]) => String(path).includes('/sessions/')).length }
}
