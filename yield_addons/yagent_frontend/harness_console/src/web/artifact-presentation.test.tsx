import { ThreadRuntime } from '@/components/assistant-ui/test-utils'
import { QueryClient,QueryClientProvider } from '@tanstack/react-query'
import { act,cleanup,fireEvent,render,screen,waitFor,within } from '@testing-library/react'
import { afterEach,beforeEach,expect,it,vi } from 'vitest'
import { MarkdownTextContent } from '@/components/assistant-ui/markdown-text'
import { renderMediaTags } from '@/lib/chat-messages/parts'
import type { HermesGateway } from '@/api/client'
import { ArtifactPresentationProvider,summaryKey } from './artifact-presentation'
import { SessionWaferGallery, SessionWaferListing } from './session-wafer-gallery'
import { WebPresentationProvider } from './presentation'
import { employeeKey } from './yield-api'

const rid='a'.repeat(32),sid='parent'
const href=(n:string)=>'/api/plugins/yield/artifacts/'+rid+'.'+n+'?session_id='+sid
const png={artifact_id:rid+'.01',result_id:rid,session_id:sid,title:'Map PNG',filename:'map.png',mime:'image/png',kind:'wafer-map',href:href('01'),markdown:''}
const html={...png,artifact_id:rid+'.02',title:'Map HTML',filename:'map.html',mime:'text/html',href:href('02')}
const result={result_id:rid,session_id:sid,run_id:'run',tool_name:'load_wafer_maps',status:'partial',summary:'Partial map',scope:{map_aggregate:{measurement_count:3,included_measurement_count:2,missing_group_measurements:1}},source_result_ids:[],is_wafer_map:true,artifact_refs:[png,html],tables:[{table_id:'wafer_map_groups',complete:true},{table_id:'wafer_map_cells',complete:true}]}
beforeEach(()=>vi.spyOn(HTMLCanvasElement.prototype,'getContext').mockReturnValue(null))
afterEach(()=>{cleanup();vi.restoreAllMocks();vi.unstubAllGlobals()})
const gateway={on:()=>()=>{}} as unknown as HermesGateway
function wrapper(fetcher:typeof fetch,children:React.ReactNode,client=new QueryClient({defaultOptions:{queries:{retry:false}}})) {
 return <QueryClientProvider client={client}><ArtifactPresentationProvider fetcher={fetcher}><WebPresentationProvider><ThreadRuntime messages={[]}>{children}</ThreadRuntime></WebPresentationProvider></ArtifactPresentationProvider></QueryClientProvider>
}
it('leaves map PNG and HTML in chat as gallery jumps only, and renders one result canvas across PNG, HTML, inline chat and repeated listing, using only the injected fetcher',async()=>{
 const globalFetch=vi.fn().mockRejectedValue(Error('global fetch forbidden'));vi.stubGlobal('fetch',globalFetch)
 const fetcher=vi.fn().mockImplementation(async(path:string,init?:RequestInit)=>{
  if(init?.method==='HEAD') return new Response(null,{headers:{'Content-Type':'text/html'}})
  if(path.includes('/sessions/')) return Response.json({session_id:'child',results:[result,result]})
  const table=new URL(path,location.href).searchParams.get('table_id')
  if(!table)return Response.json(result)
  return Response.json({result_id:rid,table_id:table,complete:true,total_rows:1,offset:0,rows:table==='wafer_map_groups' ? [{group_id:'g',wafer_count:1,fail_rate:0}] : [{group_id:'g',row:0,col:0,fail_rate:0}]})
 })
 const client=new QueryClient({defaultOptions:{queries:{retry:false}}})
 const tree=wrapper(fetcher,<><div data-testid="inline"><MarkdownTextContent isRunning={false} text={'![Map PNG]('+href('01')+')\n\n[Map HTML]('+href('02')+')'}/></div><SessionWaferListing storedId="child" runtimeId="runtime" gateway={gateway} fetcher={fetcher}/><SessionWaferGallery storedId="child" fetcher={fetcher}/></>,client)
 const view=render(tree)
 await waitFor(()=>expect(view.container.querySelectorAll('canvas')).toHaveLength(1))
 const inline=screen.getByTestId('inline')
 expect(await within(inline).findByRole('button',{name:'Map PNG · 갤러리에서 보기'})).toBeTruthy()
 expect(inline.querySelector('img,iframe,canvas')).toBeNull()
 expect(within(inline).getByRole('button',{name:'Map HTML · 갤러리에서 보기'})).toBeTruthy()
 expect(within(inline).queryByText(/Partial map/)).toBeNull()
 expect(within(inline).queryByLabelText('데이터 범위')).toBeNull()
 expect(screen.getAllByText('Partial map · partial')).toHaveLength(1)
 const gallery=view.container.querySelector<HTMLElement>('.web-session-maps')!
 expect(within(gallery).getByText('Partial map · partial')).toBeTruthy()
 expect(within(gallery).getByLabelText('데이터 범위').textContent).toContain('그룹 누락 1건')
 expect([...gallery.querySelectorAll('.web-wafer-menu li')].map(item=>item.textContent)).toEqual(['map.png','map.html'])
 expect(fetcher.mock.calls.filter(([path])=>path.includes('table_id='))).toHaveLength(2)
 expect(client.getQueryData([employeeKey(),sid,rid])).toBeTruthy()
 expect(globalFetch).not.toHaveBeenCalled()
 view.unmount();render(tree)
 await waitFor(()=>expect(document.querySelectorAll('canvas')).toHaveLength(1))
 expect(fetcher.mock.calls.filter(([path])=>path.includes('table_id='))).toHaveLength(2)
})
it('draws the same PNG once, in the gallery, when a result has no canvas data',async()=>{
 const lots={...result,artifact_refs:[png],tables:[]}
 const fetcher=vi.fn().mockImplementation(async(path:string)=>Response.json(path.includes('/sessions/') ? {session_id:sid,results:[lots]} : lots))
 const view=render(wrapper(fetcher,<><MarkdownTextContent isRunning={false} text={'![Map PNG]('+href('01')+')'}/><SessionWaferListing storedId={sid} runtimeId="runtime" gateway={gateway} fetcher={fetcher}/><SessionWaferGallery storedId={sid} fetcher={fetcher}/></>))
 expect(await screen.findByRole('button',{name:'Map PNG · 갤러리에서 보기'})).toBeTruthy()
 const image=await screen.findByRole('img')
 expect(image.getAttribute('src')).toBe(href('01'))
 expect(view.container.querySelector('.web-session-maps')!.contains(image)).toBe(true)
})
it('holds an artifact image until its summary answers, and shows it when there is none',async()=>{
 let resolve!:(value:Response)=>void
 const fetcher=vi.fn().mockImplementation(()=>new Promise<Response>(done=>{resolve=done}))
 const view=render(wrapper(fetcher,<MarkdownTextContent isRunning={false} text={'![Map PNG]('+href('01')+')'}/>))
 await waitFor(()=>expect(fetcher).toHaveBeenCalledOnce())
 expect(view.container.querySelector('img')).toBeNull()
 await act(async()=>resolve(Response.json({detail:'missing'},{status:404})))
 await waitFor(()=>expect(view.container.querySelector('img')?.getAttribute('src')).toBe(href('01')))
 expect(screen.queryByRole('button',{name:/갤러리에서 보기/})).toBeNull()
})
it.each([
 ['a map its original','wafer-map',href('02')],
 ['a matrix its viewer page','matrix','/?'+new URLSearchParams({matrix_viewer:href('02')})],
] as const)('opens %s in a new tab when the gallery card is missing',async(_name,kind,target)=>{
 const open=vi.spyOn(window,'open').mockReturnValue(null)
 const fetcher=vi.fn().mockImplementation(async()=>Response.json({...result,artifact_refs:[{...html,kind}]}))
 render(wrapper(fetcher,<MarkdownTextContent isRunning={false} text={'[Map HTML]('+href('02')+')'}/>))
 fireEvent.click(await screen.findByRole('button',{name:'Map HTML · 갤러리에서 보기'}))
 expect(open).toHaveBeenCalledWith(target,'_blank','noopener')
})
it('does not delay ordinary HTML behind a metadata request and classifies only its own summary',async()=>{
 let resolve!:(value:Response)=>void
 const fetcher=vi.fn().mockImplementation(async(_path:string,init?:RequestInit)=>init?.method==='HEAD' ? new Response(null,{headers:{'Content-Type':'text/html'}}) : new Promise<Response>(done=>{resolve=done}))
 const view=render(wrapper(fetcher,<MarkdownTextContent isRunning={false} text={'[Report]('+href('02')+')'}/>))
 expect(await screen.findByTitle('Report')).toBeTruthy()
 await act(async()=>resolve(Response.json({...result,artifact_refs:[{...html,kind:'html'}]})))
 expect(view.container.querySelectorAll('iframe')).toHaveLength(1)
 expect(view.container.querySelector('canvas')).toBeNull()
 expect(fetcher.mock.calls.some(([path])=>path.includes('table_id='))).toBe(false)
})
it('routes artifact MEDIA to the real download card using the injected fetcher',async()=>{
 const fetcher=vi.fn().mockResolvedValue(new Response('bytes'))
 const globalFetch=vi.fn();vi.stubGlobal('fetch',globalFetch)
 vi.spyOn(URL,'createObjectURL').mockReturnValue('blob:artifact')
 const timer=vi.spyOn(globalThis,'setTimeout')
 const click=vi.spyOn(HTMLAnchorElement.prototype,'click').mockImplementation(()=>{})
 render(wrapper(fetcher,<MarkdownTextContent isRunning={false} text={renderMediaTags('MEDIA:'+href('01'))}/>))
 fireEvent.click(screen.getByRole('button',{name:/다운로드/}))
 await waitFor(()=>expect(click).toHaveBeenCalledOnce())
 expect(fetcher).toHaveBeenCalledWith(href('01'),{method:'GET',credentials:'same-origin',redirect:'error'})
 expect(timer).toHaveBeenCalledWith(expect.any(Function),30_000)
 expect(globalFetch).not.toHaveBeenCalled()
})
