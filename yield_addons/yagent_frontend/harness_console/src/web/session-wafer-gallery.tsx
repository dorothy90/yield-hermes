import { summaryKey } from './artifact-presentation'
import { useEffect } from 'react'
import { queryOptions, useQuery, useQueryClient, type QueryClient } from '@tanstack/react-query'
import type { HermesGateway } from '@/api/client'
import { WaferResultBlock } from './wafer-result-block'
import { employeeKey, requestJson, waferRefs, YIELD_API, type ResultSummary } from './yield-api'

const sessionResultsQuery=(storedId:string|null,fetcher:typeof fetch,client:QueryClient) =>
  queryOptions({queryKey:['yield-session-results',employeeKey(),storedId],enabled:!!storedId,
    queryFn:async ({signal}) => {
      const sid=storedId!
      const result=await requestJson<{session_id:string;results:ResultSummary[]}>(fetcher,YIELD_API+'/sessions/'+encodeURIComponent(sid), 'GET',undefined,signal)
      if(result.session_id!==sid) throw Error('Invalid session result owner')
      for(const item of result.results) client.setQueryData(summaryKey(item.session_id,item.result_id),item)
      return result.results
    }})

/** Results that have a card, oldest first as the server lists them. */
function waferResults(listed:ResultSummary[]=[]) {
  return [...new Map(listed.filter(result => {
    const {htmlRefs,previews}=waferRefs(result)
    return result.is_wafer_map && htmlRefs.length+previews.length>0
  }).map(result => [result.result_id,result])).values()]
}

/** Reads the listing `SessionWaferListing` keeps fresh, without a fetch or a gateway subscription of its own. */
export function useWaferResults(storedId:string|null,fetcher:typeof fetch) {
  const client=useQueryClient()
  const listing=useQuery({...sessionResultsQuery(storedId,fetcher,client),enabled:false})
  return {listing,results:waferResults(listing.data)}
}

/** Fetches the session's results and again after each tool and answer, for the drawer and the inline maps.
 *  Renders nothing. Mounted once per chat. */
export function SessionWaferListing({storedId,runtimeId,gateway,fetcher}:{
  storedId:string|null; runtimeId:string|null; gateway:HermesGateway; fetcher:typeof fetch
}) {
  const client=useQueryClient()
  const {refetch}=useQuery(sessionResultsQuery(storedId,fetcher,client))
  useEffect(() => {
    const refresh=({session_id}:{session_id?:string}) => {
      if(storedId && (session_id===runtimeId || session_id===storedId)) void refetch()
    }
    const off=gateway.on('tool.complete',refresh)
    const offTurn=gateway.on('message.complete',refresh)
    return () => {off();offTurn()}
  },[gateway,storedId,runtimeId,refetch])
  return null
}

export function SessionWaferGallery({storedId,fetcher}:{storedId:string|null;fetcher:typeof fetch}) {
  const {listing,results}=useWaferResults(storedId,fetcher)
  if(!storedId || listing.isError) return null
  return <section className="web-session-maps" aria-label="세션 웨이퍼 맵">{results.map(result =>
    <section key={result.result_id} id={'yield-result-'+result.result_id} tabIndex={-1} aria-label={result.summary}>
      <WaferResultBlock result={result} fetcher={fetcher} variant="drawer"/>
    </section>
  )}</section>
}
