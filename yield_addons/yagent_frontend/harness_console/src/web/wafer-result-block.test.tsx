import { cleanup, fireEvent, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { dieResult, mapResult, matrixHtml, png, renderBlock, stubGalleryDom, waferOffsets } from './gallery-test-utils'

beforeEach(stubGalleryDom)
afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.unstubAllGlobals() })
const actions = () => [...document.querySelectorAll('.web-wafer-actions > :is(button, details)')].map(item => (item.querySelector('summary') ?? item).textContent)

it('heads the wafers with their number, opens the interactive map and comes back', async () => {
  const { container } = renderBlock(dieResult('a', '맵', 35))
  expect(await screen.findByText('웨이퍼 맵 35장')).toBeTruthy()
  expect(actions()).toEqual(['맵 열기', '다운로드'])
  expect(container.querySelector('img, iframe')).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: '맵 열기' }))
  expect(screen.getByTitle('전체 맵').tagName).toBe('IFRAME')
  expect(container.querySelector('.web-wafer-grid')).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: '미리보기로 돌아가기' }))
  expect(container.querySelector('.web-wafer-grid')).toBeTruthy()
  expect(container.querySelector('iframe')).toBeNull()
})
it('opens a matrix as before and asks for no wafers', () => {
  const { container, fetcher } = renderBlock(mapResult('b', '설비 매트릭스', [png('Matrix PNG'), matrixHtml('설비 비교')]))
  expect(container.querySelector('iframe')!.title).toBe('설비 비교')
  expect(actions()).toEqual(['미리보기로 돌아가기', '매트릭스 열기', '다운로드'])
  expect(waferOffsets(fetcher)).toEqual([])
})
it('draws a cummap as before and asks for no wafers', async () => {
  const table = (table_id: string) => ({ table_id, title: table_id, columns: [], total_rows: 1, complete: true, units: {}, missing_reason: null })
  const result = { ...mapResult('c', '누적 맵', [png('Cummap')]), tables: [table('wafer_map_groups'), table('wafer_map_cells')] }
  const { container, fetcher } = renderBlock(result, url => {
    const table_id = url.searchParams.get('table_id')
    return Response.json({ result_id: result.result_id, table_id, complete: true, total_rows: 1, offset: 0,
      rows: table_id === 'wafer_map_groups' ? [{ group_id: 'g', wafer_count: 1, fail_rate: 0 }] : [{ group_id: 'g', row: 0, col: 0, fail_rate: 0 }] })
  })
  await waitFor(() => expect(container.querySelectorAll('.wafer-map-gallery canvas')).toHaveLength(1))
  expect(waferOffsets(fetcher)).toEqual([])
})
it('keeps the published PNGs of a result whose wafers cannot be read', async () => {
  const { container } = renderBlock(dieResult('a', '맵', 35), () => Response.json({ detail: 'Not found' }, { status: 404 }))
  await waitFor(() => expect([...container.querySelectorAll('img')].map(image => image.alt)).toEqual(['PNG 1', 'PNG 2']))
  expect(container.querySelector('.web-wafer-grid')).toBeNull()
  expect(actions()).toEqual(['맵 열기', '다운로드'])
})
it('names each interactive map when there are several and says what is incomplete', async () => {
  const result = dieResult('a', '일부 맵', 3, [png('PNG'), ['맵 (1/2)', 'wafer-map', 'text/html'], ['맵 (2/2)', 'wafer-map', 'text/html']])
  renderBlock({ ...result, status: 'partial', tables: [{ ...result.tables[0], complete: false, missing_reason: 'max_dies' }] })
  expect(await screen.findByText('웨이퍼 맵 3장')).toBeTruthy()
  expect(actions()).toEqual(['맵 열기: 맵 (1/2)', '맵 열기: 맵 (2/2)', '다운로드'])
  expect(screen.getByText('일부 맵 · partial')).toBeTruthy()
  expect(screen.getByText(/dies: max_dies \(3행\)/)).toBeTruthy()
})
it('downloads the file picked from the menu', async () => {
  vi.stubGlobal('URL', Object.assign(URL, { createObjectURL: () => 'blob:x', revokeObjectURL() {} }))
  const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {})
  const result = mapResult('b', '맵', [png('one.png'), png('two.png')])
  const { container, fetcher } = renderBlock(result, () => new Response('bytes'))
  expect([...container.querySelectorAll('.web-wafer-menu li')].map(item => item.textContent)).toEqual(['one.png', 'two.png'])
  fireEvent.click(screen.getByText('다운로드'))
  fireEvent.click(screen.getByText('two.png', { selector: 'button' }))
  await waitFor(() => expect(click).toHaveBeenCalledOnce())
  expect(fetcher.mock.calls.at(-1)![0]).toBe(result.artifact_refs[1].href)
})
