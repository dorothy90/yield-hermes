import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import type { HermesGateway } from '@/api/client'
import { MessagePrimitive, ThreadPrimitive } from '@assistant-ui/react'
import { assistantMessage, ThreadRuntime } from '@/components/assistant-ui/test-utils'
import { MESSAGE_PARTS_COMPONENTS } from '@/components/assistant-ui/thread/message-parts'
import { $showReasoning } from '@/store/reasoning-disclosure'
import { $gatewayState } from '@/store/session'
import { $galleryMode, setGalleryMode } from './gallery-state'
import { mapResult, png, renderGallery, stubGalleryDom } from './gallery-test-utils'
import { SettingsMenu } from './Settings'
import { useReasoningVisibility } from './settings-api'
import { mergeConfig, readPersonal, stripBlock, writePersonal } from './settings-model'

const GLM = { provider: 'openrouter', model: 'glm' }, KIMI = { provider: 'openrouter', model: 'kimi', label: 'Kimi' }
const QWEN = { provider: 'openrouter', model: 'qwen' }, OUTSIDE = { provider: 'custom', model: 'local' }

function fakeServer() {
  return {
    config: {
      display: { show_reasoning: true, personality: '' }, memory: { memory_enabled: true, user_profile_enabled: true },
      compression: { enabled: true }, approvals: { mode: 'smart' as unknown }, delegation: { max_concurrent_children: 3 },
    } as Record<string, Record<string, unknown>>,
    models: { current: GLM, fallbacks: [] as { provider: string; model: string }[], choices: [GLM] as { provider: string; model: string }[] },
    soul: { content: 'You are Hermes.\n', exists: true },
    memories: [['memory', 'LOT은 4SA로 시작'], ['profile', '수율 담당']] as [string, string][],
    /** Holds every write until it settles, then refuses it. */
    refusal: null as Promise<void> | null,
  }
}
function setup(change: (server: ReturnType<typeof fakeServer>) => void = () => {}) {
  const server = fakeServer()
  change(server)
  const writes: { method: string; path: string; body: any }[] = []
  // A memory's id carries its text, as Hermes' fingerprint does.
  const nodes = () => server.memories.map(([source, text], index) => ({ id: `memory:${source}:${index}:${text}`, label: text, kind: 'memory', memorySource: source }))
  const fetcher = vi.fn<typeof fetch>(async (input, init) => {
    const url = new URL(String(input), location.href), path = url.pathname, method = init?.method ?? 'GET'
    const body = init?.body ? JSON.parse(String(init.body)) : undefined
    if (method !== 'GET') {
      writes.push({ method, path, body })
      if (server.refusal) {
        await server.refusal
        return Response.json({ detail: 'Internal server error' }, { status: 500 })
      }
    }
    if (path === '/api/config') {
      if (method === 'PUT') server.config = mergeConfig(server.config, body.config)
      return Response.json(server.config)
    }
    if (path === '/harness/settings/models') {
      if (body?.fallbacks) server.models.fallbacks = body.fallbacks
      if (body?.main) server.models.current = body.main
      return Response.json(server.models)
    }
    if (path === '/api/profiles/default/soul') {
      if (method === 'PUT') server.soul.content = body.content
      return Response.json(server.soul)
    }
    if (path === '/api/learning/graph') return Response.json({ nodes: [{ id: 'yield-maps', label: 'yield-maps', kind: 'skill' }, ...nodes()] })
    if (path === '/api/learning/node') {
      const index = nodes().findIndex(node => node.id === (body?.id ?? url.searchParams.get('id')))
      if (index < 0) return Response.json({ detail: 'stale' }, { status: 400 })
      if (method === 'DELETE') server.memories.splice(index, 1)
      if (method === 'PUT') server.memories[index][1] = body.content
      return Response.json({ ok: true, content: server.memories[index]?.[1] })
    }
    throw new Error(`unexpected ${method} ${path}`)
  })
  const request = vi.fn(async (_method: string, params: Record<string, unknown>) => {
    server.config.display.show_reasoning = params.value === 'show'
    return {}
  })
  const gateway = { request, on: () => () => {} } as unknown as HermesGateway
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  function App() {
    useReasoningVisibility(fetcher)
    return <SettingsMenu fetcher={fetcher} gateway={gateway} sessionId="runtime" container={{ current: null }}/>
  }
  const wrap = (children: React.ReactNode) => <QueryClientProvider client={client}>{children}</QueryClientProvider>
  render(wrap(<App/>))
  return { server, writes, request, fetcher }
}
const trigger = () => screen.getByRole('button', { name: '설정', hidden: true })
async function open(category?: string) {
  fireEvent.click(trigger())
  const dialog = await screen.findByRole('dialog', { name: '설정' })
  if (category) fireEvent.click(within(dialog).getByRole('button', { name: category }))
}
const button = (name: string) => screen.getByRole<HTMLButtonElement>('button', { name })
const toggle = (name: string) => screen.findByRole('switch', { name })
const radio = (name: RegExp) => screen.findByRole<HTMLInputElement>('radio', { name })
const isOn = (element: HTMLElement) => element.getAttribute('aria-checked') === 'true'

beforeEach(() => { stubGalleryDom(); setGalleryMode('drawer'); $showReasoning.set(true); $gatewayState.set('open') })
afterEach(() => { cleanup(); setGalleryMode('drawer'); $showReasoning.set(true); $gatewayState.set('idle'); vi.restoreAllMocks(); vi.unstubAllGlobals() })

it('opens from the sidebar button, closes with Escape or 닫기 and gives the focus back', async () => {
  setup()
  for (const close of [() => fireEvent.keyDown(document.activeElement!, { key: 'Escape' }), () => fireEvent.click(button('닫기'))]) {
    trigger().focus()
    await open()
    expect(trigger().getAttribute('aria-expanded')).toBe('true')
    close()
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
    await waitFor(() => expect(document.activeElement).toBe(trigger()))
  }
})
it('moves the maps between the drawer and the answers', async () => {
  renderGallery({ parent: [mapResult('a', '맵', [png('Map')])] })
  expect(await screen.findByRole('button', { name: '갤러리 열기' })).toBeTruthy()
  setup()
  await open()
  expect((await radio(/^서랍으로 보기/)).checked).toBe(true)
  fireEvent.click(await radio(/^답변 안에서 보기/))
  expect($galleryMode.get()).toBe('inline')
  expect(screen.queryByRole('button', { name: '갤러리 열기', hidden: true })).toBeNull()
})
it('saves each config setting alone', async () => {
  const { writes } = setup()
  const lastWrite = async (count: number) => { await waitFor(() => expect(writes).toHaveLength(count)); return writes.at(-1) }
  const saved = (config: unknown) => ({ method: 'PUT', path: '/api/config', body: { config } })
  await open('기억')
  fireEvent.click(await toggle('기억 사용'))
  expect(await lastWrite(1)).toEqual(saved({ memory: { memory_enabled: false } }))
  fireEvent.click(await toggle('내 정보 기억'))
  expect(await lastWrite(2)).toEqual(saved({ memory: { user_profile_enabled: false } }))
  fireEvent.click(button('대화'))
  fireEvent.click(await toggle('긴 대화 요약'))
  expect(await lastWrite(3)).toEqual(saved({ compression: { enabled: false } }))
  fireEvent.click(await radio(/^2$/))
  expect(await lastWrite(4)).toEqual(saved({ delegation: { max_concurrent_children: 2 } }))
  fireEvent.click(button('안전'))
  fireEvent.click(await radio(/^매번 확인/))
  expect(await lastWrite(5)).toEqual(saved({ approvals: { mode: 'manual' } }))
  fireEvent.click(button('말투와 지침'))
  fireEvent.click(await radio(/^간결하게/))
  expect(await lastWrite(6)).toEqual(saved({ display: { personality: 'concise' } }))
  await waitFor(async () => expect((await radio(/^간결하게/)).checked).toBe(true))
  fireEvent.click(button('기억'))
  expect(isOn(await toggle('기억 사용'))).toBe(false)
})
it('puts a control back and says so when its save fails', async () => {
  const { server } = setup()
  await open('대화')
  let refuse = () => {}
  server.refusal = new Promise(resolve => { refuse = resolve })
  const summary = await toggle('긴 대화 요약')
  fireEvent.click(summary)
  await waitFor(() => expect(isOn(summary)).toBe(false))
  refuse()
  expect((await screen.findByRole('alert')).textContent).toContain('저장하지 못했어요')
  expect(isOn(summary)).toBe(true)
})
it('shows approvals that are off as neither choice, and more helpers than offered as no choice', async () => {
  const { writes } = setup(server => { server.config.approvals.mode = false; server.config.delegation.max_concurrent_children = 10 })
  await open('안전')
  expect(await screen.findByText(/승인이 꺼져 있어요/)).toBeTruthy()
  expect(screen.getAllByRole<HTMLInputElement>('radio').map(choice => choice.checked)).toEqual([false, false])
  fireEvent.click(button('대화'))
  expect(await screen.findByText(/현재 값 10/)).toBeTruthy()
  expect(screen.getAllByRole<HTMLInputElement>('radio').some(choice => choice.checked)).toBe(false)
  expect(writes).toEqual([])
})

const thinking = () => document.querySelector('[data-slot="aui_thinking-disclosure"]')
it('hides reasoning in the transcript before the save finishes, and in the open session', async () => {
  const { request } = setup()
  render(<ThreadRuntime messages={[{ ...assistantMessage(), content: [{ type: 'reasoning', text: '수율을 비교한다' }] } as never]}>
    <ThreadPrimitive.Messages components={{ Message: () => <MessagePrimitive.Parts components={MESSAGE_PARTS_COMPONENTS}/> }}/>
  </ThreadRuntime>)
  expect(thinking()).toBeTruthy()
  await open()
  let finish = () => {}
  request.mockImplementationOnce(() => new Promise(resolve => { finish = () => resolve({}) }))
  fireEvent.click(await toggle('생각 과정 보기'))
  await waitFor(() => expect($showReasoning.get()).toBe(false))
  expect(thinking()).toBeNull()
  expect(request).toHaveBeenCalledWith('config.set', { key: 'reasoning', value: 'hide', session_id: 'runtime' })
  await act(async () => finish())
})
it('saves the reasoning switch without the gateway, over the key that /reasoning wrote', async () => {
  $gatewayState.set('closed')
  const { writes, server, request } = setup(({ config }) => { config.display.platforms = { cli: { show_reasoning: true } } })
  await open()
  fireEvent.click(await toggle('생각 과정 보기'))
  await waitFor(() => expect(writes).toHaveLength(2))
  expect(server.config.display).toMatchObject({ show_reasoning: false, platforms: { cli: { show_reasoning: false } } })
  expect(request).not.toHaveBeenCalled()
  await waitFor(() => expect($showReasoning.get()).toBe(false))
})
it('applies the saved reasoning choice when the app starts', async () => {
  setup(({ config }) => { config.display.show_reasoning = false })
  await waitFor(() => expect($showReasoning.get()).toBe(false))
})

it('shows a single model as text', async () => {
  setup()
  await open('모델')
  expect((await screen.findByText(/현재 모델/)).textContent).toContain('glm')
  expect(screen.queryByRole('radio')).toBeNull()
  expect(screen.queryByRole('combobox')).toBeNull()
})
it('picks a main model and ordered fallbacks, keeping one the operator set', async () => {
  const { writes, server } = setup(({ models }) => { models.choices = [GLM, KIMI, QWEN]; models.fallbacks = [OUTSIDE] })
  await open('모델')
  const second = await screen.findByRole<HTMLSelectElement>('combobox', { name: '예비 모델 2순위' })
  expect(screen.queryByRole('combobox', { name: '예비 모델 1순위' })).toBeNull()
  expect([...second.options].map(option => option.textContent)).toEqual(['사용 안 함', 'Kimi', 'qwen'])
  fireEvent.change(second, { target: { value: second.options[2].value } })
  await waitFor(() => expect(writes).toEqual([{ method: 'PUT', path: '/harness/settings/models', body: { fallbacks: [OUTSIDE, QWEN] } }]))
  fireEvent.click(await radio(/^Kimi/))
  await waitFor(() => expect(server.models.current).toEqual({ provider: 'openrouter', model: 'kimi' }))
})

it('saves 개인 지침 over the newest file and leaves the rest of it alone', async () => {
  const { server } = setup()
  await open('말투와 지침')
  const box = await screen.findByRole<HTMLTextAreaElement>('textbox', { name: '개인 지침' })
  expect(button('저장').disabled).toBe(true)
  fireEvent.change(box, { target: { value: '표로 답해줘' } })
  // The draft survives a look at another category.
  fireEvent.click(button('기억'))
  fireEvent.click(button('말투와 지침'))
  expect((await screen.findByRole<HTMLTextAreaElement>('textbox', { name: '개인 지침' })).value).toBe('표로 답해줘')
  server.soul.content = writePersonal('You are Hermes.\n\n새 회사 지침\n', '예전 지침')
  fireEvent.click(button('저장'))
  await waitFor(() => expect(readPersonal(server.soul.content)).toBe('표로 답해줘'))
  expect(stripBlock(server.soul.content)).toBe('You are Hermes.\n\n새 회사 지침')
  await waitFor(() => expect(button('저장').disabled).toBe(true))
})
it.each([{ content: '', exists: false }, { content: ' \n', exists: true }])('does not edit a missing or blank SOUL.md', async soul => {
  setup(server => { server.soul = soul })
  await open('말투와 지침')
  expect((await screen.findByRole<HTMLTextAreaElement>('textbox', { name: '개인 지침' })).disabled).toBe(true)
  expect(screen.getByText('기본 지침 파일이 없어 지금은 편집할 수 없어요')).toBeTruthy()
})

it('edits and deletes memories by the ids of the current list', async () => {
  const { server, writes } = setup()
  await open('기억')
  expect(await screen.findByRole('region', { name: '업무 기억' })).toBeTruthy()
  expect(screen.queryByText('yield-maps')).toBeNull()
  fireEvent.click(button('LOT은 4SA로 시작'))
  const box = await screen.findByRole('textbox', { name: '기억 내용' })
  fireEvent.change(box, { target: { value: '  ' } })
  expect(button('저장').disabled).toBe(true)
  fireEvent.change(box, { target: { value: 'LOT은 4SB로 시작' } })
  fireEvent.click(button('저장'))
  fireEvent.click(await screen.findByRole('button', { name: 'LOT은 4SB로 시작' }))
  fireEvent.click(await screen.findByRole('button', { name: '삭제' }))
  expect(writes).toHaveLength(1)
  fireEvent.click(within(screen.getByRole('group', { name: '기억 삭제 확인' })).getByRole('button', { name: '삭제' }))
  await waitFor(() => expect(screen.queryByRole('region', { name: '업무 기억' })).toBeNull())
  expect(server.memories).toEqual([['profile', '수율 담당']])
  expect(writes.at(-1)).toEqual({ method: 'DELETE', path: '/api/learning/node', body: { id: 'memory:memory:0:LOT은 4SB로 시작' } })
})
it('says how to add a memory when there is none', async () => {
  setup(server => { server.memories = [] })
  await open('기억')
  expect(await screen.findByText(/저장된 기억이 없어요/)).toBeTruthy()
})
