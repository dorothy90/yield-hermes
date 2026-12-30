import { afterEach, expect, it, vi } from 'vitest'
import { $galleryMode, initialGalleryMode, setGalleryMode } from './gallery-state'

afterEach(() => {
  setGalleryMode('drawer')
  vi.unstubAllGlobals()
  window.history.replaceState(null, '', '/')
})

it.each([
  ['a', 'drawer'], ['b', 'drawer'], ['c', 'drawer'], ['B', 'drawer'], ['split', 'drawer'], ['Compare', 'drawer'], ['drawer', 'drawer'],
  ['inline', 'inline'], ['Inline', 'inline'],
])('reads ?gallery=%s as %s over the saved mode', (value, mode) => {
  expect(initialGalleryMode('?gallery=' + value, () => mode === 'inline' ? 'drawer' : 'inline')).toBe(mode)
})
it.each(['', '?gallery=', '?gallery=z', '?gallery=constructor'])('falls back from "%s" to the saved mode, then to the drawer', search => {
  expect(initialGalleryMode(search, () => 'inline')).toBe('inline')
  for (const saved of ['split', 'compare', 'nonsense', null]) expect(initialGalleryMode(search, () => saved)).toBe('drawer')
})
it('uses the drawer when storage is missing or blocked', () => {
  expect(initialGalleryMode('', () => undefined)).toBe('drawer')
  expect(initialGalleryMode('', () => { throw new Error('blocked') })).toBe('drawer')
})
it('restores the chosen mode on the next load, even after arriving by a link', () => {
  const saved = new Map<string, string>()
  vi.stubGlobal('localStorage', { getItem: (key: string) => saved.get(key) ?? null, setItem: (key: string, value: string) => saved.set(key, value) })
  window.history.replaceState({ idx: 3 }, '', '/?gallery=c&user=alice#/session/one')
  setGalleryMode('inline')
  expect(saved.get('yagent_gallery_mode')).toBe('inline')
  expect(location.search + location.hash).toBe('?user=alice#/session/one')
  expect(window.history.state).toEqual({ idx: 3 })
  expect(initialGalleryMode(location.search)).toBe('inline')
})
it('still switches when the choice cannot be saved', () => {
  vi.stubGlobal('localStorage', { setItem: () => { throw new Error('quota') } })
  setGalleryMode('inline')
  expect($galleryMode.get()).toBe('inline')
})
