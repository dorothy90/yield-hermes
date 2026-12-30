import { useStore } from '@nanostores/react'
import { Search, X, ZoomIn } from 'lucide-react'
import { Dialog } from 'radix-ui'
import { useState, type RefObject } from 'react'
import { confirm } from '@/store/confirm'
import { WaferMapSlot } from './defect-wafer-map'
import { DefectZoom } from './defect-wafer-zoom'
import { $selectedDefectId, MAPS_PAGE, useDefectItems, useDefectMaps, useDefectMutations, type DefectItem, type DefectWafer, type WaferMap } from './defect-wafers-api'
import { NONE, filterItems, fullDate, itemPrompt, itemStats, operOptions, shortDate, waferName, yieldPercent } from './defect-wafers-model'
import './SkillsCatalog.css'
import './DefectWafers.css'

interface Props {
  fetcher: typeof fetch
  container: RefObject<HTMLElement | null>
  /** Opens a new chat with this text in the composer. */
  onAnalyze: (prompt: string) => void
}

export function DefectWafersPage({ fetcher, container, onAnalyze }: Props) {
  const items = useDefectItems(fetcher)
  const [query, setQuery] = useState('')
  const [chosenOper, setOper] = useState('')
  const selectedId = useStore($selectedDefectId)
  const all = items.data ?? []
  const opers = operOptions(all)
  const oper = opers.includes(chosenOper) ? chosenOper : ''  // its last item may have been deleted
  const visible = filterItems(all, query, oper)
  const selected = visible.find(item => item.id === selectedId) ?? visible[0]
  return <section className="defects" aria-label="불량 웨이퍼">
    <nav className="defects-crumb" aria-label="현재 위치">
      <span>불량 웨이퍼</span>{selected && <><i aria-hidden="true">/</i><b aria-current="page">{selected.title}</b></>}
    </nav>
    {items.isPending ? <p className="defects-notice" role="status">불량 웨이퍼를 불러오는 중…</p>
      : items.isError && !items.data ? <p className="defects-notice" role="alert">불량 웨이퍼를 불러오지 못했습니다. <button type="button" onClick={() => void items.refetch()}>다시 시도</button></p>
      : !all.length ? <div className="defects-notice">
        <strong>아직 등록한 불량 웨이퍼가 없습니다.</strong>
        <p>채팅에서 "이 웨이퍼를 &lt;이름&gt;(으)로 등록해 줘"라고 하면 여기에 모입니다.</p>
      </div>
      : <div className="defects-split">
        <div className="defects-list">
          <header>
            <h1>불량 웨이퍼 <span>{all.length}</span></h1>
            <p>채팅에서 등록한 웨이퍼를 불량 이름별로 모았습니다.</p>
          </header>
          <div className="defects-filter">
            <label><Search size={14} aria-hidden="true"/><input type="search" aria-label="불량 이름 또는 LOT 검색" placeholder="불량 이름 또는 LOT 검색" value={query} onChange={event => setQuery(event.target.value)}/></label>
            <select aria-label="공정" value={oper} onChange={event => setOper(event.target.value)}>
              <option value="">공정 전체</option>
              {opers.map(name => <option key={name}>{name}</option>)}
            </select>
          </div>
          <p className="defects-summary"><span>불량 이름 {visible.length}개 · 웨이퍼 {visible.reduce((total, item) => total + item.wafers.length, 0)}장</span><span>최근 등록순</span></p>
          {visible.length ? <ul>{visible.map(item => <li key={item.id}>
            <DefectCard item={item} fetcher={fetcher} selected={item === selected} onSelect={() => $selectedDefectId.set(item.id)}/>
          </li>)}</ul>
            : <p className="defects-notice">조건에 맞는 불량 이름이 없습니다. <button type="button" onClick={() => { setQuery(''); setOper('') }}>필터 지우기</button></p>}
        </div>
        {selected && <DefectDetail key={selected.id} item={selected} fetcher={fetcher} container={container} onAnalyze={onAnalyze}/>}
      </div>}
  </section>
}

function DefectCard({ item, fetcher, selected, onSelect }: { item: DefectItem; fetcher: typeof fetch; selected: boolean; onSelect: () => void }) {
  const { mapOf } = useDefectMaps(fetcher, item, 3)
  const { waferCount, lotCount } = itemStats(item)
  return <button type="button" className="defect-card" aria-current={selected || undefined} aria-label={item.title} onClick={onSelect}>
    <span className="defect-card-top"><strong>{item.title}</strong>{item.oper && <em className="defect-pill">{item.oper}</em>}</span>
    <span className="defect-card-body">
      <span className="defect-card-meta"><span>웨이퍼 {waferCount}장</span><span>LOT {lotCount}개</span><span>등록일 {shortDate(item.last_registered_at)}</span></span>
      <span className="defect-card-maps">{item.wafers.slice(0, 3).map(wafer =>
        <span key={wafer.seq}><WaferMapSlot wafer={mapOf(wafer)} size={44}/><small>WF {wafer.wf_id}</small></span>)}</span>
    </span>
  </button>
}

function DefectDetail({ item, fetcher, container, onAnalyze }: { item: DefectItem } & Props) {
  const [shown, setShown] = useState(MAPS_PAGE)
  const [zoom, setZoom] = useState<{ index: number; trigger: HTMLButtonElement } | null>(null)
  const maps = useDefectMaps(fetcher, item, MAPS_PAGE, shown)
  const { remove, unregister } = useDefectMutations(fetcher)
  const { waferCount, lotCount } = itemStats(item)
  const wafers = item.wafers.slice(0, shown)
  const busy = remove.isPending || unregister.isPending
  const failure = (remove.error ?? unregister.error)?.message

  async function deleteItem() {
    const confirmed = await confirm({ title: '불량 항목을 삭제할까요?', confirmLabel: '삭제', destructive: true,
      description: `'${item.title}' 항목과 등록된 웨이퍼 ${waferCount}장을 모두 지웁니다.` })
    if (confirmed) remove.mutate(item.id)
  }
  async function unregisterWafer(wafer: DefectWafer) {
    if (waferCount === 1) {
      setZoom(null)  // a modal <dialog> would cover the confirmation
      const confirmed = await confirm({ title: '마지막 웨이퍼를 등록 해제할까요?', confirmLabel: '등록 해제', destructive: true,
        description: `마지막 웨이퍼입니다. 등록 해제하면 '${item.title}' 항목도 함께 삭제됩니다.` })
      if (!confirmed) return
    }
    unregister.mutate({ id: item.id, seq: wafer.seq })
  }

  return <article className="defects-detail" aria-label={item.title}>
    <header className="defect-detail-head">
      <h2>{item.title}</h2>
      <div>
        <button type="button" className="defect-button" disabled={busy} onClick={() => void deleteItem()}>삭제</button>
        <RenameDialog item={item} fetcher={fetcher} container={container}/>
        <button type="button" className="defect-button" data-primary onClick={() => onAnalyze(itemPrompt(item))}>채팅으로 분석</button>
      </div>
    </header>
    {failure && !zoom && <p className="defect-error" role="alert">{failure}</p>}
    <dl className="defect-stats">
      <div><dt>등록 웨이퍼</dt><dd>{waferCount}장</dd></div>
      <div><dt>LOT</dt><dd>{lotCount}개</dd></div>
      <div><dt>공정</dt><dd>{item.oper ?? NONE}</dd></div>
      <div><dt>최근 등록일</dt><dd>{fullDate(item.last_registered_at)}</dd></div>
    </dl>
    <div className="defect-section">
      <h3>등록한 웨이퍼 <span>최근 등록순</span></h3>
      {maps.failed && <p role="status">맵을 불러오지 못했습니다. <button type="button" disabled={maps.retrying} onClick={maps.retry}>다시 시도</button></p>}
      <p className="defect-legend"><span>통과</span><span data-fail>불량</span></p>
    </div>
    <div className="defect-grid">{wafers.map((wafer, index) =>
      <WaferTile key={wafer.seq} wafer={wafer} map={maps.mapOf(wafer)} oper={item.oper} newest={index === 0} busy={busy}
        onZoom={trigger => setZoom({ index, trigger })} onUnregister={() => void unregisterWafer(wafer)}/>)}</div>
    {waferCount > shown && <button type="button" className="defect-button defect-more" onClick={() => setShown(shown + MAPS_PAGE)}>웨이퍼 더 보기</button>}
    <div className="defect-hints">
      <p><strong>웨이퍼 추가 등록</strong>채팅에서 "이 웨이퍼도 {item.title}(으)로 등록해 줘"라고 하면 여기에 추가됩니다. 이미 등록한 웨이퍼는 중복되지 않습니다.</p>
      <p><strong>등록 해제와 삭제</strong>등록 해제는 해당 웨이퍼만 이 목록에서 빼고, 삭제는 '{item.title}' 항목 전체를 지웁니다.</p>
    </div>
    <footer className="defect-status"><span>맵을 누르면 확대해서 볼 수 있습니다.</span><span>채팅으로 분석 → '{item.title}'에 등록된 웨이퍼 전체로 대화 시작</span></footer>
    {zoom && <DefectZoom item={item} wafers={wafers} mapOf={maps.mapOf} trigger={zoom.trigger} busy={busy} error={failure}
      index={Math.min(zoom.index, wafers.length - 1)} onIndex={index => setZoom({ ...zoom, index })}
      onClose={() => setZoom(null)} onAnalyze={onAnalyze} onUnregister={wafer => void unregisterWafer(wafer)}/>}
  </article>
}

function WaferTile({ wafer, map: shown, oper, newest, busy, onZoom, onUnregister }: {
  wafer: DefectWafer; map: WaferMap; oper: string | null; newest: boolean; busy: boolean
  onZoom: (trigger: HTMLButtonElement) => void; onUnregister: () => void
}) {
  const { map } = shown
  return <section className="defect-tile" aria-label={waferName(wafer)}>
    <header>
      <div><strong>{waferName(wafer)}</strong><small>{oper ?? map?.oper ?? NONE}</small></div>
      {newest && <em>최근 추가</em>}
    </header>
    <button type="button" className="defect-tile-map" aria-label={waferName(wafer) + ' 맵 확대'} onClick={event => onZoom(event.currentTarget)}>
      <WaferMapSlot wafer={shown} size={180}/><ZoomIn size={14} aria-hidden="true"/>
    </button>
    <p className="defect-metrics"><span title="맵 기준 통과 die 비율">수율 <b>{map ? yieldPercent(map) : NONE}</b></span><span>불량 <b>{map ? `${map.fail_count.toLocaleString('ko-KR')}개` : NONE}</b></span></p>
    {shown.stale && <small>이전 조회 기준</small>}
    <footer><span>{wafer.order}번째 등록</span><button type="button" disabled={busy} aria-label={waferName(wafer) + ' 등록 해제'} onClick={onUnregister}>× 등록 해제</button></footer>
  </section>
}

function RenameDialog({ item, fetcher, container }: { item: DefectItem; fetcher: typeof fetch; container: RefObject<HTMLElement | null> }) {
  const [open, setOpen] = useState(false)
  const [title, setTitle] = useState('')
  const { rename } = useDefectMutations(fetcher)
  const next = title.trim()
  return <Dialog.Root open={open} onOpenChange={value => { setOpen(value); setTitle(item.title); rename.reset() }}>
    <Dialog.Trigger asChild><button type="button" className="defect-button">이름 변경</button></Dialog.Trigger>
    <Dialog.Portal container={container.current}>
      <Dialog.Overlay className="skill-dialog-overlay"/>
      <Dialog.Content className="skill-dialog defect-rename" aria-describedby={undefined}>
        <div className="skill-dialog-head">
          <Dialog.Title>이름 변경</Dialog.Title>
          <Dialog.Close asChild><button type="button" className="skill-close" aria-label="닫기"><X size={15} strokeWidth={1.8}/></button></Dialog.Close>
        </div>
        <form onSubmit={event => {
          event.preventDefault()
          rename.mutate({ id: item.id, title: next }, { onSuccess: () => setOpen(false) })
        }}>
          <label>불량 이름<input value={title} maxLength={100} onChange={event => setTitle(event.target.value)}/></label>
          {rename.isError && <p className="defect-error" role="alert">{rename.error.message}</p>}
          <button type="submit" className="defect-button" data-primary disabled={!next || next === item.title || rename.isPending}>저장</button>
        </form>
      </Dialog.Content>
    </Dialog.Portal>
  </Dialog.Root>
}
