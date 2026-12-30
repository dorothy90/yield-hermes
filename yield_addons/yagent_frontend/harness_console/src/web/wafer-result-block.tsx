import { useId, useRef, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { YieldTableArtifactFrame } from '@/components/assistant-ui/embeds/frame-embed'
import { ArtifactPresentationProvider, ResultStatus } from './artifact-presentation'
import { WaferMapGallery, WaferPngTiles } from './wafer-map-gallery'
import { WaferTileGrid } from './wafer-tile-grid'
import { hasDieTable, waferChunkQuery } from './wafer-tiles'
import { artifactUrl, downloadArtifact, relativeUrl, waferRefs, type ArtifactRef, type ResultSummary } from './yield-api'
import './wafer-result-block.css'

/** One map result, in an answer or in the drawer: every wafer as a tile. Results without individual wafers (cummaps,
 * matrices, report maps) and those whose tiles cannot be read keep their own published map. */
export function WaferResultBlock({ result, fetcher, variant }: { result: ResultSummary; fetcher: typeof fetch; variant: 'inline' | 'drawer' }) {
  // undefined: nothing chosen yet, so the default view; null: the user went back to the preview.
  const [openedId, setOpenedId] = useState<string | null | undefined>(undefined)
  const visualId = useId()
  const { refs, htmlRefs, previews } = waferRefs(result)
  const wafers = hasDieTable(result)
  const tiles = useQuery({ ...waferChunkQuery(result, 0, fetcher), enabled: wafers })
  const first = tiles.data
  const pending = wafers && tiles.isPending
  const defaultHtml = wafers && !tiles.isError ? undefined : htmlRefs.find(ref => ref.kind === 'matrix') ?? (previews.length ? undefined : htmlRefs[0])
  const opened = openedId === undefined ? defaultHtml : htmlRefs.find(ref => ref.artifact_id === openedId)
  const preview = previews[0] ?? htmlRefs[0]
  if (!preview) return null
  const src = (ref: ArtifactRef) => relativeUrl(artifactUrl(ref.href)!)
  const openLabel = (html: ArtifactRef) => (html.kind === 'matrix' ? '매트릭스 열기' : '맵 열기') +
    (htmlRefs.filter(ref => ref.kind === html.kind).length > 1 ? ': ' + html.title : '')
  const incomplete = result.tables.filter(table => !table.complete)
  return <div className="web-wafer-block" data-variant={variant}>
    <header className="web-wafer-head">
      <strong title={result.summary}>{first ? `웨이퍼 맵 ${first.total}장` : pending ? '웨이퍼 맵' : (opened ?? preview).title}</strong>
      <div className="web-wafer-actions">
        {opened && (first || previews.length > 0) && <button type="button" onClick={() => setOpenedId(null)}>미리보기로 돌아가기</button>}
        {htmlRefs.map(html => <button type="button" key={html.artifact_id} aria-pressed={opened === html} aria-controls={visualId}
          onClick={() => setOpenedId(html.artifact_id)}>{openLabel(html)}</button>)}
        <DownloadMenu refs={refs} fetcher={fetcher}/>
      </div>
    </header>
    {(result.status !== 'success' || incomplete.length > 0) && <div className="web-wafer-note">
      <ResultStatus result={result}/>
      {incomplete.map(table => <p key={table.table_id}>{table.title}: {table.missing_reason || '일부 데이터'} ({table.total_rows}행)</p>)}
    </div>}
    <div id={visualId}>
      {opened ? <ArtifactPresentationProvider fetcher={fetcher}>
        <YieldTableArtifactFrame key={opened.artifact_id} src={src(opened)} title={opened.title}>{null}</YieldTableArtifactFrame>
      </ArtifactPresentationProvider>
        : first ? first.total > 0 && <WaferTileGrid result={result} fetcher={fetcher} first={first}/>
        : pending ? <p className="wafer-map-loading" role="status">맵 불러오는 중…</p>
        : <WaferMapGallery src={src(preview)} title={preview.title} result={result} fetcher={fetcher}>
          <WaferPngTiles refs={previews}/>
        </WaferMapGallery>}
    </div>
  </div>
}

function DownloadMenu({ refs, fetcher }: { refs: ArtifactRef[]; fetcher: typeof fetch }) {
  const menu = useRef<HTMLDetailsElement>(null)
  const close = () => { menu.current!.open = false }
  return <details ref={menu} className="web-wafer-menu"
    onBlur={event => { if (event.relatedTarget && !event.currentTarget.contains(event.relatedTarget)) close() }}
    onKeyDown={event => {
      if (event.key !== 'Escape' || !menu.current!.open) return
      event.preventDefault()
      event.stopPropagation()
      close()
      menu.current!.querySelector('summary')!.focus()
    }}>
    <summary>다운로드</summary>
    <ul>{refs.map(ref => <li key={ref.artifact_id}><button type="button" onClick={() => {
      close()
      void downloadArtifact({ path: ref.href, sessionId: ref.session_id, suggestedName: ref.filename }, fetcher).catch(error => window.alert(error.message))
    }}>{ref.filename || ref.title}</button></li>)}</ul>
  </details>
}
