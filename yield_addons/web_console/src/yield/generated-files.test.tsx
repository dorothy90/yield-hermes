import { cleanup,render,screen,fireEvent,waitFor } from '@testing-library/react'
import { MarkdownTextContent } from '@/components/assistant-ui/markdown-text'
import { renderMediaTags } from '@/lib/chat-messages/parts'
import { toChatMessages } from '@/lib/chat-messages/hydration'
import { WebPresentationProvider } from '../web/presentation'
import { afterEach, expect, it, vi } from 'vitest'
import { getWebDesktopBridge } from '@/platform-bridge'
import { WebHostAdapter } from '../platform/web-host'
afterEach(() => {cleanup();vi.restoreAllMocks();vi.unstubAllGlobals()})
it('rejects a legacy output path before starting any download or ticket request', async () => {
 const fetcher=vi.fn(),host=new WebHostAdapter({fetch:fetcher}),release=host.installDesktopBridge()
 try {
  await expect(getWebDesktopBridge()!.saveGatewayFile!({path:'/outputs/run/result/report.xlsx',sessionId:'s'})).rejects.toThrow('Invalid artifact')
  expect(fetcher).not.toHaveBeenCalled()
 } finally {release()}
})
it.each(['결과 (1) "100%".csv','웨이퍼 맵.xlsx','발표.pptx','문서.docx','chart.png','chart.svg','video.mp4','report.html','custom.unknown','README','README restored'])('downloads %s from live and restored owned refs with GET only', async filename => {
 const path='/api/plugins/yield/artifacts/'+'a'.repeat(32)+'.01?session_id=stored'
 const fetcher=vi.fn().mockImplementation(async () => new Response('bytes',{headers:{'Content-Disposition':"attachment; filename*=UTF-8''"+encodeURIComponent(filename)}}))
 vi.stubGlobal('fetch',fetcher)
 const host=new WebHostAdapter({fetch:fetcher}),release=host.installDesktopBridge()
 const create=vi.spyOn(URL,'createObjectURL').mockReturnValue('blob:artifact')
 const revoke=vi.spyOn(URL,'revokeObjectURL').mockImplementation(()=>{})
 const click=vi.spyOn(HTMLAnchorElement.prototype,'click').mockImplementation(function(this:HTMLAnchorElement) {expect(this.download).toBe(filename)})
 try {
  for(const restored of [false,true]) {
   const answer='MEDIA:'+path
   const part=toChatMessages([{role:'assistant',content:answer}])[0].parts[0]
   const text=restored && part.type==='text' ? part.text : renderMediaTags(answer)
   const view=render(<WebPresentationProvider><MarkdownTextContent isRunning={false} text={text}/></WebPresentationProvider>)
   fireEvent.click(screen.getByRole('button',{name:/다운로드/}))
   await waitFor(()=>expect(click).toHaveBeenCalledTimes(restored ? 2 : 1))
   view.unmount()
  }
  expect(click).toHaveBeenCalledTimes(2);expect(create).toHaveBeenCalledTimes(2);expect(revoke).not.toHaveBeenCalled()
  expect(fetcher.mock.calls).toEqual(Array.from({length:2},()=>[path,{method:'GET',credentials:'same-origin',redirect:'error'}]))
 } finally {release()}
})
