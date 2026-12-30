import { cleanup, fireEvent, screen, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { dieResult, renderBlock, stubGalleryDom, waferOffsets } from './gallery-test-utils'

beforeEach(stubGalleryDom)
afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.unstubAllGlobals() })
const dialog = () => screen.getByRole('dialog')
const strip = () => within(within(dialog()).getByRole('group', { name: '웨이퍼 목록' })).getAllByRole('button')
const arrow = (key: string) => fireEvent.keyDown(document.body, { key })
const position = () => dialog().querySelector('header span')!.textContent
const step = (name: string) => within(dialog()).getByRole('button', { name })
const escape = () => fireEvent(dialog(), new Event('cancel', { cancelable: true }))
async function open(total: number, name: RegExp) {
  const view = renderBlock(dieResult('a', '맵', total))
  const tile = await screen.findByRole('button', { name })
  fireEvent.click(tile)
  return { ...view, tile }
}

it('shows the wafer, its measurement and only the classes it has', async () => {
  await open(35, /^LOTB \/ WF 1 /)
  expect(screen.getByRole('dialog', { name: 'LOTB / WF 1 맵 확대' })).toBeTruthy()
  expect(position()).toBe('15 / 35')
  const info = within(dialog()).getByRole('complementary', { name: '웨이퍼 정보' })
  expect([...info.querySelectorAll('dl > div')].map(row => [...row.children].map(cell => cell.textContent))).toEqual([
    ['수율', '73.7%'], ['통과 다이', '2,079 / 2,821'], ['측정 종료', '12-27 07:17'], ['검사', 'PT1H TEST'], ['제품', '4SA']])
  const classes = () => [...within(dialog()).getByRole('group', { name: '이 웨이퍼의 범례' }).children].map(entry => entry.textContent)
  expect(classes()).toEqual(['통과', 'EDGE(E)'])
  expect(strip().map(thumb => thumb.textContent)).toEqual(Array.from({ length: 15 }, (_, i) => String(i + 8)))
  expect(strip().filter(thumb => thumb.getAttribute('aria-current')).map(thumb => thumb.textContent)).toEqual(['15'])
})
it('moves with the arrow keys, the buttons and the strip, and stops at both ends', async () => {
  await open(3, /^LOTA \/ WF 1 /)
  expect(step('이전 웨이퍼')).toHaveProperty('disabled', true)
  arrow('ArrowLeft')
  expect(position()).toBe('1 / 3')
  arrow('ArrowRight')
  fireEvent.click(step('다음 웨이퍼'))
  expect(position()).toBe('3 / 3')
  expect(step('다음 웨이퍼')).toHaveProperty('disabled', true)
  arrow('ArrowRight')
  expect(position()).toBe('3 / 3')
  fireEvent.click(strip()[1])
  expect(position()).toBe('2 / 3')
})
it('loads only the pages its strip needs', async () => {
  const { fetcher } = await open(500, /^LOTA \/ WF 1 /)
  expect(waferOffsets(fetcher)).toEqual([0])
  escape()
  fireEvent.click(screen.getByRole('button', { name: '더 보기 (484장)' }))
  fireEvent.change(screen.getByLabelText('이동할 페이지'), { target: { value: '11' } })
  fireEvent.click(screen.getByRole('button', { name: '이동' }))
  fireEvent.click(await screen.findByRole('button', { name: /^LOTB \/ WF 238 / }))
  expect(position()).toBe('252 / 500')
  expect(strip()).toHaveLength(15)
  await waitFor(() => expect(waferOffsets(fetcher)).toEqual([0, 240]))
  for (let i = 0; i < 6; i++) arrow('ArrowRight')
  await waitFor(() => expect(waferOffsets(fetcher)).toEqual([0, 240, 264]))
})
it('gives focus back to the tile, on the page of the wafer it ended at', async () => {
  const { tile } = await open(500, /^LOTA \/ WF 16|^LOTB \/ WF 2 /)
  escape()
  expect(screen.queryByRole('dialog')).toBeNull()
  expect(document.activeElement).toBe(tile)
  fireEvent.click(tile)
  for (let i = 15; i < 40; i++) arrow('ArrowRight')
  await waitFor(() => expect(within(dialog()).getByRole('heading', { level: 2 }).textContent).toBe('LOTB / WF 27'))
  escape()
  expect(await screen.findByText('25–48 / 500장')).toBeTruthy()
  expect(document.activeElement?.getAttribute('aria-label')).toMatch(/^LOTB \/ WF 27 /)
})
