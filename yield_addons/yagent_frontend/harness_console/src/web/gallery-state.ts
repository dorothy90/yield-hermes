import { atom } from 'nanostores'
import { flushSync } from 'react-dom'

export type GalleryMode = 'drawer' | 'split' | 'compare'

const STORAGE_KEY = 'yagent_gallery_mode'
const URL_PARAM = 'gallery'
const modeNames: Record<string, GalleryMode | undefined> = {
  a: 'drawer', drawer: 'drawer', b: 'split', split: 'split', c: 'compare', compare: 'compare',
}

export function parseGalleryMode(value: string | null | undefined): GalleryMode | null {
  const name = value?.toLowerCase() ?? ''
  return (Object.hasOwn(modeNames, name) && modeNames[name]) || null
}

/** A shared link (`/?gallery=b`) wins over the mode this browser saved. */
export function initialGalleryMode(
  search: string,
  readSaved: () => string | null | undefined = () => globalThis.localStorage?.getItem(STORAGE_KEY),
): GalleryMode {
  const linked = parseGalleryMode(new URLSearchParams(search).get(URL_PARAM))
  if (linked) return linked
  try {
    return parseGalleryMode(readSaved()) ?? 'drawer'
  } catch {
    return 'drawer' // Storage is blocked, e.g. private browsing.
  }
}

export const $galleryMode = atom<GalleryMode>(initialGalleryMode(globalThis.location?.search ?? ''))
export const $galleryOpen = atom(false)
export const $gallerySelected = atom<string | null>(null)

export function setGalleryMode(mode: GalleryMode) {
  $galleryOpen.set(false)
  $galleryMode.set(mode)
  try {
    globalThis.localStorage?.setItem(STORAGE_KEY, mode)
  } catch {
    // The choice still holds for this page.
  }
  // A link parameter left in place would override this choice on the next reload.
  const url = new URL(window.location.href)
  if (!url.searchParams.has(URL_PARAM)) return
  url.searchParams.delete(URL_PARAM)
  window.history.replaceState(window.history.state, '', url)
}

export function resetGalleryView() {
  $galleryOpen.set(false)
  $gallerySelected.set(null)
}

/** Show a result's card and focus it; false when the gallery has no such card. */
export function revealGalleryResult(resultId: string): boolean {
  const card = document.getElementById('yield-result-' + resultId)
  if (!card) return false
  // A closed drawer or an unselected card can neither scroll nor take focus until this has rendered.
  flushSync(() => {
    $gallerySelected.set(resultId)
    $galleryOpen.set(true)
  })
  // Not smooth: a drawer's lazy images load as it opens, and only a finished scroll stays anchored while they grow.
  card.scrollIntoView({ block: 'start' })
  card.focus({ preventScroll: true })
  return true
}
