import { useQuery } from '@tanstack/react-query'
import { employeeKey, artifactUrl, relativeUrl, type ArtifactRef, type ResultSummary } from './yield-api'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { createPortal } from 'react-dom'
import { X } from 'lucide-react'
import { OpenOriginalLink } from './OpenOriginalLink'
import { readWaferMaps, type WaferMapGroup, type WaferMaps } from './wafer-map-data'
import './wafer-map-gallery.css'

const palette = [[232, 244, 238], [145, 204, 195], [70, 132, 163], [77, 69, 126]]
const percent = new Intl.NumberFormat('ko-KR', { style: 'percent', maximumFractionDigits: 1 })
const count = new Intl.NumberFormat('ko-KR')
function MapCanvas({ maps, group, size }: { maps: WaferMaps; group: WaferMapGroup; size: number }) {
  const ref = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const context = ref.current?.getContext('2d')
    if (!context) return
    const side = (size - 6) / Math.max(maps.columns, maps.rows)
    const left = (size - maps.columns * side) / 2
    const top = (size - maps.rows * side) / 2
    context.clearRect(0, 0, size, size)
    for (const cell of group.cells) {
      const fraction = maps.high === maps.low ? 0.5 : (cell.fail_rate - maps.low) / (maps.high - maps.low)
      const position = fraction * (palette.length - 1)
      const i = Math.min(Math.floor(position), palette.length - 2)
      const rgb = palette[i].map((v, channel) => Math.round(v + (palette[i + 1][channel] - v) * (position - i)))
      context.fillStyle = 'rgb(' + rgb.join(',') + ')'
      const x = left + (cell.col - maps.minCol) * side
      const y = top + (cell.row - maps.minRow) * side
      context.fillRect(x, y, side * 0.98, side * 0.98)
    }
  }, [group, maps, size])
  return <canvas aria-hidden="true" ref={ref} width={size} height={size}/>
}

function groupStats(group: WaferMapGroup) {
  return count.format(group.waferCount) + '장 · ' + percent.format(group.failRate)
}

export type ZoomSelection<T> = { item: T; trigger: HTMLButtonElement }

export function ZoomDialog({ label, trigger, dismiss, className = '', children }: {
  label: string; trigger: HTMLButtonElement; dismiss: () => void; className?: string; children: ReactNode
}) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const dialog = ref.current!
    dialog.showModal()
    return () => {
      dialog.close()
      if (trigger.isConnected) trigger.focus({ preventScroll: true })
    }
  }, [trigger])
  return createPortal(<dialog ref={ref} className={'wafer-map-zoom ' + className} aria-label={label + ' 맵 확대'}
    onCancel={event => { event.preventDefault(); dismiss() }} onClick={event => { if (event.target === ref.current) dismiss() }}>
    <div className="wafer-map-zoom-body">
      <button type="button" className="wafer-map-close" onClick={dismiss} aria-label="닫기"><X size={18}/></button>
      {children}
    </div>
  </dialog>, document.body)
}

/** Published map PNGs (one per LOT) as tiles; a tile opens its original at full size. */
export function WaferPngTiles({ refs }: { refs: ArtifactRef[] }) {
  const [zoom, setZoom] = useState<ZoomSelection<ArtifactRef> | null>(null)
  const image = (ref: ArtifactRef) => <img src={relativeUrl(artifactUrl(ref.href)!)} alt={ref.title} loading="lazy"/>
  return <>
    <span className="wafer-map-grid">{refs.map(ref =>
      <button className="wafer-map-tile" key={ref.artifact_id} type="button" aria-label={ref.title + ' 맵 확대'} onClick={event => setZoom({ item: ref, trigger: event.currentTarget })}>
        {image(ref)}
        <strong>{ref.title}</strong>
      </button>)}</span>
    {zoom && <ZoomDialog className="wafer-png-zoom" label={zoom.item.title} trigger={zoom.trigger} dismiss={() => setZoom(null)}>
      {image(zoom.item)}
      <strong>{zoom.item.title}</strong>
    </ZoomDialog>}
  </>
}

export function WaferMapGallery({ src, title, children, fetcher=fetch, result }: {
  src:string; title:string; children:ReactNode; fetcher?:typeof fetch; result?:ResultSummary
}) {
  const url=artifactUrl(src)
  const sid=result?.session_id ?? url?.searchParams.get('session_id') ?? ''
  const rid=result?.result_id ?? url?.pathname.split('/').at(-1)?.split('.')[0] ?? ''
  const query=useQuery({queryKey:[employeeKey(),sid,rid],staleTime:Infinity,retry:false,
    queryFn:({signal}) => readWaferMaps(src,signal,fetcher,result)})
  const maps=query.isError ? null : query.data
  const [zoom, setZoom] = useState<ZoomSelection<WaferMapGroup> | null>(null)
  if (maps === null) return <>{children}</>
  const original = result ? null : <OpenOriginalLink href={src}/>
  if (!maps) return <span className="wafer-map-loading"><span role="status">맵 불러오는 중…</span>{original}</span>
  const caption = maps.label ? maps.label + '별 누적 웨이퍼 맵' : title
  return <span className="wafer-map-gallery" role="figure" aria-label={caption}>
    <span className="wafer-map-heading">
      <strong>{caption}</strong>
      <span className="wafer-map-scale"><span>좌표별 불량률</span>{percent.format(maps.low)}
        {maps.low !== maps.high && <><i aria-hidden="true"/>{percent.format(maps.high)}</>}
      </span>
      {original}
    </span>
    <span className="wafer-map-grid">{maps.groups.map(group =>
      <button className="wafer-map-tile" key={group.id} type="button" aria-label={group.id + ' 맵 확대'} onClick={event => setZoom({ item: group, trigger: event.currentTarget })}>
        <MapCanvas maps={maps} group={group} size={300}/>
        <strong>{group.id}</strong><small>{groupStats(group)}</small>
      </button>)}</span>
    {zoom && <ZoomDialog label={zoom.item.id} trigger={zoom.trigger} dismiss={() => setZoom(null)}>
      <MapCanvas maps={maps} group={zoom.item} size={768}/>
      <strong>{zoom.item.id}</strong><small>{groupStats(zoom.item)}</small>
    </ZoomDialog>}
  </span>
}
