import { QueryClient,QueryClientProvider } from '@tanstack/react-query'
import { render, screen, cleanup, fireEvent, within } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { WaferMapGallery, WaferPngTiles } from './wafer-map-gallery'
import type { ArtifactRef } from './yield-api'
beforeEach(() => {
 // jsdom has no modal dialogs.
 HTMLDialogElement.prototype.showModal=function() {this.open=true}
 HTMLDialogElement.prototype.close=function() {this.open=false}
})
afterEach(() => {cleanup();vi.unstubAllGlobals()})
const rid='a'.repeat(32)
const lot=(n:number):ArtifactRef => ({artifact_id:`${rid}.0${n}`,result_id:rid,session_id:'s',title:`LOT${n} wafer bin maps`,filename:`${n}.png`,
 mime:'image/png',kind:'wafer-map',href:`/api/plugins/yield/artifacts/${rid}.0${n}?session_id=s`,markdown:''})

it('falls back to the published PNG tiles when reconstruction is unavailable',async () => {
 vi.stubGlobal('fetch',vi.fn().mockResolvedValue(Response.json({detail:'missing'},{status:404})))
 render(<QueryClientProvider client={new QueryClient()}><WaferMapGallery src={lot(1).href} title="Map"><WaferPngTiles refs={[lot(1)]}/></WaferMapGallery></QueryClientProvider>)
 expect(await screen.findByRole('button',{name:'LOT1 wafer bin maps 맵 확대'})).toBeTruthy()
})
it.each([1,4])('shows %i LOT PNGs as tiles that enlarge their own original and give focus back',count => {
 const refs=Array.from({length:count},(_,i) => lot(i+1)),last=refs.at(-1)!
 render(<WaferPngTiles refs={refs}/>)
 expect(screen.getAllByRole('button').map(tile => tile.getAttribute('aria-label'))).toEqual(refs.map(ref => ref.title+' 맵 확대'))
 expect(screen.getAllByRole('img').map(image => image.getAttribute('src'))).toEqual(refs.map(ref => ref.href))
 const tile=screen.getByRole('button',{name:last.title+' 맵 확대'})
 fireEvent.click(tile)
 const dialog=screen.getByRole('dialog',{name:last.title+' 맵 확대'})
 expect(within(dialog).getByRole('img').getAttribute('src')).toBe(last.href)
 fireEvent.click(within(dialog).getByRole('button',{name:'닫기'}))
 expect(screen.queryByRole('dialog')).toBeNull()
 expect(document.activeElement).toBe(tile)
})
