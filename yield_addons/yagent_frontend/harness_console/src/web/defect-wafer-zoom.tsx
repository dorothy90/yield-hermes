import { ChevronLeft, ChevronRight } from 'lucide-react'
import { useEffect } from 'react'
import { WaferMapSlot } from './defect-wafer-map'
import type { DefectItem, DefectWafer, WaferMap } from './defect-wafers-api'
import { NONE, waferName, waferPrompt, yieldPercent } from './defect-wafers-model'
import { ZoomDialog } from './wafer-map-gallery'

interface Props {
  item: DefectItem
  wafers: DefectWafer[]
  mapOf: (wafer: DefectWafer) => WaferMap
  index: number
  trigger: HTMLButtonElement
  busy: boolean
  error?: string
  onIndex: (index: number) => void
  onClose: () => void
  onAnalyze: (prompt: string) => void
  onUnregister: (wafer: DefectWafer) => void
}

export function DefectZoom({ item, wafers, mapOf, index, trigger, busy, error, onIndex, onClose, onAnalyze, onUnregister }: Props) {
  const last = wafers.length - 1
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'ArrowLeft' && index > 0) onIndex(index - 1)
      if (event.key === 'ArrowRight' && index < last) onIndex(index + 1)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [index, last, onIndex])
  const wafer = wafers[index]
  const shown = mapOf(wafer)
  const map = shown.map
  const oper = item.oper ?? map?.oper ?? null
  return <ZoomDialog className="defect-zoom" label={waferName(wafer)} trigger={trigger} dismiss={onClose}>
    <header className="defect-zoom-head">
      <h2>{waferName(wafer)}</h2>
      <p>불량 이름: {item.title}{oper && ` · ${oper}`}</p>
    </header>
    <div className="defect-zoom-main">
      <div className="defect-zoom-stage">
        <button type="button" aria-label="이전 웨이퍼" disabled={index === 0} onClick={() => onIndex(index - 1)}><ChevronLeft size={20}/></button>
        <WaferMapSlot wafer={shown} size={560}/>
        <button type="button" aria-label="다음 웨이퍼" disabled={index === last} onClick={() => onIndex(index + 1)}><ChevronRight size={20}/></button>
      </div>
      <aside className="defect-zoom-side" aria-label="웨이퍼 정보">
        <dl>
          <div><dt>불량 이름</dt><dd>{item.title}</dd></div>
          <div><dt>공정</dt><dd>{oper ?? NONE}</dd></div>
          <div><dt>LOT</dt><dd>{wafer.lot_id}</dd></div>
          <div><dt>웨이퍼</dt><dd>WF {wafer.wf_id}</dd></div>
          <div><dt>등록 순서</dt><dd>{wafer.order}번째 등록</dd></div>
        </dl>
        <div className="defect-zoom-yield">
          <span title="맵 기준 통과 die 비율">수율</span>
          <strong>{map ? yieldPercent(map) : NONE}</strong>
          {map && <>
            <i className="defect-bar" aria-hidden="true"><b style={{ width: `${100 * map.pass_count / map.die_count}%` }}/></i>
            <p><span>통과 {map.pass_count.toLocaleString('ko-KR')}</span><span>불량 {map.fail_count.toLocaleString('ko-KR')}</span></p>
          </>}
          {shown.stale && <small>이전 조회 기준</small>}
        </div>
        {!!map?.top_fail_bins.length && <section className="defect-bins" aria-label="불량 BIN 상위 5개">
          <h3>불량 BIN 상위 5개</h3>
          <ol>{map.top_fail_bins.map(bin => <li key={bin.name}><span>{bin.name}</span><b>{bin.count.toLocaleString('ko-KR')}</b></li>)}</ol>
        </section>}
        {error && <p role="alert">{error}</p>}
        <div className="defect-zoom-actions">
          <button type="button" className="defect-button" data-primary onClick={() => onAnalyze(waferPrompt(item, wafer, map?.oper ?? null))}>채팅으로 분석</button>
          <button type="button" className="defect-button" disabled={busy} onClick={() => onUnregister(wafer)}>× 이 웨이퍼 등록 해제</button>
        </div>
      </aside>
    </div>
    <footer className="defect-film">
      <div role="group" aria-label="등록한 웨이퍼 목록">{wafers.map((entry, i) =>
        <button type="button" key={entry.seq} aria-current={i === index || undefined} onClick={() => onIndex(i)}>
          <WaferMapSlot wafer={mapOf(entry)} size={56}/><span>{entry.lot_id} · WF {entry.wf_id}</span>
        </button>)}</div>
      <p><b>{index + 1} / {wafers.length}</b><span>← → 이전·다음 웨이퍼</span></p>
    </footer>
  </ZoomDialog>
}
