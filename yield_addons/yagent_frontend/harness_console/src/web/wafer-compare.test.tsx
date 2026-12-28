import { cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { setGalleryMode } from './gallery-state'
import { mapResult, matrixHtml, png, renderGallery, stubGalleryDom, type RefSpec } from './gallery-test-utils'

const lots = mapResult('a', 'LOT별 맵', [png('LOT1'), png('LOT2')])
const later = mapResult('b', '재측정', [png('LOT3')])
beforeEach(() => { stubGalleryDom({ wide: true }); setGalleryMode('compare') })
afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.unstubAllGlobals() })

const strip = () => screen.findByRole('group', { name: '비교할 맵' })
const pick = (title: string) => screen.getByRole<HTMLButtonElement>('button', { name: '비교 선택: ' + title })
const compare = () => screen.getByRole<HTMLButtonElement>('button', { name: /^나란히 비교/ })

it('enlarges one map from its thumbnail', async () => {
  renderGallery({ parent: [lots, later] })
  fireEvent.click(within(await strip()).getByRole('button', { name: 'LOT3 맵 확대' }))
  const images = within(screen.getByRole('dialog')).getAllByRole('img')
  expect(images.map(image => image.getAttribute('src'))).toEqual([later.artifact_refs[0].href])
})
it('takes exactly two maps, across results, and frees a place when one is dropped', async () => {
  renderGallery({ parent: [lots, later] })
  await strip()
  expect(compare().disabled).toBe(true)
  fireEvent.click(pick('LOT1'))
  expect(compare().disabled).toBe(true)
  expect(pick('LOT2').disabled).toBe(false)
  fireEvent.click(pick('LOT3'))
  expect(compare().disabled).toBe(false)
  expect(pick('LOT2').disabled).toBe(true)
  fireEvent.click(pick('LOT1'))
  expect(compare().disabled).toBe(true)
  expect(pick('LOT2').disabled).toBe(false)
})
it('shows the two maps side by side in the order picked, then gives focus back', async () => {
  renderGallery({ parent: [lots, later] })
  await strip()
  fireEvent.click(pick('LOT3'))
  fireEvent.click(pick('LOT1'))
  fireEvent.click(compare())
  const dialog = screen.getByRole('dialog')
  expect(within(dialog).getAllByRole('img').map(image => [image.getAttribute('alt'), image.getAttribute('src')])).toEqual([
    ['LOT3', later.artifact_refs[0].href], ['LOT1', lots.artifact_refs[0].href]])
  expect(within(dialog).getByText('재측정 · success')).toBeTruthy()
  fireEvent.click(within(dialog).getByRole('button', { name: '닫기' }))
  expect(screen.queryByRole('dialog')).toBeNull()
  expect(document.activeElement).toBe(compare())
})
it('offers a result without a PNG as a chip that opens the drawer on it', async () => {
  renderGallery({ parent: [lots, mapResult('c', '설비 매트릭스', [matrixHtml('설비 비교')])] })
  fireEvent.click(within(await strip()).getByRole('button', { name: '매트릭스 열기: 설비 비교' }))
  expect(document.activeElement).toBe(screen.getByRole('region', { name: '설비 매트릭스' }))
})
it('lists only wafer maps, never tables, plots, CSV or python charts', async () => {
  const other: RefSpec[] = [['수율 표', 'html', 'text/html'], ['산점도', 'html', 'image/png'], ['CSV', 'file', 'text/csv']]
  const report = mapResult('d', '리포트', [...other, ['BIN 누적 맵', 'wafer-map', 'text/html']])
  const foreign = mapResult('e', '차트', [png('chart')])
  foreign.artifact_refs[0].href = '/outputs/run/chart.png'
  renderGallery({ parent: [report, foreign, mapResult('f', '일반 이미지', [png('plain')], false), lots] })
  expect(within(await strip()).getAllByRole('button').map(button => button.getAttribute('aria-label') ?? button.textContent)).toEqual([
    '맵 열기: BIN 누적 맵', 'LOT1 맵 확대', '비교 선택: LOT1', 'LOT2 맵 확대', '비교 선택: LOT2'])
})
