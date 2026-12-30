import { QueryClient,QueryClientProvider } from '@tanstack/react-query'
import { act,cleanup,fireEvent,render,screen,waitFor,within } from '@testing-library/react'
import { afterEach,expect,it,vi } from 'vitest'
import { ThreadRuntime } from '@/components/assistant-ui/test-utils'
import { MarkdownTextContent } from '@/components/assistant-ui/markdown-text'
import type { HermesGateway } from '@/api/client'
import { ArtifactPresentationProvider } from './artifact-presentation'
import { WebPresentationProvider } from './presentation'
import { SessionWaferGallery, SessionWaferListing } from './session-wafer-gallery'
import type { ArtifactRef,ResultSummary } from './yield-api'

const sid='20261206_153127_d1dc95'
const binId='3fe12409609444b6af63c86db977561d',matrixId='b3f40471765e49db969c72e98374cc3f'
function result(rid:string,kind:'wafer-map'|'matrix',title:string):ResultSummary {
 const ref=(n:string,mime:string,refKind:ArtifactRef['kind']):ArtifactRef=>({
  artifact_id:rid+'.'+n,result_id:rid,session_id:sid,title,filename:n+(mime==='text/html' ? '.html' : '.png'),
  mime,kind:refKind,href:'/api/plugins/yield/artifacts/'+rid+'.'+n+'?session_id='+sid,markdown:'',
 })
 return {result_id:rid,session_id:sid,run_id:'run',tool_name:'load_wafer_maps',status:'success',summary:title+' 요약',
  scope:{},source_result_ids:[],tables:[],is_wafer_map:true,artifact_refs:[ref('01','image/png','wafer-map'),ref('02','text/html',kind)]}
}
const bin=result(binId,'wafer-map','Bin map'),matrix=result(matrixId,'matrix','Inline matrix')
afterEach(()=>{cleanup();vi.restoreAllMocks();vi.unstubAllGlobals()})
function setup(results=[bin,matrix],answer='') {
 let refresh=()=>{}
 const gateway={on:(_name:string,callback:(event:{session_id:string})=>void)=>{refresh=()=>callback({session_id:sid});return ()=>{}}} as unknown as HermesGateway
 const fetcher=vi.fn().mockImplementation(async (path:string,init?:RequestInit)=>{
  if(path.includes('/matrix-panels?'))return new Response(new Uint8Array([1,2]))
  if(init?.method==='HEAD')return new Response(null,{headers:{'Content-Type':'text/html'}})
  if(path.includes('/results/'))return Response.json(results.find(r=>path.includes(r.result_id)))
  return Response.json({session_id:sid,results})
 })
 const client=new QueryClient({defaultOptions:{queries:{retry:false}}})
 const view=render(<QueryClientProvider client={client}><ArtifactPresentationProvider fetcher={fetcher}><WebPresentationProvider>
  <ThreadRuntime messages={[]}>
   {answer && <MarkdownTextContent isRunning={false} text={answer}/>}
   <SessionWaferListing storedId={sid} runtimeId="runtime" gateway={gateway} fetcher={fetcher}/>
   <SessionWaferGallery storedId={sid} fetcher={fetcher}/>
  </ThreadRuntime>
 </WebPresentationProvider></ArtifactPresentationProvider></QueryClientProvider>)
 return {...view,fetcher,refresh:()=>refresh()}
}
it('opens a matrix by default and bin-map HTML one click away, replacing the PNG without duplicate visuals',async()=>{
 const {container,fetcher}=setup()
 await waitFor(()=>expect(container.querySelectorAll('img')).toHaveLength(1))
 expect(container.querySelectorAll('iframe')).toHaveLength(1)
 const binOpen=screen.getByRole('button',{name:'맵 열기'})
 const matrixOpen=screen.getByRole('button',{name:'매트릭스 열기'})
 expect(binOpen.getAttribute('aria-pressed')).toBe('false')
 fireEvent.click(binOpen)
 const binFrame=screen.getByTitle('Bin map') as HTMLIFrameElement
 expect(binFrame.getAttribute('src')).toBe(bin.artifact_refs[1].href)
 expect(binFrame.getAttribute('sandbox')).toBe('allow-scripts')
 expect(document.getElementById('yield-result-'+binId)?.querySelector('img,canvas')).toBeNull()
 const matrixFrame=screen.getByTitle('Inline matrix') as HTMLIFrameElement
 expect(matrixFrame.getAttribute('src')).toBe(matrix.artifact_refs[1].href)
 expect(matrixFrame.getAttribute('sandbox')).toBe('allow-scripts')
 expect(container.querySelectorAll('iframe')).toHaveLength(2)
 expect(container.querySelector('img,canvas')).toBeNull()
 expect(matrixOpen.getAttribute('aria-pressed')).toBe('true')
 expect(fetcher.mock.calls.some(([path])=>path.includes('matrix-panels'))).toBe(false)
 const card=document.getElementById('yield-result-'+matrixId)!
 fireEvent.click(within(card).getByRole('button',{name:'미리보기로 돌아가기'}))
 await waitFor(()=>expect(card.querySelectorAll('img')).toHaveLength(1))
 expect(card.querySelector('iframe')).toBeNull()
})
it('stays on the preview the user went back to when the listing refreshes',async()=>{
 const {container,fetcher,refresh}=setup([matrix])
 fireEvent.click(await screen.findByRole('button',{name:'미리보기로 돌아가기'}))
 const listings=()=>fetcher.mock.calls.filter(([path])=>path.includes('/sessions/')).length
 const before=listings()
 await act(async()=>refresh())
 await waitFor(()=>expect(listings()).toBe(before+1))
 expect(container.querySelector('iframe')).toBeNull()
 expect(container.querySelectorAll('img')).toHaveLength(1)
})
it('shows only the BIN maps of a report in the gallery, and only its tables and plots in chat',async()=>{
 const ref=(n:string,title:string,kind:ArtifactRef['kind'],mime='text/html')=>({...bin.artifact_refs[1],artifact_id:binId+'.'+n,
  href:bin.artifact_refs[1].href.replace('.02?','.'+n+'?'),title,filename:title,kind,mime})
 const [table,plot,map]=[ref('01','주별 수율','html'),ref('02','산점도','html'),ref('03','BIN CUMMAP','wafer-map')]
 const report={...bin,tool_name:'render_yield_table',artifact_refs:[table,plot,map,ref('04','수율 CSV','file','text/csv')]}
 const {container}=setup([report],[table,plot,map].map(ref=>`[${ref.title}](${ref.href})`).join('\n\n'))
 const gallery=await screen.findByRole('region',{name:'세션 웨이퍼 맵'})
 expect((await within(gallery).findByTitle('BIN CUMMAP')).getAttribute('src')).toBe(map.href)
 expect([...gallery.querySelectorAll('.web-wafer-menu li')].map(item=>item.textContent)).toEqual(['BIN CUMMAP'])
 expect(await screen.findByRole('button',{name:'BIN CUMMAP · 갤러리에서 보기'})).toBeTruthy()
 await waitFor(()=>expect([...container.querySelectorAll('iframe')].filter(frame=>!gallery.contains(frame)).map(frame=>frame.title)).toEqual(['주별 수율','산점도']))
 expect(gallery.querySelectorAll('iframe')).toHaveLength(1)
})
it('leaves an execute_code image in chat as a file, outside the gallery and the results API',async()=>{
 const {container,fetcher}=setup([],'![chart](/outputs/run/chart.png)')
 expect(await screen.findByText('chart.png')).toBeTruthy()
 await waitFor(()=>expect(fetcher).toHaveBeenCalled())
 await act(async()=>{})
 expect(screen.queryByRole('button',{name:/갤러리에서 보기/})).toBeNull()
 expect(fetcher.mock.calls.some(([path])=>path.includes('/results/'))).toBe(false)
 expect(container.querySelector('.web-session-maps')!.childElementCount).toBe(0)
})
it('draws a published execute_code image once in chat and leaves it out of the gallery',async()=>{
 const ref={...bin.artifact_refs[0],title:'chart.jpg',filename:'01_chart.jpg',mime:'image/jpeg',kind:'file' as const}
 const image:ResultSummary={...bin,tool_name:'execute_code',is_wafer_map:false,artifact_refs:[ref]}
 const {container}=setup([image],`요약\n\n![chart.jpg](${ref.href})`)
 await waitFor(()=>expect([...container.querySelectorAll('img')].map(img=>img.getAttribute('src'))).toEqual([ref.href]))
 expect(screen.queryByRole('button',{name:/갤러리에서 보기/})).toBeNull()
 expect(container.querySelector('.web-session-maps')!.childElementCount).toBe(0)
})
it('offers every owned HTML ref and keeps only the selected frame mounted',async()=>{
 const extra={...matrix.artifact_refs[1],artifact_id:matrixId+'.07',href:matrix.artifact_refs[1].href.replace('.02?', '.07?'),kind:'wafer-map' as const,title:'Alternate map'}
 const {container}=setup([{...matrix,artifact_refs:[...matrix.artifact_refs,extra]}])
 fireEvent.click(await screen.findByRole('button',{name:'맵 열기'}))
 expect(container.querySelectorAll('iframe')).toHaveLength(1)
 expect(screen.getByTitle('Alternate map').getAttribute('src')).toBe(extra.href)
 expect(container.querySelector('img,canvas')).toBeNull()
})
it('attaches the existing matrix bridge to the opened frame and rejects other senders',async()=>{
 const {fetcher}=setup([matrix])
 const frame=await screen.findByTitle('Inline matrix') as HTMLIFrameElement
 const port={postMessage:vi.fn(),close:vi.fn()} as unknown as MessagePort
 const data={type:'yield-matrix-panel',offset:0,length:2,url:'ignored'}
 await act(async()=>window.dispatchEvent(new MessageEvent('message',{source:window,data,ports:[port]})))
 expect(fetcher.mock.calls.some(([path])=>path.includes('matrix-panels'))).toBe(false)
 await act(async()=>window.dispatchEvent(new MessageEvent('message',{source:frame.contentWindow,data,ports:[port]})))
 expect(fetcher).toHaveBeenCalledWith('/api/plugins/yield/artifacts/'+matrixId+'.02/matrix-panels?session_id='+sid+'&offset=0&length=2',expect.objectContaining({credentials:'same-origin',redirect:'error'}))
 expect(port.postMessage).toHaveBeenCalledWith({bytes:expect.any(ArrayBuffer)},[expect.any(ArrayBuffer)])
 expect(port.close).toHaveBeenCalledOnce()
})
it('scrolls and focuses the result card from the inline gallery control',async()=>{
 const {container}=setup([matrix],'![Inline matrix]('+matrix.artifact_refs[0].href+')')
 const button=await screen.findByRole('button',{name:'Inline matrix · 갤러리에서 보기'})
 expect(container.querySelector('img')).toBeNull()
 const card=document.getElementById('yield-result-'+matrixId)!
 const scroll=vi.fn()
 Object.defineProperty(card,'scrollIntoView',{configurable:true,value:scroll})
 button.focus()
 fireEvent.click(button)
 expect(scroll).toHaveBeenCalledWith(expect.objectContaining({block:'start'}))
 expect(document.activeElement).toBe(card)
 expect(card.tabIndex).toBe(-1)
 expect(within(card).getByRole('button',{name:'매트릭스 열기'})).toBeTruthy()
})
