import { cleanup, fireEvent, screen, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { dieResult, legend, renderBlock, setElementWidth, stubGalleryDom, waferOffsets, wafersPage } from './gallery-test-utils'

beforeEach(stubGalleryDom)
afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.unstubAllGlobals() })
const tiles = () => screen.queryAllByRole('button', { name: /확대$/ })
const button = (name: string) => screen.getByRole('button', { name })
const more = (left: number) => screen.findByRole('button', { name: `더 보기 (${left}장)` })
const pages = () => [...document.querySelectorAll('.web-wafer-pager > :is(button, span)')].map(item => item.textContent)

it('starts with two rows, one caption and yield per wafer, and one legend', async () => {
  const { container } = renderBlock(dieResult('a', '맵', 35))
  await more(19)
  expect(tiles()).toHaveLength(16)
  expect(tiles().slice(13, 15).map(tile => tile.textContent)).toEqual(['LOTA / WF 14수율 73.7%', 'LOTB / WF 1수율 73.7%'])
  expect(screen.getByText('1–16 / 35장')).toBeTruthy()
  expect(screen.getAllByRole('group', { name: '범례' }).map(group => [...group.children].map(entry => entry.textContent))).toEqual([legend.map(entry => entry.name)])
  // The lots run on: nothing but wafers in the grid.
  expect([...container.querySelector('.web-wafer-grid')!.children].every(child => tiles().includes(child as HTMLElement))).toBe(true)
})
it('expands to pages of 24, loads the next one on demand and collapses again', async () => {
  const { fetcher } = renderBlock(dieResult('a', '맵', 35))
  fireEvent.click(await more(19))
  expect(tiles()).toHaveLength(24)
  expect(screen.getByText('1–24 / 35장')).toBeTruthy()
  expect(pages()).toEqual(['이전', '1', '2', '다음', '접기'])
  expect(button('이전')).toHaveProperty('disabled', true)
  expect(waferOffsets(fetcher)).toEqual([0])
  fireEvent.click(button('다음'))
  await waitFor(() => expect(tiles()).toHaveLength(11))
  expect(screen.getByText('25–35 / 35장')).toBeTruthy()
  expect(button('다음')).toHaveProperty('disabled', true)
  expect(String(fetcher.mock.calls.at(-1)![0])).toContain('offset=24&limit=24')
  fireEvent.click(button('접기'))
  expect(tiles()).toHaveLength(16)
  expect(waferOffsets(fetcher)).toEqual([0, 24])
})
it('jumps in a 500 wafer result and loads only the page it lands on', async () => {
  const { fetcher } = renderBlock(dieResult('a', '맵', 500))
  fireEvent.click(await more(484))
  const jump = (value: string) => {
    fireEvent.change(screen.getByLabelText('이동할 페이지'), { target: { value } })
    fireEvent.click(button('이동'))
  }
  for (const outside of ['0', '22', '1.5', '']) jump(outside)
  expect(screen.getByText('1–24 / 500장')).toBeTruthy()
  jump('5')
  await waitFor(() => expect(tiles()).toHaveLength(24))
  expect(screen.getByText('97–120 / 500장')).toBeTruthy()
  expect(pages()).toEqual(['이전', '1', '…', '4', '5', '6', '…', '21', '다음', '접기'])
  expect(button('5페이지').getAttribute('aria-current')).toBe('page')
  expect(waferOffsets(fetcher)).toEqual([0, 96])
  fireEvent.click(button('21페이지'))
  await waitFor(() => expect(tiles()).toHaveLength(20))
})
it.each([[1200, 16], [800, 12], [600, 8], [400, 6], [300, 4]])('shows two rows of what a %i px block holds', async (width, shown) => {
  setElementWidth(width)
  renderBlock(dieResult('a', '맵', 35))
  await more(35 - shown)
  expect(tiles()).toHaveLength(shown)
})
it('has nothing to expand when every wafer already shows', async () => {
  renderBlock(dieResult('a', '맵', 5))
  await waitFor(() => expect(tiles()).toHaveLength(5))
  expect(screen.queryByRole('button', { name: /더 보기|다음/ })).toBeNull()
})
it('offers a retry for a page that did not load', async () => {
  const result = dieResult('a', '맵', 35)
  let down = true
  renderBlock(result, url => url.searchParams.get('offset') === '24' && down ? Response.json({}, { status: 503 })
    : Response.json(wafersPage(result, 35, Number(url.searchParams.get('offset')))))
  fireEvent.click(await more(19))
  fireEvent.click(button('다음'))
  const alert = await screen.findByRole('alert')
  down = false
  fireEvent.click(within(alert).getByRole('button', { name: '다시 시도' }))
  await waitFor(() => expect(tiles()).toHaveLength(11))
})
