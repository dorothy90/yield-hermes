import { useCallback, useMemo, useRef, useState, type CSSProperties, type FormEvent } from 'react'
import { flushSync } from 'react-dom'
import { useQuery } from '@tanstack/react-query'
import { useResizeObserver } from '@/hooks/use-resize-observer'
import { WaferCanvas } from './wafer-tile-canvas'
import { WaferTileZoom } from './wafer-tile-zoom'
import { CHUNK, pageNumbers, paletteOf, tileLabel, waferChunkQuery, yieldText, type LegendEntry, type WaferChunk } from './wafer-tiles'
import type { ResultSummary } from './yield-api'

const COLUMNS = [[1040, 8], [780, 6], [520, 4], [380, 3]] as const
const COLLAPSED_ROWS = 2
const JUMP_FROM_PAGES = 6

export function WaferLegend({ legend }: { legend: LegendEntry[] }) {
  return <div className="web-wafer-legend" role="group" aria-label="범례">{legend.map(({ index, name, color, count }) =>
    <span key={index} title={`${name} ${count.toLocaleString('ko-KR')}`}><i style={{ background: color }}/>{name}</span>)}</div>
}

/** Every wafer of a result as one tile: two rows at first, then pages of `CHUNK`. `first` is chunk 0. */
export function WaferTileGrid({ result, fetcher, first }: { result: ResultSummary; fetcher: typeof fetch; first: WaferChunk }) {
  const [expanded, setExpanded] = useState(false)
  const [page, setPage] = useState(0)
  const [zoom, setZoom] = useState<{ index: number; trigger: HTMLButtonElement } | null>(null)
  const [columns, setColumns] = useState<number>(COLUMNS[0][1])
  const grid = useRef<HTMLDivElement>(null)
  useResizeObserver(useCallback(([entry]) => {
    if (entry?.contentRect.width) setColumns(COLUMNS.find(([width]) => entry.contentRect.width >= width)?.[1] ?? 2)
  }, []), grid)
  const palette = useMemo(() => paletteOf(first.legend), [first.legend])
  const chunk = useQuery(waferChunkQuery(result, page, fetcher))

  const { total } = first
  const pages = Math.ceil(total / CHUNK)
  const start = page * CHUNK
  const end = Math.min(total, start + (expanded ? CHUNK : COLLAPSED_ROWS * columns))
  const wafers = (page ? chunk.data : first)?.wafers.slice(0, end - start)
  // The last page keeps the height of the others, so the pager stays under the pointer.
  const padding = expanded && pages > 1 ? CHUNK - (end - start) : 0

  const closeZoom = () => {
    const { index } = zoom!
    flushSync(() => {
      setZoom(null)
      if (index < start || index >= end) {
        setExpanded(true)
        setPage(Math.floor(index / CHUNK))
      }
    })
    grid.current?.querySelector<HTMLElement>(`[data-index="${index}"]`)?.focus({ preventScroll: true })
  }
  const jump = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const wanted = Number(new FormData(event.currentTarget).get('page'))
    if (Number.isInteger(wanted) && wanted >= 1 && wanted <= pages) setPage(wanted - 1)
  }
  return <>
    <WaferLegend legend={first.legend}/>
    <div ref={grid} className="web-wafer-grid" data-expanded={expanded || undefined} aria-busy={!wafers && !chunk.isError} style={{ '--wafer-cols': columns } as CSSProperties}>
      {wafers?.map(tile => <button type="button" key={tile.index} className="web-wafer-tile" data-index={tile.index}
        title={[tile.oper, tile.end_tm].filter(Boolean).join(' · ')} aria-label={`${tileLabel(tile)} 수율 ${yieldText(tile)} 확대`}
        onClick={event => setZoom({ index: tile.index, trigger: event.currentTarget })}>
        <WaferCanvas tile={tile} palette={palette} size={120}/>
        <span className="cap">{tileLabel(tile)}</span>
        <span className="yield">수율 {yieldText(tile)}</span>
      </button>)}
      {!wafers && (chunk.isError
        ? <p role="alert">웨이퍼 맵을 불러오지 못했어요. <button type="button" onClick={() => void chunk.refetch()}>다시 시도</button></p>
        : Array.from({ length: end - start }, (_, i) => <span key={i} className="web-wafer-tile" data-loading aria-hidden="true"/>))}
      {!chunk.isError && Array.from({ length: padding }, (_, i) => <span key={'pad' + i} className="web-wafer-tile" data-pad aria-hidden="true"/>)}
    </div>
    <div className="web-wafer-foot">
      <span aria-live="polite">{start + 1}–{end} / {total}장</span>
      {expanded ? <div className="web-wafer-pager">
        <button type="button" disabled={page === 0} onClick={() => setPage(page - 1)}>이전</button>
        {pageNumbers(page, pages).map((n, i) => n === '…' ? <span key={'gap' + i}>…</span>
          : <button type="button" key={n} aria-label={`${n + 1}페이지`} aria-current={n === page ? 'page' : undefined} onClick={() => setPage(n)}>{n + 1}</button>)}
        <button type="button" disabled={page === pages - 1} onClick={() => setPage(page + 1)}>다음</button>
        {pages >= JUMP_FROM_PAGES && <form noValidate onSubmit={jump}>
          <span>페이지 이동</span>
          <input key={page} name="page" type="number" min={1} max={pages} placeholder={String(page + 1)} aria-label="이동할 페이지"/>
          <button type="submit">이동</button>
        </form>}
        <button type="button" className="web-wafer-collapse" onClick={() => { setExpanded(false); setPage(0) }}>접기</button>
      </div> : end < total && <div className="web-wafer-pager">
        <button type="button" data-primary onClick={() => setExpanded(true)}>더 보기 ({total - end}장)</button>
      </div>}
    </div>
    {zoom && <WaferTileZoom result={result} fetcher={fetcher} first={first} index={zoom.index} trigger={zoom.trigger}
      onIndex={index => setZoom({ ...zoom, index })} onClose={closeZoom}/>}
  </>
}
