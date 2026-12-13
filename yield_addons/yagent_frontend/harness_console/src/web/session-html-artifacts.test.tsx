import { QueryClient,QueryClientProvider } from '@tanstack/react-query'
import { act,cleanup,fireEvent,render,screen,waitFor,within } from '@testing-library/react'
import { afterEach,expect,it,vi } from 'vitest'
import { ThreadRuntime } from '@/components/assistant-ui/test-utils'
import { MarkdownTextContent } from '@/components/assistant-ui/markdown-text'
import type { HermesGateway } from '@/api/client'
import { ArtifactPresentationProvider } from './artifact-presentation'
import { WebPresentationProvider } from './presentation'
import { SessionWaferGallery } from './session-wafer-gallery'
import type { ArtifactRef,ResultSummary } from './yield-api'

const sid='20261206_153127_d1dc95'
const binId='3fe12409609444b6af63c86db977561d',matrixId='b3f40471765e49db969c72e98374cc3f'
function result(rid:string,kind:'wafer-map'|'matrix',title:string):ResultSummary {
 const ref=(n:string,mime:string,refKind:ArtifactRef['kind']):ArtifactRef=>({
  artifact_id:rid+'.'+n,result_id:rid,session_id:sid,title,filename:n+(mime==='text/html' ? '.html' : '.png'),
  mime,kind:refKind,href:'/api/plugins/yield/artifacts/'+rid+'.'+n+'?session_id='+sid,markdown:'',
 })
 return {result_id:rid,session_id:sid,run_id:'run',tool_name:'load_wafer_maps',status:'success',summary:title,
  scope:{},source_result_ids:[],tables:[],is_wafer_map:true,artifact_refs:[ref('01','image/png','wafer-map'),ref('02','text/html',kind)]}
}
const bin=result(binId,'wafer-map','Bin map'),matrix=result(matrixId,'matrix','Inline matrix')
const gateway={on:()=>()=>{}} as unknown as HermesGateway
afterEach(()=>{cleanup();vi.restoreAllMocks();vi.unstubAllGlobals()})
function setup(results=[bin,matrix],inline=false) {
 const fetcher=vi.fn().mockImplementation(async (path:string,init?:RequestInit)=>{
  if(path.includes('/matrix-panels?'))return new Response(new Uint8Array([1,2]))
  if(init?.method==='HEAD')return new Response(null,{headers:{'Content-Type':'text/html'}})
  if(path.includes('/results/'))return Response.json(results.find(r=>path.includes(r.result_id)))
  return Response.json({session_id:sid,results})
 })
 const client=new QueryClient({defaultOptions:{queries:{retry:false}}})
 const view=render(<QueryClientProvider client={client}><ArtifactPresentationProvider fetcher={fetcher}><WebPresentationProvider>
  <ThreadRuntime messages={[]}>
   {inline && <MarkdownTextContent isRunning={false} text={'![Inline matrix]('+matrix.artifact_refs[0].href+')'}/>}
   <SessionWaferGallery storedId={sid} runtimeId="runtime" gateway={gateway} fetcher={fetcher}/>
  </ThreadRuntime>
 </WebPresentationProvider></ArtifactPresentationProvider></QueryClientProvider>)
 return {...view,fetcher}
}
it('opens bin-map and matrix HTML one click away, replacing the PNG without duplicate visuals',async()=>{
 const {container,fetcher}=setup()
 await waitFor(()=>expect(container.querySelectorAll('img')).toHaveLength(2))
 expect(container.querySelectorAll('iframe')).toHaveLength(0)
 const binOpen=screen.getByRole('button',{name:'맵 열기: Bin map'})
 const matrixOpen=screen.getByRole('button',{name:'매트릭스 열기: Inline matrix'})
 fireEvent.click(binOpen)
 const binFrame=screen.getByTitle('Bin map') as HTMLIFrameElement
 expect(binFrame.getAttribute('src')).toBe(bin.artifact_refs[1].href)
 expect(binFrame.getAttribute('sandbox')).toBe('allow-scripts')
 expect(document.getElementById('yield-result-'+binId)?.querySelector('img,canvas')).toBeNull()
 fireEvent.click(matrixOpen)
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
it('offers every owned HTML ref and keeps only the selected frame mounted',async()=>{
 const extra={...matrix.artifact_refs[1],artifact_id:matrixId+'.07',href:matrix.artifact_refs[1].href.replace('.02?', '.07?'),kind:'wafer-map' as const,title:'Alternate map'}
 const {container}=setup([{...matrix,artifact_refs:[...matrix.artifact_refs,extra]}])
 fireEvent.click(await screen.findByRole('button',{name:'매트릭스 열기: Inline matrix'}))
 fireEvent.click(screen.getByRole('button',{name:'맵 열기: Alternate map'}))
 expect(container.querySelectorAll('iframe')).toHaveLength(1)
 expect(screen.getByTitle('Alternate map').getAttribute('src')).toBe(extra.href)
 expect(container.querySelector('img,canvas')).toBeNull()
})
it('attaches the existing matrix bridge to the opened frame and rejects other senders',async()=>{
 const {fetcher}=setup([matrix])
 fireEvent.click(await screen.findByRole('button',{name:'매트릭스 열기: Inline matrix'}))
 const frame=screen.getByTitle('Inline matrix') as HTMLIFrameElement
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
 setup([matrix],true)
 const button=await screen.findByRole('button',{name:'Inline matrix · 갤러리에서 보기'})
 expect(button.parentElement!.querySelector('img')!.getAttribute('alt')).toBe('Inline matrix')
 const card=document.getElementById('yield-result-'+matrixId)!
 const scroll=vi.fn()
 Object.defineProperty(card,'scrollIntoView',{configurable:true,value:scroll})
 button.focus()
 fireEvent.click(button)
 expect(scroll).toHaveBeenCalledWith(expect.objectContaining({block:'start'}))
 expect(document.activeElement).toBe(card)
 expect(card.tabIndex).toBe(-1)
 expect(within(card).getByRole('button',{name:'매트릭스 열기: Inline matrix'})).toBeTruthy()
})
