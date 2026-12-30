import { useEffect, useMemo } from 'react'
import { useQueries } from '@tanstack/react-query'
import { ChevronLeft, ChevronRight } from 'lucide-react'
import { WaferCanvas } from './wafer-tile-canvas'
import { ZoomDialog } from './wafer-map-gallery'
import { CHUNK, decodeGrid, paletteOf, tileLabel, waferChunkQuery, yieldText, type WaferChunk, type WaferTile } from './wafer-tiles'
import type { ResultSummary } from './yield-api'

const STRIP = 15
const count = (value: number) => value.toLocaleString('ko-KR')
const minute = (time: string | null) => time && time.slice(5, 16).replace('T', ' ')

const facts = (tile: WaferTile): [string, string | null][] => [
  ['수율', yieldText(tile)], ['통과 다이', `${count(tile.pass_count)} / ${count(tile.die_count)}`],
  ['측정 종료', minute(tile.end_tm)], ['측정 시작', minute(tile.start_tm)], ['검사', tile.oper], ['제품', tile.lot_cd],
]

/** One wafer at full size. Moves through the whole result, loading only the chunks its thumbnail strip shows. */
export function WaferTileZoom({ result, fetcher, first, index, trigger, onIndex, onClose }: {
  result: ResultSummary; fetcher: typeof fetch; first: WaferChunk; index: number; trigger: HTMLButtonElement
  onIndex: (index: number) => void; onClose: () => void
}) {
  const last = first.total - 1
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'ArrowLeft' && index > 0) onIndex(index - 1)
      if (event.key === 'ArrowRight' && index < last) onIndex(index + 1)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [index, last, onIndex])
  const start = Math.max(0, Math.min(index - Math.floor(STRIP / 2), first.total - STRIP))
  const strip = Array.from({ length: Math.min(STRIP, first.total) }, (_, i) => start + i)
  const chunks = [...new Set([start, strip.at(-1)!].map(i => Math.floor(i / CHUNK)))]
  const loaded = useQueries({ queries: chunks.map(chunk => waferChunkQuery(result, chunk, fetcher)) })
  const tileAt = (i: number) => loaded[chunks.indexOf(Math.floor(i / CHUNK))]?.data?.wafers[i % CHUNK]
  const tile = tileAt(index)
  const palette = useMemo(() => paletteOf(first.legend), [first.legend])
  const present = useMemo(() => new Set(tile && decodeGrid(tile)), [tile])
  const label = tile ? tileLabel(tile) : '웨이퍼 ' + (index + 1)
  return <ZoomDialog className="wafer-tile-zoom" label={label} trigger={trigger} dismiss={onClose}>
    <header><h2>{label}</h2><span>{index + 1} / {first.total}</span></header>
    <div className="wafer-zoom-main">
      <button type="button" aria-label="이전 웨이퍼" disabled={index === 0} onClick={() => onIndex(index - 1)}><ChevronLeft size={20}/></button>
      <div className="wafer-zoom-map">{tile ? <WaferCanvas tile={tile} palette={palette} size={680}/>
        : <p role="status">{loaded.some(query => query.isError) ? '웨이퍼 맵을 불러오지 못했어요.' : '맵 불러오는 중…'}</p>}</div>
      <aside aria-label="웨이퍼 정보">{tile && <>
        <h3>측정 정보</h3>
        <dl>{facts(tile).map(([name, value]) => value && <div key={name}><dt>{name}</dt><dd>{value}</dd></div>)}</dl>
        <h3>범례</h3>
        <div className="wafer-zoom-legend" role="group" aria-label="이 웨이퍼의 범례">{first.legend.filter(entry => present.has(entry.index)).map(entry =>
          <span key={entry.index}><i style={{ background: entry.color }}/>{entry.name}</span>)}</div>
      </>}</aside>
      <button type="button" aria-label="다음 웨이퍼" disabled={index === last} onClick={() => onIndex(index + 1)}><ChevronRight size={20}/></button>
    </div>
    <footer role="group" aria-label="웨이퍼 목록">{strip.map(i => {
      const thumb = tileAt(i)
      return <button type="button" key={i} aria-current={i === index || undefined} title={thumb && tileLabel(thumb)} onClick={() => onIndex(i)}>
        {thumb ? <WaferCanvas tile={thumb} palette={palette} size={50}/> : <span className="wafer-zoom-blank"/>}<span>{i + 1}</span>
      </button>
    })}</footer>
  </ZoomDialog>
}
