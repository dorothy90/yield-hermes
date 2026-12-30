import { useCallback, useMemo, useState, type PropsWithChildren } from 'react'
import { createPortal } from 'react-dom'
import { useStore } from '@nanostores/react'
import { useQuery } from '@tanstack/react-query'
import type { ThreadMessage } from '@assistant-ui/react'
import { parseMaybeObject } from '@/components/assistant-ui/tool/fallback-model/format'
import { summaryQuery, useArtifactFetcher } from './artifact-presentation'
import { $galleryMode } from './gallery-state'
import { InlineMapAnchors, type InlineMapAnchor } from './inline-map-anchor'
import { WaferResultBlock } from './wafer-result-block'
import { waferRefs } from './yield-api'

interface ScopeProps { messages: readonly ThreadMessage[]; indices: readonly number[]; live: boolean }
interface MapResult { resultId: string; sessionId: string }

/** Map results the tools of these messages returned, in call order, once each. */
export function producedWaferResults(messages: readonly ThreadMessage[], indices: readonly number[]): MapResult[] {
  const found = new Map<string, MapResult>()
  for (const index of indices) {
    const message = messages[index]
    if (message?.role !== 'assistant') continue
    for (const part of message.content) {
      if (part.type !== 'tool-call') continue
      const { is_wafer_map, result_id, session_id } = parseMaybeObject(part.result)
      if (is_wafer_map === true && typeof result_id === 'string' && /^[0-9a-f]{32}$/.test(result_id) && typeof session_id === 'string') {
        found.set(result_id, { resultId: result_id, sessionId: session_id })
      }
    }
  }
  return [...found.values()]
}

/** The first link of each result, in reading order. */
function firstLinks(anchors: readonly InlineMapAnchor[]) {
  const first = new Map<string, InlineMapAnchor>()
  for (const anchor of anchors) {
    const best = first.get(anchor.resultId)
    if (!best || best.element.compareDocumentPosition(anchor.element) & Node.DOCUMENT_POSITION_PRECEDING) first.set(anchor.resultId, anchor)
  }
  return first
}

/** Owns the map blocks of one answer, so a result is drawn once however often it is linked: at its first link, or
 * after the finished answer when it has none. */
export function InlineWaferScope({ messages, indices, live, children }: PropsWithChildren<ScopeProps>) {
  const inline = useStore($galleryMode) === 'inline'
  const [anchors, setAnchors] = useState<readonly InlineMapAnchor[]>([])
  const register = useCallback((anchor: InlineMapAnchor) => {
    setAnchors(current => [...current, anchor])
    return () => setAnchors(current => current.filter(other => other !== anchor))
  }, [])
  const produced = useMemo(() => inline ? producedWaferResults(messages, indices) : [], [inline, messages, indices])
  const linked = firstLinks(anchors)
  return <InlineMapAnchors.Provider value={register}>
    {children}
    {inline && [...linked.values()].map(anchor => createPortal(<InlineBlock {...anchor}/>, anchor.element, anchor.resultId))}
    {!live && produced.filter(result => !linked.has(result.resultId)).map(result =>
      <div key={result.resultId} className="web-wafer-trailing"><InlineBlock {...result}/></div>)}
  </InlineMapAnchors.Provider>
}

function InlineBlock({ resultId, sessionId }: MapResult) {
  const fetcher = useArtifactFetcher()
  return fetcher && <OwnedBlock resultId={resultId} sessionId={sessionId} fetcher={fetcher}/>
}
function OwnedBlock({ resultId, sessionId, fetcher }: MapResult & { fetcher: typeof fetch }) {
  const { data: result } = useQuery(summaryQuery(sessionId, resultId, fetcher))
  return result?.is_wafer_map && waferRefs(result).refs.length ? <WaferResultBlock result={result} fetcher={fetcher} variant="inline"/> : null
}
