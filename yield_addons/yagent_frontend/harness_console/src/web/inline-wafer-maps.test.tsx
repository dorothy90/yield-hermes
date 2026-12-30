import type { ThreadMessage } from '@assistant-ui/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, cleanup, render, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { MarkdownTextContent } from '@/components/assistant-ui/markdown-text'
import { assistantMessage, ThreadRuntime } from '@/components/assistant-ui/test-utils'
import { ArtifactPresentationProvider } from './artifact-presentation'
import { WebTraceScope } from './execution-trace'
import { setGalleryMode } from './gallery-state'
import { dieResult, mapResult, stubGalleryDom, wafersPage } from './gallery-test-utils'
import { producedWaferResults } from './inline-wafer-maps'
import { WebPresentationProvider } from './presentation'
import type { ResultSummary } from './yield-api'

beforeEach(() => { stubGalleryDom(); setGalleryMode('inline') })
afterEach(() => { cleanup(); setGalleryMode('drawer'); vi.restoreAllMocks(); vi.unstubAllGlobals() })

const one = dieResult('a', '첫 맵', 5), two = dieResult('b', '둘째 맵', 7)
const report = mapResult('c', '표', [['수율 표', 'html', 'text/html']], false)
const link = (result: ResultSummary, n = 0) => (result.artifact_refs[n].mime === 'image/png' ? '!' : '') + `[${result.artifact_refs[n].title}](${result.artifact_refs[n].href})`

function answer(text: string, produced: ResultSummary[] = [], running = false): ThreadMessage {
  const calls = produced.map((result, i) => ({ type: 'tool-call', toolCallId: 'call' + i, toolName: result.tool_name, args: {}, argsText: '{}',
    // The gateway hands the transcript the tool's JSON text.
    result: JSON.stringify({ result_id: result.result_id, session_id: result.session_id, is_wafer_map: result.is_wafer_map }) }))
  return { ...assistantMessage(), content: [...calls, { type: 'text', text }],
    status: running ? { type: 'running' } : { type: 'complete', reason: 'stop' } } as unknown as ThreadMessage
}
function show(text: string, produced: ResultSummary[] = [], running = false) {
  const fetcher = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = new URL(String(input), location.href)
    if (init?.method === 'HEAD') return new Response(null, { headers: { 'Content-Type': 'text/html' } })
    const result = [one, two, report].find(item => url.pathname.includes(item.result_id))!
    return Response.json(url.pathname.endsWith('/wafers') ? wafersPage(result, result.tables[0].total_rows) : result)
  })
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  const tree = (text: string, running: boolean) => <QueryClientProvider client={client}><ArtifactPresentationProvider fetcher={fetcher}><WebPresentationProvider>
    <ThreadRuntime messages={[answer(text, produced, running)]}>
      <WebTraceScope indices={[0]}><MarkdownTextContent isRunning={running} text={text}/></WebTraceScope>
    </ThreadRuntime>
  </WebPresentationProvider></ArtifactPresentationProvider></QueryClientProvider>
  const view = render(tree(text, running))
  return { ...view, fetcher, update: (text: string, running: boolean) => view.rerender(tree(text, running)) }
}
const titles = () => [...document.querySelectorAll('.web-wafer-block .web-wafer-head strong')].map(title => title.textContent)
/** Which link holds a block, in reading order. */
const holders = () => [...document.querySelectorAll('.web-wafer-anchor')].map(anchor => anchor.childElementCount)

it('draws a result once, at the first of its links', async () => {
  show(['앞', link(one), link(one, 1), link(one, 2), link(one), '뒤'].join('\n\n'), [one])
  await waitFor(() => expect(titles()).toEqual(['웨이퍼 맵 5장']))
  expect(holders()).toEqual([1, 0, 0, 0])
  expect(document.querySelector('.web-wafer-trailing')).toBeNull()
  expect(screen.queryByRole('button', { name: /갤러리에서 보기/ })).toBeNull()
})
it('draws each result at its own first link', async () => {
  show([link(two), link(one), link(two, 1)].join('\n\n'))
  await waitFor(() => expect(titles()).toEqual(['웨이퍼 맵 7장', '웨이퍼 맵 5장']))
  expect(holders()).toEqual([1, 1, 0])
})
it('puts a map the answer does not link after it, once the answer is finished', async () => {
  const { update } = show('맵을 그렸습니다.', [one, one, report], true)
  await act(async () => {})
  expect(titles()).toEqual([])
  update('맵을 그렸습니다.', false)
  await waitFor(() => expect(titles()).toEqual(['웨이퍼 맵 5장']))
  const trailing = document.querySelector('.web-wafer-trailing')!
  expect(screen.getByText('맵을 그렸습니다.').compareDocumentPosition(trailing) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
})
it('moves the block to a link that arrives later instead of adding one', async () => {
  const { update } = show('요약', [one])
  await waitFor(() => expect(titles()).toHaveLength(1))
  update('요약\n\n' + link(one), false)
  await waitFor(() => expect(holders()).toEqual([1]))
  expect(titles()).toHaveLength(1)
})
it('leaves links and tool results that are not maps alone', async () => {
  const { container } = show(link(report), [report])
  await waitFor(() => expect(container.querySelector('iframe')).toBeTruthy())
  expect(container.querySelector('.web-wafer-block, .web-wafer-anchor')).toBeNull()
})
it('keeps the jumps of the drawer mode and draws nothing in the answer', async () => {
  setGalleryMode('drawer')
  const { container } = show([link(one), link(one, 1)].join('\n\n'), [one, two])
  expect(await screen.findAllByRole('button', { name: /갤러리에서 보기$/ })).toHaveLength(2)
  expect(container.querySelector('.web-wafer-block, .web-wafer-anchor')).toBeNull()
})
it('reads map results from parsed or raw tool output and ignores malformed ones', () => {
  const part = (result: unknown) => ({ type: 'tool-call', toolCallId: 'x', toolName: 't', args: {}, argsText: '', result })
  const valid = { is_wafer_map: true, result_id: 'd'.repeat(32), session_id: 's' }
  const messages = [{ ...assistantMessage(), content: [valid, JSON.stringify(valid), { ...valid, result_id: '../x' }, { ...valid, session_id: 1 },
    { ...valid, is_wafer_map: 'true' }, 'plain text', undefined].map(part) }] as unknown as ThreadMessage[]
  expect(producedWaferResults(messages, [0])).toEqual([{ resultId: 'd'.repeat(32), sessionId: 's' }])
})
