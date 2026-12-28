import { ArtifactPresentationProvider, ResultStatus, summaryKey } from './artifact-presentation'
import { useEffect, useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import type { HermesGateway } from '@/api/client'
import { YieldTableArtifactFrame } from '@/components/assistant-ui/embeds/frame-embed'
import { WaferMapGallery, WaferPngTiles } from './wafer-map-gallery'
import { artifactUrl, relativeUrl, downloadArtifact, employeeKey, requestJson, validArtifactRef, YIELD_API, type ResultSummary } from './yield-api'

export function SessionWaferGallery({storedId,runtimeId,gateway,fetcher}: {
  storedId:string|null; runtimeId:string|null; gateway:HermesGateway; fetcher:typeof fetch
}) {
  const client=useQueryClient()
  const listing=useQuery({queryKey:['yield-session-results',employeeKey(),storedId],enabled:!!storedId,
    queryFn:async ({signal}) => {
      const sid=storedId!
      const result=await requestJson<{session_id:string;results:ResultSummary[]}>(fetcher,YIELD_API+'/sessions/'+encodeURIComponent(sid), 'GET',undefined,signal)
      if(result.session_id!==sid) throw Error('Invalid session result owner')
      for(const item of result.results) client.setQueryData(summaryKey(item.session_id,item.result_id),item)
      return result.results
    }})
  const {refetch}=listing
  useEffect(() => {
    const refresh=({session_id}:{session_id?:string}) => {
      if(storedId && (session_id===runtimeId || session_id===storedId)) void refetch()
    }
    const off=gateway.on('tool.complete',refresh)
    const offTurn=gateway.on('message.complete',refresh)
    return () => {off();offTurn()}
  },[gateway,storedId,runtimeId,refetch])
  if(!storedId) return null
  if(listing.isError) {
    const status=(listing.error as {status?:number}).status
    return <p role="alert">결과를 불러오지 못했어요{status ? ` (HTTP ${status})` : ''}. <button onClick={() => void refetch()}>다시 시도</button></p>
  }
  const results=[...new Map(listing.data?.filter(result => result.is_wafer_map).map(result => [result.result_id,result])).values()]
  return <section className="web-session-maps" aria-label="세션 웨이퍼 맵">{results.map(result =>
    <ResultCard key={result.result_id} result={result} fetcher={fetcher}/>
  )}</section>
}

function ResultCard({result,fetcher}:{result:ResultSummary;fetcher:typeof fetch}) {
  // undefined: nothing chosen yet, so the default view; null: the user went back to the preview.
  const [openedId,setOpenedId]=useState<string|null|undefined>(undefined)
  const refs=[...new Map(result.artifact_refs.filter(ref => ['wafer-map','matrix'].includes(ref.kind) && validArtifactRef(ref,result)).map(ref => [ref.artifact_id,ref])).values()]
  const htmlRefs=refs.filter(ref => ref.mime.split(';')[0].trim()==='text/html')
  const previews=refs.filter(ref => ref.mime.startsWith('image/'))
  const defaultHtml=htmlRefs.find(ref => ref.kind==='matrix') ?? (previews.length ? undefined : htmlRefs[0])
  const opened=openedId===undefined ? defaultHtml : htmlRefs.find(ref => ref.artifact_id===openedId)
  const ref=opened ?? previews[0]
  if(!ref) return null
  const src=relativeUrl(artifactUrl(ref.href)!)
  const visualId='yield-visual-'+result.result_id
  return <section id={'yield-result-'+result.result_id} tabIndex={-1} aria-label={result.summary}>
    <ResultStatus result={result}/>
    {result.tables.filter(table => !table.complete).map(table => <p key={table.table_id}>{table.title}: {table.missing_reason || '일부 데이터'} ({table.total_rows}행)</p>)}
    <div className="web-map-open-controls">{htmlRefs.map(html => <button type="button" key={html.artifact_id}
      aria-pressed={opened?.artifact_id===html.artifact_id} aria-controls={visualId}
      onClick={() => setOpenedId(html.artifact_id)}>
      {html.kind==='matrix' ? '매트릭스 열기' : '맵 열기'}: {html.title}
    </button>)}
      {opened && previews.length>0 && <button type="button" onClick={() => setOpenedId(null)}>미리보기로 돌아가기</button>}
    </div>
    <div id={visualId}>
      {opened ? <ArtifactPresentationProvider fetcher={fetcher}>
        <YieldTableArtifactFrame key={opened.artifact_id} src={src} title={opened.title}>{null}</YieldTableArtifactFrame>
      </ArtifactPresentationProvider> : <WaferMapGallery src={src} title={ref.title} result={result} fetcher={fetcher}>
        <WaferPngTiles refs={previews}/>
      </WaferMapGallery>}
    </div>
    <ul aria-label="원본 파일">{refs.map(ref => <li key={ref.artifact_id}>
      <a href={relativeUrl(artifactUrl(ref.href)!)} target="_blank" rel="noopener noreferrer">{ref.filename || ref.title}</a>{' '}
      <button onClick={() => void downloadArtifact({path:ref.href,sessionId:ref.session_id,suggestedName:ref.filename},fetcher).catch(error => window.alert(error.message))}>다운로드</button>
    </li>)}</ul>
  </section>
}
