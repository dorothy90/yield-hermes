import { act, cleanup, fireEvent, screen, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { setGalleryMode } from './gallery-state'
import { mapResult, matrixHtml, png, renderGallery, stubGalleryDom } from './gallery-test-utils'

const lots = mapResult('a', 'LOT별 맵', ['LOT1', 'LOT2', 'LOT3', 'LOT4'].map(png))
const matrix = mapResult('b', '설비 매트릭스', [png('Matrix PNG'), matrixHtml('설비 비교')])
const link = (result: typeof lots) => `![${result.artifact_refs[0].title}](${result.artifact_refs[0].href})`

beforeEach(() => { stubGalleryDom({ wide: false }); setGalleryMode('drawer') })
afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.unstubAllGlobals() })

const openButton = () => screen.findByRole('button', { name: '갤러리 열기' })
const maps = () => screen.queryByRole('region', { name: '세션 웨이퍼 맵' })
const card = (name: string) => screen.queryByRole('region', { name })
const mode = (name: string) => screen.getByRole('button', { name })

it('stays out of a session without maps, plain tables, plots and CSV included', async () => {
  const report = mapResult('c', '주별 수율', [['수율 표', 'html', 'text/html'], ['산점도', 'html', 'text/html'], ['CSV', 'file', 'text/csv']])
  const { listings } = renderGallery({ parent: [report, { ...lots, is_wafer_map: false }] })
  await waitFor(() => expect(listings()).toBe(1))
  await act(async () => {})
  expect(screen.queryByRole('group', { name: '갤러리 보기 방식' })).toBeNull()
  expect(screen.queryByRole('button', { name: '갤러리 열기' })).toBeNull()
  expect(screen.queryByRole('complementary')).toBeNull()
})
it('counts the maps and marks only the current mode', async () => {
  renderGallery({ parent: [lots, matrix] })
  expect(await screen.findByText('웨이퍼 맵 2건')).toBeTruthy()
  const pressed = () => within(screen.getByRole('group', { name: '갤러리 보기 방식' })).getAllByRole('button').map(button => [button.textContent, button.getAttribute('aria-pressed')])
  expect(pressed()).toEqual([['A 서랍', 'true'], ['B 분할', 'false'], ['C 비교', 'false']])
  fireEvent.click(mode('C 비교'))
  expect(pressed()).toEqual([['A 서랍', 'false'], ['B 분할', 'false'], ['C 비교', 'true']])
})
it('reports a failed listing once, outside the closed drawer, and recovers on retry', async () => {
  const view = renderGallery({ parent: [lots] })
  await openButton()
  view.fetcher.mockImplementationOnce(async () => Response.json({}, { status: 503 }))
  act(() => view.completeTool())
  expect((await screen.findByRole('alert')).textContent).toContain('HTTP 503')
  fireEvent.click(screen.getByRole('button', { name: '다시 시도' }))
  expect(await openButton()).toBeTruthy()
  expect(screen.queryByRole('alert')).toBeNull()
})

it('keeps every LOT tile and the opened matrix in a drawer that starts closed', async () => {
  renderGallery({ parent: [lots, matrix] })
  const open = await openButton()
  expect(maps()).toBeNull()
  fireEvent.click(open)
  expect(document.activeElement).toBe(screen.getByRole('button', { name: '닫기' }))
  for (const title of ['LOT1', 'LOT2', 'LOT3', 'LOT4']) expect(screen.getByRole('button', { name: title + ' 맵 확대' })).toBeTruthy()
  expect(screen.getByTitle('설비 비교').tagName).toBe('IFRAME')
})
it.each([
  ['the close button', () => fireEvent.click(screen.getByRole('button', { name: '닫기' }))],
  ['the backdrop', () => fireEvent.click(screen.getByRole('button', { name: '갤러리 닫기' }))],
  ['Escape', () => fireEvent.keyDown(document.activeElement!, { key: 'Escape' })],
])('closes the drawer with %s and gives focus back', async (_name, close) => {
  renderGallery({ parent: [lots] })
  const open = await openButton()
  fireEvent.click(open)
  expect(maps()).toBeTruthy()
  close()
  expect(maps()).toBeNull()
  expect(document.activeElement).toBe(open)
})
it('does not close the drawer, or reach the page, with an Escape meant for the enlarged map', async () => {
  renderGallery({ parent: [lots] })
  fireEvent.click(await openButton())
  fireEvent.click(screen.getByRole('button', { name: 'LOT2 맵 확대' }))
  const dialog = screen.getByRole('dialog', { name: 'LOT2 맵 확대' })
  // A browser sends the key to the dialog's content, then cancels the dialog.
  fireEvent.keyDown(within(dialog).getByRole('button', { name: '닫기' }), { key: 'Escape' })
  fireEvent(dialog, new Event('cancel', { cancelable: true }))
  expect(screen.queryByRole('dialog')).toBeNull()
  expect(maps()).toBeTruthy()
})
it('consumes the Escape that closes the drawer, so it cannot also stop a running answer', async () => {
  const onEscape = vi.fn()
  window.addEventListener('keydown', onEscape)
  renderGallery({ parent: [lots] })
  fireEvent.click(await openButton())
  fireEvent.keyDown(document.activeElement!, { key: 'Escape' })
  window.removeEventListener('keydown', onEscape)
  expect(maps()).toBeNull()
  expect(onEscape).not.toHaveBeenCalled()
})
it.each(['A 서랍', 'C 비교'])('%s: a jump from the chat opens the drawer on that card', async name => {
  renderGallery({ parent: [lots, matrix] }, link(matrix))
  await openButton()
  fireEvent.click(mode(name))
  // The scroll must happen once the card is reachable, not while the drawer is still closed.
  const scrolled: boolean[] = []
  HTMLElement.prototype.scrollIntoView = function () { scrolled.push(card('설비 매트릭스') === this) }
  fireEvent.click(await screen.findByRole('button', { name: 'Matrix PNG · 갤러리에서 보기' }))
  expect(scrolled).toEqual([true])
  expect(document.activeElement).toBe(card('설비 매트릭스'))
})

it('split shows the newest result and swaps to the one picked below', async () => {
  stubGalleryDom({ wide: true })
  setGalleryMode('split')
  renderGallery({ parent: [lots, matrix] })
  const picker = await screen.findByRole('group', { name: '결과 선택' })
  expect(card('설비 매트릭스')).toBeTruthy()
  expect(card('LOT별 맵')).toBeNull()
  expect(screen.queryByRole('button', { name: '갤러리 열기' })).toBeNull()
  fireEvent.click(within(picker).getByRole('button', { name: 'LOT별 맵' }))
  expect(card('LOT별 맵')).toBeTruthy()
  expect(card('설비 매트릭스')).toBeNull()
  expect(within(picker).getByRole('button', { name: 'LOT별 맵' }).getAttribute('aria-pressed')).toBe('true')
})
it('split follows new results until one is picked, by a jump too, and then keeps it', async () => {
  stubGalleryDom({ wide: true })
  setGalleryMode('split')
  const sessions = { parent: [lots] }
  const view = renderGallery(sessions, link(lots))
  await waitFor(() => expect(card('LOT별 맵')).toBeTruthy())
  sessions.parent = [lots, matrix]
  act(() => view.completeTool())
  await waitFor(() => expect(card('설비 매트릭스')).toBeTruthy())
  fireEvent.click(await screen.findByRole('button', { name: 'LOT1 · 갤러리에서 보기' }))
  expect(document.activeElement).toBe(card('LOT별 맵'))
  sessions.parent = [lots, matrix, mapResult('d', '세 번째', [png('LOT9')])]
  act(() => view.completeTool())
  expect(await screen.findByText('웨이퍼 맵 3건')).toBeTruthy()
  expect(card('LOT별 맵')).toBeTruthy()
  expect(card('세 번째')).toBeNull()
})
it('split in a narrow window works as the drawer', async () => {
  setGalleryMode('split')
  renderGallery({ parent: [lots, matrix] })
  const open = await openButton()
  expect(maps()).toBeNull()
  fireEvent.click(open)
  expect(card('LOT별 맵')).toBeTruthy()
  expect(card('설비 매트릭스')).toBeTruthy()
})
it('switches modes without another listing or reloading an opened matrix', async () => {
  stubGalleryDom({ wide: true })
  const { listings } = renderGallery({ parent: [lots, matrix] })
  await openButton()
  const frame = document.querySelector('iframe')
  expect(frame).toBeTruthy()
  for (const name of ['B 분할', 'C 비교', 'A 서랍']) {
    fireEvent.click(mode(name))
    expect(document.querySelector('iframe')).toBe(frame)
  }
  expect(listings()).toBe(1)
})
it('closes the drawer and forgets the picked result on another session', async () => {
  const other = mapResult('e', '다른 세션', [png('LOT5')])
  const view = renderGallery({ parent: [lots, matrix], child: [lots, matrix, other] })
  fireEvent.click(await openButton())
  view.switchSession('child')
  expect(await screen.findByText('웨이퍼 맵 3건')).toBeTruthy()
  expect(maps()).toBeNull()
  cleanup()
  stubGalleryDom({ wide: true })
  setGalleryMode('split')
  const split = renderGallery({ parent: [lots, matrix], child: [lots, matrix] })
  fireEvent.click(within(await screen.findByRole('group', { name: '결과 선택' })).getByRole('button', { name: 'LOT별 맵' }))
  split.switchSession('child')
  await waitFor(() => expect(card('설비 매트릭스')).toBeTruthy())
  expect(card('LOT별 맵')).toBeNull()
})
it('starts closed again after the panel was removed while open', async () => {
  const view = renderGallery({ parent: [lots] })
  fireEvent.click(await openButton())
  view.unmount()
  renderGallery({ parent: [lots] })
  await openButton()
  expect(maps()).toBeNull()
})
