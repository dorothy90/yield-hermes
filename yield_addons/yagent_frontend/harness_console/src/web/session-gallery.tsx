import { useLayoutEffect, type KeyboardEvent } from 'react'
import { flushSync } from 'react-dom'
import { useStore } from '@nanostores/react'
import { X } from 'lucide-react'
import { $galleryMode, $galleryOpen, resetGalleryView } from './gallery-state'
import { SessionWaferGallery, useWaferResults } from './session-wafer-gallery'
import './session-gallery.css'

const PANEL_ID = 'web-gallery-panel'
const OPEN_ID = 'web-gallery-open'
const CLOSE_ID = 'web-gallery-close'

function toggleDrawer(open: boolean) {
  // The control to focus is inert, or not rendered, until this commits.
  flushSync(() => $galleryOpen.set(open))
  document.getElementById(open ? CLOSE_ID : OPEN_ID)?.focus({ preventScroll: true })
}

/** Opens the drawer. Inline mode draws the maps in the answers and needs neither this nor the panel. */
export function GalleryBar({ storedId, fetcher }: { storedId: string | null; fetcher: typeof fetch }) {
  const { listing, results } = useWaferResults(storedId, fetcher)
  const mode = useStore($galleryMode)
  const open = useStore($galleryOpen)
  if (mode === 'inline') return null
  if (listing.isError) {
    const status = (listing.error as { status?: number }).status
    return <div className="web-gallery-bar"><p role="alert">결과를 불러오지 못했어요{status ? ` (HTTP ${status})` : ''}. <button type="button" onClick={() => void listing.refetch()}>다시 시도</button></p></div>
  }
  if (!results.length) return null
  return <div className="web-gallery-bar">
    <div className="web-gallery-summary">
      <strong>웨이퍼 맵 {results.length}건</strong>
      <button type="button" id={OPEN_ID} className="web-gallery-button" aria-expanded={open} aria-controls={PANEL_ID} onClick={() => toggleDrawer(true)}>갤러리 열기</button>
    </div>
  </div>
}

export function GalleryPanel({ storedId, fetcher }: { storedId: string | null; fetcher: typeof fetch }) {
  const { listing, results } = useWaferResults(storedId, fetcher)
  const mode = useStore($galleryMode)
  const open = useStore($galleryOpen)
  useLayoutEffect(() => resetGalleryView, [storedId])
  if (mode === 'inline') return null
  // GalleryBar reports a failed listing, where it is visible with the drawer closed.
  const empty = !results.length || listing.isError
  const closeOnEscape = (event: KeyboardEvent<HTMLElement>) => {
    // The enlarged map is a portal: its events reach here through React, not through the DOM.
    if (event.key !== 'Escape' || event.defaultPrevented || !event.currentTarget.contains(event.target as Node)) return
    event.preventDefault()
    event.stopPropagation()
    toggleDrawer(false)
  }
  return <>
    {open && !empty && <button type="button" className="web-gallery-backdrop" tabIndex={-1} aria-label="갤러리 닫기" onClick={() => toggleDrawer(false)}/>}
    <aside id={PANEL_ID} className="web-gallery-panel" aria-label="웨이퍼 맵 갤러리" data-open={open || undefined}
      hidden={empty} inert={!open} aria-hidden={!open || undefined} tabIndex={-1} onKeyDown={closeOnEscape}>
      <header className="web-gallery-header">
        <strong>웨이퍼 맵 갤러리</strong>
        <button type="button" id={CLOSE_ID} className="web-gallery-button" onClick={() => toggleDrawer(false)}><X size={14} aria-hidden="true"/>닫기</button>
      </header>
      <SessionWaferGallery storedId={storedId} fetcher={fetcher}/>
    </aside>
  </>
}
