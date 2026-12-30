import { createContext, useContext, type PropsWithChildren, type ReactNode } from 'react'
import { useStore } from '@nanostores/react'
import { queryOptions, useQuery } from '@tanstack/react-query'
import { $galleryMode, revealGalleryResult } from './gallery-state'
import { useInlineMapAnchor } from './inline-map-anchor'
import { artifactUrl, employeeKey, relativeUrl, requestJson, validArtifactRef, YIELD_API, type ResultSummary } from './yield-api'

const ArtifactFetch = createContext<typeof fetch | null>(null)
export const useArtifactFetcher = () => useContext(ArtifactFetch)
export function ArtifactPresentationProvider({fetcher,children}:PropsWithChildren<{fetcher:typeof fetch}>) {
  return <ArtifactFetch.Provider value={fetcher}>{children}</ArtifactFetch.Provider>
}
export const summaryKey=(sid:string,rid:string) => [employeeKey(),sid,rid,'summary'] as const
export const summaryQuery=(sid:string,rid:string,fetcher:typeof fetch) => queryOptions({queryKey:summaryKey(sid,rid),staleTime:Infinity,retry:false,
  queryFn:async ({signal}) => {
    const result=await requestJson<ResultSummary>(fetcher,YIELD_API+'/results/'+encodeURIComponent(rid)+'?'+new URLSearchParams({session_id:sid}),'GET',undefined,signal)
    if(result.result_id!==rid || result.session_id!==sid) throw Error('Invalid result owner')
    return result
  }})

/** A map in an answer, PNG or HTML, is a jump to its gallery card, or in inline mode the place where its result is
 * drawn (`InlineWaferScope`). An `image` waits
 * for the summary that tells whether it is a map; anything else shows at once. */
export function ArtifactPresentation({src,title,image,children}:{src:string;title:string;image?:boolean;children:ReactNode}) {
  const fetcher=useArtifactFetcher()
  const url=artifactUrl(src)
  return fetcher && url ? <OwnedArtifact src={relativeUrl(url)} title={title} image={image} fetcher={fetcher}>{children}</OwnedArtifact> : children
}
function OwnedArtifact({src,title,image,fetcher,children}:{src:string;title:string;image?:boolean;fetcher:typeof fetch;children:ReactNode}) {
  const url=artifactUrl(src)!
  const sid=url.searchParams.get('session_id')!, aid=url.pathname.split('/').at(-1)!, rid=aid.split('.')[0]
  const summary=useQuery(summaryQuery(sid,rid,fetcher))
  const mode=useStore($galleryMode)
  const anchor=useInlineMapAnchor(rid,sid)
  if(image && summary.isPending) return null
  const result=summary.data
  const ref=result?.artifact_refs.find(ref => ref.artifact_id===aid && validArtifactRef(ref,result))
  if(!result?.is_wafer_map || !ref || !['wafer-map','matrix'].includes(ref.kind)) return children
  if(mode==='inline' && anchor) return <span ref={anchor} className="web-wafer-anchor" data-result={rid}/>
  return <button type="button" onClick={() => {
    if(revealGalleryResult(rid)) return
    // The gallery did not load. A matrix reads its packed panels through the viewer page, never on its own.
    window.open(ref.kind==='matrix' ? '/?'+new URLSearchParams({matrix_viewer:src}) : src,'_blank','noopener')
  }}>{title} · 갤러리에서 보기</button>
}

export function ResultStatus({result}:{result:ResultSummary}) {
  return <span><span>{result.summary} · {result.status}</span>{' '}<MapCoverage result={result}/></span>
}
export function MapCoverage({result}:{result:ResultSummary}) {
  const scope=result.scope ?? {}
  const facts=(scope.map_aggregate ?? scope.wafer_maps ?? scope) as Record<string,unknown>
  const labels:Record<string,string>={measurement_count:'측정',included_measurement_count:'포함된 측정',wafer_count:'웨이퍼',
    included_wafer_count:'포함된 웨이퍼',missing_group_measurements:'그룹 누락',conflicting_group_measurements:'그룹 충돌',
    missing_history_measurements:'공정 이력 누락',missing_value_measurements:'값 누락',matched_lot_count:'조회된 LOT'}
  const counts=Object.entries(labels).filter(([key]) => typeof facts[key]==='number').map(([key,label]) => `${label} ${facts[key]}건`)
  return counts.length ? <span aria-label="데이터 범위">{counts.join(' · ')}</span> : null
}
