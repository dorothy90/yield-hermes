import { cleanup, fireEvent, screen, waitFor, within } from '@testing-library/react'
import { afterEach, expect, it } from 'vitest'
import { settleConfirm } from '@/store/confirm'
import { $selectedDefectId } from './defect-wafers-api'
import { cards, defect, registered, renderDefects, tile } from './defect-wafers-test-utils'

afterEach(() => { settleConfirm(false); cleanup(); $selectedDefectId.set(null) })

const edge = defect('t_1', '엣지 링', 'STEP-B', [[9, 'SYN1A', 2], [4, 'SYN2B', 7], [3, 'SYN1A', 1]], registered(12, 30))
const spot = defect('t_2', '중앙 스팟', 'STEP-A', [[8, 'QQ9', 5]])
const detail = (name: string) => screen.findByRole('article', { name })
const crumb = () => screen.getByRole('navigation', { name: '현재 위치' }).textContent

it('lists the defect names with their counts and opens the most recent one', async () => {
  renderDefects([edge, spot])
  expect((await screen.findByRole('heading', { level: 1 })).textContent).toBe('불량 웨이퍼 2')
  expect(screen.getByText('불량 이름 2개 · 웨이퍼 4장')).toBeTruthy()
  expect(cards()).toEqual(['엣지 링', '중앙 스팟'])
  const card = screen.getByRole('button', { name: '엣지 링' })
  expect(card.getAttribute('aria-current')).toBe('true')
  expect(card.textContent).toContain('STEP-B')
  expect(card.textContent).toContain('웨이퍼 3장LOT 2개등록일 12.30')
  expect(card.textContent).toContain('WF 2WF 7WF 1')
  expect(crumb()).toBe('불량 웨이퍼/엣지 링')
})

it('shows the chosen item with its stats and wafers, newest first', async () => {
  renderDefects([spot, edge])
  fireEvent.click(await screen.findByRole('button', { name: '엣지 링' }))
  const shown = await detail('엣지 링')
  expect([...shown.querySelectorAll('dd')].map(value => value.textContent)).toEqual(['3장', '2개', 'STEP-B', '2026.12.30'])
  const tiles = within(shown).getAllByRole('region')
  expect(tiles.map(entry => entry.getAttribute('aria-label'))).toEqual(['LOT SYN1A · WF 2', 'LOT SYN2B · WF 7', 'LOT SYN1A · WF 1'])
  expect(tiles.map(entry => entry.textContent!.includes('최근 추가'))).toEqual([true, false, false])
  expect(tiles.map(entry => /\d번째 등록/.exec(entry.textContent!)![0])).toEqual(['3번째 등록', '2번째 등록', '1번째 등록'])
  expect(crumb()).toBe('불량 웨이퍼/엣지 링')
})

it('narrows the list by LOT and process and can clear the filter', async () => {
  renderDefects([edge, spot])
  const search = await screen.findByRole('searchbox', { name: '불량 이름 또는 LOT 검색' })
  const process = screen.getByRole('combobox', { name: '공정' })
  expect(within(process).getAllByRole('option').map(option => option.textContent)).toEqual(['공정 전체', 'STEP-A', 'STEP-B'])
  fireEvent.change(search, { target: { value: 'qq9' } })
  expect(cards()).toEqual(['중앙 스팟'])
  expect(await detail('중앙 스팟')).toBeTruthy()
  fireEvent.change(process, { target: { value: 'STEP-B' } })
  expect(cards()).toEqual([])
  expect(screen.queryByRole('article')).toBeNull()
  expect(screen.getByText('불량 이름 0개 · 웨이퍼 0장')).toBeTruthy()
  expect(crumb()).toBe('불량 웨이퍼')
  fireEvent.click(screen.getByRole('button', { name: '필터 지우기' }))
  expect(cards()).toEqual(['엣지 링', '중앙 스팟'])
})

it('explains how to register when there is nothing yet', async () => {
  renderDefects([])
  expect(await screen.findByText('아직 등록한 불량 웨이퍼가 없습니다.')).toBeTruthy()
  expect(crumb()).toBe('불량 웨이퍼')
})

it('offers a retry when the list cannot be read', async () => {
  const { server } = renderDefects([spot], { listDown: true })
  expect((await screen.findByRole('alert')).textContent).toContain('불량 웨이퍼를 불러오지 못했습니다.')
  server.listDown = false
  fireEvent.click(screen.getByRole('button', { name: '다시 시도' }))
  expect(await detail('중앙 스팟')).toBeTruthy()
})

it('writes a dash for unknown dates and processes', async () => {
  renderDefects([defect('t_3', '스크래치', null, [[1, 'L', 1]])])
  expect((await screen.findByRole('button', { name: '스크래치' })).textContent).toContain('등록일 —')
  expect([...(await detail('스크래치')).querySelectorAll('dd')].map(value => value.textContent)).toEqual(['1장', '1개', '—', '—'])
})

it('shows a dash and a retry while the map source is down, then yield and fail count', async () => {
  const { server } = renderDefects([spot], { mapSource: 'unavailable' })
  const retry = await within(await detail('중앙 스팟')).findByRole('button', { name: '다시 시도' })
  expect((await tile('LOT QQ9 · WF 5')).textContent).toContain('수율 —불량 —')
  server.mapSource = 'ok'
  fireEvent.click(retry)
  await waitFor(async () => expect((await tile('LOT QQ9 · WF 5')).textContent).toContain('수율 92.0%불량 2개'))
  expect(screen.queryByRole('button', { name: '다시 시도' })).toBeNull()
})

it('renames an item and keeps the dialog open when the name is taken', async () => {
  renderDefects([edge, spot])
  fireEvent.click(within(await detail('엣지 링')).getByRole('button', { name: '이름 변경' }))
  const input = screen.getByRole<HTMLInputElement>('textbox', { name: '불량 이름' })
  const save = screen.getByRole<HTMLButtonElement>('button', { name: '저장' })
  expect([input.value, save.disabled]).toEqual(['엣지 링', true])
  fireEvent.change(input, { target: { value: '  ' } })
  expect(save.disabled).toBe(true)
  fireEvent.change(input, { target: { value: '중앙 스팟' } })
  fireEvent.click(save)
  expect((await screen.findByRole('alert')).textContent).toBe('같은 이름의 불량 항목이 이미 있습니다.')
  fireEvent.change(input, { target: { value: ' 엣지 불량 ' } })
  fireEvent.click(save)
  expect(await detail('엣지 불량')).toBeTruthy()
  await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
  expect(cards()).toEqual(['엣지 불량', '중앙 스팟'])
})

it('deletes an item only after confirmation', async () => {
  const { deleted } = renderDefects([edge, spot])
  const press = async () => fireEvent.click(within(await detail('엣지 링')).getByRole('button', { name: '삭제' }))
  await press()
  let dialog = await screen.findByRole('dialog')
  expect(dialog.textContent).toContain("'엣지 링' 항목과 등록된 웨이퍼 3장을 모두 지웁니다.")
  settleConfirm(false)
  await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
  expect(deleted()).toEqual([])
  await press()
  dialog = await screen.findByRole('dialog')
  fireEvent.click(within(dialog).getByRole('button', { name: '삭제' }))
  await waitFor(() => expect(cards()).toEqual(['중앙 스팟']))
  expect(deleted()).toEqual(['/api/plugins/yield/wafer-items/t_1'])
  expect(await detail('중앙 스팟')).toBeTruthy()
})

it('unregisters a wafer at once, but asks before the last one takes the item along', async () => {
  const { deleted } = renderDefects([edge, spot])
  fireEvent.click(await screen.findByRole('button', { name: 'LOT SYN2B · WF 7 등록 해제' }))
  await waitFor(() => expect(screen.queryByRole('region', { name: 'LOT SYN2B · WF 7' })).toBeNull())
  expect(deleted()).toEqual(['/api/plugins/yield/wafer-items/t_1/wafers/4'])
  fireEvent.click(screen.getByRole('button', { name: '중앙 스팟' }))
  fireEvent.click(await screen.findByRole('button', { name: 'LOT QQ9 · WF 5 등록 해제' }))
  const dialog = await screen.findByRole('dialog')
  expect(dialog.textContent).toContain("'중앙 스팟' 항목도 함께 삭제됩니다.")
  expect(deleted()).toHaveLength(1)
  fireEvent.click(within(dialog).getByRole('button', { name: '등록 해제' }))
  await waitFor(() => expect(cards()).toEqual(['엣지 링']))
})

it('says when a change was refused and keeps the wafer', async () => {
  const { server } = renderDefects([edge])
  const button = await screen.findByRole('button', { name: 'LOT SYN2B · WF 7 등록 해제' })
  server.items = []
  fireEvent.click(button)
  expect((await screen.findByRole('alert')).textContent).toBe('Not found')
})

it('reads the maps of a long item page by page', async () => {
  const many = defect('t_9', '많음', 'STEP-A', Array.from({ length: 26 }, (_, i) => [26 - i, 'L', 26 - i]))
  renderDefects([many])
  const shown = await detail('많음')
  expect(within(shown).getAllByRole('region')).toHaveLength(24)
  fireEvent.click(within(shown).getByRole('button', { name: '웨이퍼 더 보기' }))
  expect(within(shown).getAllByRole('region')).toHaveLength(26)
  await waitFor(async () => expect((await tile('LOT L · WF 1')).textContent).toContain('수율 92.0%'))
  expect(within(shown).queryByRole('button', { name: '웨이퍼 더 보기' })).toBeNull()
})

it('starts an analysis chat about the whole item', async () => {
  const { onAnalyze } = renderDefects([edge])
  fireEvent.click(within(await detail('엣지 링')).getByRole('button', { name: '채팅으로 분석' }))
  expect(onAnalyze).toHaveBeenCalledOnce()
  expect(onAnalyze.mock.calls[0][0]).toContain('wafer_item_id="t_1"')
})
