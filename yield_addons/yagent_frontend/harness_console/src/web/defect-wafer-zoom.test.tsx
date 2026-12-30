import { act, cleanup, fireEvent, screen, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { settleConfirm } from '@/store/confirm'
import { $selectedDefectId } from './defect-wafers-api'
import { cards, defect, renderDefects, tile } from './defect-wafers-test-utils'
import { stubGalleryDom } from './gallery-test-utils'

beforeEach(() => stubGalleryDom({ wide: true }))
afterEach(() => { settleConfirm(false); cleanup(); $selectedDefectId.set(null); vi.unstubAllGlobals() })

const edge = defect('t_1', '엣지 링', 'STEP-A', [[9, 'SYN1A', 2], [4, 'SYN2B', 7], [3, 'SYN1A', 1]])

async function openZoom(wafer: string, items = [edge]) {
  const page = renderDefects(items)
  await waitFor(async () => expect((await tile(wafer)).textContent).toContain('92.0%'))
  const trigger = screen.getByRole('button', { name: wafer + ' 맵 확대' })
  fireEvent.click(trigger)
  return { ...page, trigger, dialog: screen.getByRole('dialog') }
}
const heading = () => within(screen.getByRole('dialog')).getByRole('heading', { level: 2 }).textContent

it('shows the wafer with its counts and top fail bins', async () => {
  const { dialog } = await openZoom('LOT SYN2B · WF 7')
  expect(heading()).toBe('LOT SYN2B · WF 7')
  expect(within(dialog).getByText('불량 이름: 엣지 링 · STEP-A')).toBeTruthy()
  const side = within(dialog).getByRole('complementary', { name: '웨이퍼 정보' })
  expect([...side.querySelectorAll('dd')].map(value => value.textContent)).toEqual(['엣지 링', 'STEP-A', 'SYN2B', 'WF 7', '2번째 등록'])
  expect(side.textContent).toContain('수율92.0%통과 23불량 2')
  expect(within(side).getAllByRole('listitem').map(bin => bin.textContent)).toEqual(['EARLY1', 'LATE1'])
})

it('moves with the arrow keys and buttons and stops at both ends', async () => {
  const { dialog } = await openZoom('LOT SYN2B · WF 7')
  const button = (name: string) => within(dialog).getByRole<HTMLButtonElement>('button', { name })
  expect(dialog.textContent).toContain('2 / 3')
  fireEvent.keyDown(window, { key: 'ArrowRight' })
  expect(heading()).toBe('LOT SYN1A · WF 1')
  fireEvent.keyDown(window, { key: 'ArrowRight' })
  expect(dialog.textContent).toContain('3 / 3')
  expect(button('다음 웨이퍼').disabled).toBe(true)
  fireEvent.keyDown(window, { key: 'ArrowLeft' })
  fireEvent.click(button('이전 웨이퍼'))
  expect(heading()).toBe('LOT SYN1A · WF 2')
  expect(button('이전 웨이퍼').disabled).toBe(true)
})

it('closes on Escape and gives focus back to the tile', async () => {
  const { dialog, trigger } = await openZoom('LOT SYN2B · WF 7')
  fireEvent(dialog, new Event('cancel', { cancelable: true }))  // what a browser sends a modal <dialog> on Escape
  expect(screen.queryByRole('dialog')).toBeNull()
  expect(document.activeElement).toBe(trigger)
})

it('marks the shown wafer in the filmstrip and jumps to another', async () => {
  const { dialog } = await openZoom('LOT SYN2B · WF 7')
  const film = within(within(dialog).getByRole('group', { name: '등록한 웨이퍼 목록' })).getAllByRole('button')
  expect(film.map(entry => [entry.textContent, entry.getAttribute('aria-current')])).toEqual([
    ['SYN1A · WF 2', null], ['SYN2B · WF 7', 'true'], ['SYN1A · WF 1', null]])
  fireEvent.click(film[0])
  expect(heading()).toBe('LOT SYN1A · WF 2')
})

it('starts an analysis chat about this wafer only', async () => {
  const { dialog, onAnalyze } = await openZoom('LOT SYN2B · WF 7')
  fireEvent.click(within(dialog).getByRole('button', { name: '채팅으로 분석' }))
  expect(onAnalyze.mock.calls[0][0]).toContain('"lot_id":"SYN2B","wf_ids":[7]')
  expect(onAnalyze.mock.calls[0][0]).not.toContain('SYN1A')
})

it('unregisters the shown wafer and moves on to the next', async () => {
  const { dialog, deleted } = await openZoom('LOT SYN2B · WF 7')
  fireEvent.click(within(dialog).getByRole('button', { name: '× 이 웨이퍼 등록 해제' }))
  await waitFor(() => expect(heading()).toBe('LOT SYN1A · WF 1'))
  expect(screen.getByRole('dialog').textContent).toContain('2 / 2')
  expect(deleted()).toEqual(['/api/plugins/yield/wafer-items/t_1/wafers/4'])
})

it('asks outside the zoom before unregistering the last wafer', async () => {
  const { dialog, deleted } = await openZoom('LOT QQ9 · WF 5', [defect('t_2', '중앙 스팟', null, [[8, 'QQ9', 5]])])
  await act(async () => { fireEvent.click(within(dialog).getByRole('button', { name: '× 이 웨이퍼 등록 해제' })) })
  expect(document.querySelector('.defect-zoom')).toBeNull()
  const question = await screen.findByRole('dialog')
  expect(deleted()).toEqual([])
  fireEvent.click(within(question).getByRole('button', { name: '등록 해제' }))
  expect(await screen.findByText('아직 등록한 불량 웨이퍼가 없습니다.')).toBeTruthy()
  expect(cards()).toEqual([])
})
