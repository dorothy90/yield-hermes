import { afterEach, expect, it, vi } from 'vitest'
import { matrixArtifactPath, serveMatrixPanel } from './matrix-panel-bridge'

afterEach(() => vi.unstubAllGlobals())

it('uses only the displayed artifact and its session for panel bytes', async () => {
  vi.stubGlobal('window', { location: new URL('http://localhost/') })
  const bytes = new Uint8Array([1, 2])
  const fetcher = vi.fn(async () => new Response(bytes))
  vi.stubGlobal('fetch', fetcher)
  const reply = { postMessage: vi.fn(), close: vi.fn() }
  const source = '/api/plugins/yield/artifacts/owned?session_id=mine'
  const requested = { type: 'yield-matrix-panel', offset: 17, length: 2, url: 'https://untrusted.example/elsewhere' }
  await serveMatrixPanel(source, requested, reply, new AbortController().signal)
  expect(fetcher.mock.calls[0]).toEqual(['/api/plugins/yield/artifacts/owned/matrix-panels?session_id=mine&offset=17&length=2',
    expect.objectContaining({ redirect: 'error', credentials: 'same-origin' })])
  expect(reply.postMessage).toHaveBeenCalledWith({ bytes: expect.any(ArrayBuffer) }, [expect.any(ArrayBuffer)])
  expect(matrixArtifactPath('//external.example/api/plugins/yield/artifacts/a?session_id=mine')).toBeNull()
  expect(matrixArtifactPath('/api/plugins/yield/artifacts/x/other?session_id=mine')).toBeNull()
  expect(matrixArtifactPath('/api/plugins/yield/artifacts/a')).toBeNull()
  await serveMatrixPanel(source, { type: 'yield-matrix-panel', offset: -1, length: 10 }, reply, new AbortController().signal)
  expect(fetcher).toHaveBeenCalledTimes(1)
})

it.each([{offset:0,length:0},{offset:0,length:1048577},{offset:1.5,length:1},{offset:Number.MAX_SAFE_INTEGER+1,length:1}])('rejects invalid range %j and closes the port',async range => {
 vi.stubGlobal('window',{location:new URL('https://employee.test/')})
 const fetcher=vi.fn();vi.stubGlobal('fetch',fetcher)
 const reply={postMessage:vi.fn(),close:vi.fn()}
 await serveMatrixPanel('/api/plugins/yield/artifacts/a.01?session_id=s',{type:'yield-matrix-panel',...range},reply,new AbortController().signal)
 expect(reply.postMessage).toHaveBeenCalledWith({error:true});expect(reply.close).toHaveBeenCalledOnce();expect(fetcher).not.toHaveBeenCalled()
})
it('canonicalizes aliases and rejects truncated bytes with port cleanup',async () => {
 vi.stubGlobal('window',{location:new URL('https://employee.test/')})
 expect(matrixArtifactPath('/harness/artifacts/a.01?session_id=s')).toBe('/api/plugins/yield/artifacts/a.01?session_id=s')
 vi.stubGlobal('fetch',vi.fn().mockResolvedValue(new Response(new Uint8Array([1]))))
 const reply={postMessage:vi.fn(),close:vi.fn()}
 await serveMatrixPanel('/harness/artifacts/a.01?session_id=s',{type:'yield-matrix-panel',offset:0,length:2},reply,new AbortController().signal)
 expect(reply.postMessage).toHaveBeenCalledWith({error:true});expect(reply.close).toHaveBeenCalledOnce()
})


it('uses the injected matrix fetcher instead of the global transport',async()=>{
 vi.stubGlobal('window',{location:new URL('https://employee.test/')})
 const globalFetch=vi.fn();vi.stubGlobal('fetch',globalFetch)
 const fetcher=vi.fn().mockResolvedValue(new Response(new Uint8Array([1])))
 const reply={postMessage:vi.fn(),close:vi.fn()}
 await serveMatrixPanel('/api/plugins/yield/artifacts/a.01?session_id=s',{type:'yield-matrix-panel',offset:0,length:1},reply,new AbortController().signal,fetcher)
 expect(fetcher).toHaveBeenCalledOnce();expect(globalFetch).not.toHaveBeenCalled()
 expect(reply.close).toHaveBeenCalledOnce()
})
