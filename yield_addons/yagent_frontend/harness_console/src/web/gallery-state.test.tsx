import { afterEach, expect, it, vi } from 'vitest'
import { $galleryMode, initialGalleryMode, setGalleryMode } from './gallery-state'

afterEach(() => {
  setGalleryMode('drawer')
  vi.unstubAllGlobals()
  window.history.replaceState(null, '', '/')
})

it.each([
  ['a', 'drawer'], ['b', 'split'], ['c', 'compare'], ['B', 'split'],
  ['drawer', 'drawer'], ['split', 'split'], ['Compare', 'compare'],
])('reads ?gallery=%s as %s over the saved mode', (value, mode) => {
  const saved = mode === 'compare' ? 'split' : 'compare'
  expect(initialGalleryMode('?gallery=' + value, () => saved)).toBe(mode)
})
it.each(['', '?gallery=', '?gallery=z', '?gallery=constructor'])('falls back from "%s" to the saved mode, then to the drawer', search => {
  expect(initialGalleryMode(search, () => 'compare')).toBe('compare')
  expect(initialGalleryMode(search, () => null)).toBe('drawer')
  expect(initialGalleryMode(search, () => 'nonsense')).toBe('drawer')
})
it('uses the drawer when storage is missing or blocked', () => {
  expect(initialGalleryMode('', () => undefined)).toBe('drawer')
  expect(initialGalleryMode('', () => { throw new Error('blocked') })).toBe('drawer')
})
it('restores the chosen mode on the next load, even after arriving by a link', () => {
  const saved = new Map<string, string>()
  vi.stubGlobal('localStorage', { getItem: (key: string) => saved.get(key) ?? null, setItem: (key: string, value: string) => saved.set(key, value) })
  window.history.replaceState({ idx: 3 }, '', '/?gallery=c&user=alice#/session/one')
  setGalleryMode('split')
  expect(saved.get('yagent_gallery_mode')).toBe('split')
  expect(location.search + location.hash).toBe('?user=alice#/session/one')
  expect(window.history.state).toEqual({ idx: 3 })
  expect(initialGalleryMode(location.search)).toBe('split')
})
it('still switches when the choice cannot be saved', () => {
  vi.stubGlobal('localStorage', { setItem: () => { throw new Error('quota') } })
  setGalleryMode('split')
  expect($galleryMode.get()).toBe('split')
})
