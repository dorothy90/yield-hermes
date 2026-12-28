import { useState } from 'react'
import { ResultStatus } from './artifact-presentation'
import { revealGalleryResult } from './gallery-state'
import { waferRefs } from './session-wafer-gallery'
import { ZoomDialog, type ZoomSelection } from './wafer-map-gallery'
import { artifactUrl, relativeUrl, type ArtifactRef, type ResultSummary } from './yield-api'

type MapImage = { ref: ArtifactRef; result: ResultSummary }

const PAIR = 2
const Picture = ({ image }: { image: ArtifactRef }) => <img src={relativeUrl(artifactUrl(image.href)!)} alt={image.title} loading="lazy"/>

/** Every map PNG of the session in one row: enlarge one, or pick two to see side by side. */
export function CompareStrip({ results }: { results: ResultSummary[] }) {
  const [picked, setPicked] = useState<string[]>([])
  const [zoom, setZoom] = useState<ZoomSelection<MapImage[]> | null>(null)
  const images = new Map<string, MapImage>(results.flatMap(result =>
    waferRefs(result).previews.map(ref => [ref.artifact_id, { ref, result }] as const)))
  const pair = picked.flatMap(id => images.get(id) ?? [])
  const toggle = (id: string) => setPicked(ids => ids.includes(id) ? ids.filter(other => other !== id) : [...ids, id])
  return <div className="web-compare">
    <div className="web-compare-strip" role="group" aria-label="비교할 맵">{results.map(result => {
      const { previews, htmlRefs } = waferRefs(result)
      if (!previews.length) return htmlRefs.map(html =>
        <button type="button" key={html.artifact_id} className="web-gallery-chip" title={result.summary} onClick={() => revealGalleryResult(result.result_id)}>
          {html.kind === 'matrix' ? '매트릭스 열기' : '맵 열기'}: {html.title}
        </button>)
      return previews.map(ref => {
        const chosen = pair.some(image => image.ref.artifact_id === ref.artifact_id)
        return <div key={ref.artifact_id} className="web-compare-tile" title={ref.title + ' · ' + result.summary}>
          <button type="button" aria-label={ref.title + ' 맵 확대'} onClick={event => setZoom({ item: [{ ref, result }], trigger: event.currentTarget })}><Picture image={ref}/></button>
          <button type="button" aria-label={'비교 선택: ' + ref.title} aria-pressed={chosen} disabled={!chosen && pair.length >= PAIR} onClick={() => toggle(ref.artifact_id)}>{ref.title}</button>
        </div>
      })
    })}</div>
    {images.size > 0 && <button type="button" className="web-gallery-button" disabled={pair.length !== PAIR} onClick={event => setZoom({ item: pair, trigger: event.currentTarget })}>나란히 비교 ({pair.length}/{PAIR})</button>}
    {zoom && <ZoomDialog className="wafer-png-zoom" label={zoom.item.map(({ ref }) => ref.title).join(' · ')} trigger={zoom.trigger} dismiss={() => setZoom(null)}>
      <div className="wafer-compare-pair">{zoom.item.map(({ ref, result }) =>
        <figure key={ref.artifact_id}><Picture image={ref}/><figcaption><strong>{ref.title}</strong><ResultStatus result={result}/></figcaption></figure>)}
      </div>
    </ZoomDialog>}
  </div>
}
