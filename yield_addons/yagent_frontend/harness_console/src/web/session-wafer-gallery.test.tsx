import { QueryClient,QueryClientProvider } from '@tanstack/react-query'
import { render,screen,cleanup,act,waitFor,fireEvent } from '@testing-library/react'
import { afterEach,expect,it,vi } from 'vitest'
import { GalleryBar } from './session-gallery'
import { SessionWaferGallery, SessionWaferListing } from './session-wafer-gallery'
import type { HermesGateway } from '@/api/client'
vi.mock('./wafer-map-gallery',async importOriginal=>({...await importOriginal<typeof import('./wafer-map-gallery')>(),WaferMapGallery:({children}:{children:React.ReactNode})=>children}))
afterEach(cleanup)
const rid='a'.repeat(32),href='/api/plugins/yield/artifacts/'+rid+'.01?session_id=parent'
const ref={artifact_id:rid+'.01',result_id:rid,session_id:'parent',href,title:'Published map',filename:'map.png',mime:'image/png',kind:'wafer-map',markdown:'![Published map]('+href+')'}
const result={result_id:rid,session_id:'parent',is_wafer_map:true,scope:{map_aggregate:{measurement_count:3,included_measurement_count:2}},status:'partial',summary:'Some wafers',tables:[{table_id:'cells',title:'Cells',complete:false,total_rows:2,missing_reason:'missing data'}],artifact_refs:[ref,{...ref,href:'file:///old/map.png'},{...ref,kind:'file'}]}
function setup(fetcher:typeof fetch) {
 const events:Record<string,(event:{session_id:string})=>void>={}
 const gateway={on:vi.fn((name:string,callback:(event:{session_id:string})=>void)=>{events[name]=callback;return ()=>{delete events[name]}})} as unknown as HermesGateway
 const client=new QueryClient({defaultOptions:{queries:{retry:false}}})
 const tree=(storedId:string)=><QueryClientProvider client={client}><SessionWaferListing storedId={storedId} runtimeId="short" gateway={gateway} fetcher={fetcher}/><GalleryBar storedId={storedId} fetcher={fetcher}/><SessionWaferGallery storedId={storedId} fetcher={fetcher}/></QueryClientProvider>
 return {events,tree}
}
it('lists by stored SID without tool messages, keeps ancestor ownership and partial status, refreshes on completion',async () => {
 const fetcher=vi.fn().mockImplementation(async ()=>Response.json({session_id:'descendant',results:[result]}))
 const {tree,events}=setup(fetcher);render(tree('descendant'))
 expect(await screen.findByRole('img')).toHaveProperty('src',new URL(href,location.href).href)
 expect(screen.getByLabelText('데이터 범위').textContent).toContain('포함된 측정 2건')
 expect(screen.getAllByRole('img')).toHaveLength(1);expect(screen.getByText('Some wafers · partial')).toBeTruthy()
 expect(fetcher.mock.calls[0][0]).toBe('/api/plugins/yield/sessions/descendant')
 await act(async ()=>events['tool.complete']({session_id:'short'}))
 await waitFor(()=>expect(fetcher).toHaveBeenCalledTimes(2))
 await act(async ()=>events['message.complete']({session_id:'short'}))
 await waitFor(()=>expect(fetcher).toHaveBeenCalledTimes(3))
})
it('shows every LOT PNG of a result, not only the first',async () => {
 const lots=['01','02','03','04'].map(n=>({...ref,artifact_id:rid+'.'+n,href:href.replace('.01?','.'+n+'?'),title:'LOT'+n}))
 const fetcher=vi.fn().mockImplementation(async ()=>Response.json({session_id:'parent',results:[{...result,artifact_refs:lots}]}))
 const {tree}=setup(fetcher);render(tree('parent'))
 expect((await screen.findAllByRole('img')).map(image=>image.getAttribute('src'))).toEqual(lots.map(lot=>lot.href))
 for(const lot of lots) expect(screen.getByRole('button',{name:lot.title+' 맵 확대'})).toBeTruthy()
})
it('aborts pending requests on session switch and never shows the old session data',async () => {
 const signals:AbortSignal[]=[]
 const fetcher=vi.fn().mockImplementation((_url:string,init:RequestInit)=>{signals.push(init.signal!);return new Promise(()=>{})})
 const {tree}=setup(fetcher),view=render(tree('old'))
 await waitFor(()=>expect(signals).toHaveLength(1));view.rerender(tree('new'))
 await waitFor(()=>expect(signals).toHaveLength(2));expect(signals[0].aborted).toBe(true)
 expect(screen.queryByRole('img')).toBeNull()
})


it.each([400,401,403,404])('shows a listing %s as an error, not as an empty gallery',async status => {
 const fetcher=vi.fn().mockResolvedValue(Response.json({detail:'not available'},{status}))
 const {tree}=setup(fetcher);render(tree('new'))
 expect((await screen.findByRole('alert')).textContent).toContain(`HTTP ${status}`)
 fireEvent.click(screen.getByRole('button',{name:'다시 시도'}))
 await waitFor(()=>expect(fetcher).toHaveBeenCalledTimes(2))
})
it('shows an empty session as no results without an alert',async () => {
 const fetcher=vi.fn().mockResolvedValue(Response.json({session_id:'new',results:[]}))
 const {tree}=setup(fetcher);render(tree('new'))
 await waitFor(()=>expect(fetcher).toHaveBeenCalledOnce())
 await act(async()=>{})
 expect(screen.queryByRole('alert')).toBeNull()
})
it.each([503,'network'])('offers retry for %s listing failures',async failure => {
 const fetcher=vi.fn().mockImplementation(async()=>{if(failure==='network')throw Error('offline');return Response.json({detail:'unavailable'},{status:503})})
 const {tree}=setup(fetcher);render(tree('new'))
 fireEvent.click(await screen.findByRole('button',{name:'다시 시도'}))
 await waitFor(()=>expect(fetcher).toHaveBeenCalledTimes(2))
})
