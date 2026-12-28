import { useLayoutEffect, type KeyboardEvent } from 'react'
import { flushSync } from 'react-dom'
import { useStore } from '@nanostores/react'
import { X } from 'lucide-react'
import type { HermesGateway } from '@/api/client'
import { useMediaQuery } from '@/hooks/use-media-query'
import { $galleryMode, $galleryOpen, $gallerySelected, resetGalleryView, setGalleryMode, type GalleryMode } from './gallery-state'
import { SessionWaferGallery, useWaferResults } from './session-wafer-gallery'
import { CompareStrip } from './wafer-compare'
import './session-gallery.css'

const modes: { mode: GalleryMode; label: string; title: string }[] = [
  { mode: 'drawer', label: 'A 서랍', title: '필요할 때 오른쪽에서 갤러리를 엽니다' },
  { mode: 'split', label: 'B 분할', title: '대화 옆에 결과를 하나씩 고정해 봅니다 (좁은 창에서는 서랍)' },
  { mode: 'compare', label: 'C 비교', title: '맵 두 장을 골라 나란히 봅니다' },
]
const PANEL_ID = 'web-gallery-panel'
const OPEN_ID = 'web-gallery-open'
const CLOSE_ID = 'web-gallery-close'

/** Split needs room beside the chat; everything else, compare included, uses the drawer. */
function useGalleryLayout(): 'split' | 'drawer' {
  const wide = useMediaQuery('(min-width: 1180px)')
  return useStore($galleryMode) === 'split' && wide ? 'split' : 'drawer'
}

function toggleDrawer(open: boolean) {
  // The control to focus is inert, or not rendered, until this commits.
  flushSync(() => $galleryOpen.set(open))
  document.getElementById(open ? CLOSE_ID : OPEN_ID)?.focus({ preventScroll: true })
}

export function GalleryBar({ storedId, fetcher }: { storedId: string | null; fetcher: typeof fetch }) {
  const { listing, results } = useWaferResults(storedId, fetcher)
  const mode = useStore($galleryMode)
  const open = useStore($galleryOpen)
  const layout = useGalleryLayout()
  if (listing.isError) {
    const status = (listing.error as { status?: number }).status
    return <div className="web-gallery-bar"><p role="alert">결과를 불러오지 못했어요{status ? ` (HTTP ${status})` : ''}. <button type="button" onClick={() => void listing.refetch()}>다시 시도</button></p></div>
  }
  if (!results.length) return null
  return <div className="web-gallery-bar">
    <div className="web-gallery-summary">
      <strong>웨이퍼 맵 {results.length}건</strong>
      <div className="web-gallery-modes" role="group" aria-label="갤러리 보기 방식">{modes.map(item =>
        <button type="button" key={item.mode} title={item.title} aria-pressed={mode === item.mode} onClick={() => setGalleryMode(item.mode)}>{item.label}</button>)}
      </div>
      {layout === 'drawer' && <button type="button" id={OPEN_ID} className="web-gallery-button" aria-expanded={open} aria-controls={PANEL_ID} onClick={() => toggleDrawer(true)}>갤러리 열기</button>}
    </div>
    {mode === 'compare' && <CompareStrip key={storedId} results={results}/>}
  </div>
}

/** One panel for every mode: only `data-layout` changes, so opened matrices are never reloaded by a switch. */
export function GalleryPanel({ storedId, runtimeId, gateway, fetcher }: {
  storedId: string | null; runtimeId: string | null; gateway: HermesGateway; fetcher: typeof fetch
}) {
  const { listing, results } = useWaferResults(storedId, fetcher)
  const open = useStore($galleryOpen)
  const selected = useStore($gallerySelected)
  const layout = useGalleryLayout()
  useLayoutEffect(() => resetGalleryView, [storedId])
  const split = layout === 'split'
  const shown = split || open
  // GalleryBar reports a failed listing, where it is visible with the drawer closed.
  const empty = !results.length || listing.isError
  const current = results.find(result => result.result_id === selected) ?? results.at(-1)
  const closeOnEscape = (event: KeyboardEvent<HTMLElement>) => {
    // The enlarged map is a portal: its events reach here through React, not through the DOM.
    if (split || event.key !== 'Escape' || event.defaultPrevented || !event.currentTarget.contains(event.target as Node)) return
    event.preventDefault()
    event.stopPropagation()
    toggleDrawer(false)
  }
  return <>
    {!split && open && !empty && <button type="button" className="web-gallery-backdrop" tabIndex={-1} aria-label="갤러리 닫기" onClick={() => toggleDrawer(false)}/>}
    <aside id={PANEL_ID} className="web-gallery-panel" aria-label="웨이퍼 맵 갤러리" data-layout={layout} data-open={shown || undefined}
      hidden={empty} inert={!shown} aria-hidden={!shown || undefined} tabIndex={-1} onKeyDown={closeOnEscape}>
      <header className="web-gallery-header">
        <strong>웨이퍼 맵 갤러리</strong>
        {!split && <button type="button" id={CLOSE_ID} className="web-gallery-button" onClick={() => toggleDrawer(false)}><X size={14} aria-hidden="true"/>닫기</button>}
      </header>
      <SessionWaferGallery storedId={storedId} runtimeId={runtimeId} gateway={gateway} fetcher={fetcher} selectedId={split ? current?.result_id : undefined}/>
      {split && <div className="web-gallery-results" role="group" aria-label="결과 선택">{results.map(result =>
        <button type="button" key={result.result_id} className="web-gallery-chip" title={result.summary} aria-pressed={result === current} onClick={() => $gallerySelected.set(result.result_id)}>{result.summary}</button>)}
      </div>}
    </aside>
  </>
}
