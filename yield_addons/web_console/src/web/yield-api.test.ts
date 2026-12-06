import { afterEach, expect, it, vi } from 'vitest'
import { artifactUrl, downloadArtifact, requestJson } from './yield-api'
afterEach(() => {vi.useRealTimers();vi.unstubAllGlobals()})
const base = new URL('https://employee.test/')
const href = '/api/plugins/yield/artifacts/' + 'a'.repeat(32) + '.01?session_id=stored'
it('accepts artifact URLs only on the same origin and keeps the owning stored SID', () => {
  expect(artifactUrl(href, base)?.searchParams.get('session_id')).toBe('stored')
  for (const path of ['file:///tmp/x', '//evil.test'+href, '/outputs/x', href+'&token=secret', '/api/plugins/yield/artifacts/../x?session_id=s']) {
    expect(artifactUrl(path, base)).toBeNull()
  }
})
it('downloads bytes with cookies and a server filename, and cleans up the blob URL', async () => {
  vi.useFakeTimers()
  const fetcher = vi.fn().mockResolvedValue(new Response('csv', {headers:{'Content-Disposition':"attachment; filename*=UTF-8''%EA%B2%B0%EA%B3%BC.csv"}}))
  const click=vi.fn(), remove=vi.fn(), append=vi.fn()
  const link={href:'',download:'',click,remove}
  vi.stubGlobal('document',{createElement:()=>link,body:{append}})
  const create=vi.spyOn(URL,'createObjectURL').mockReturnValue('blob:result')
  const revoke=vi.spyOn(URL,'revokeObjectURL').mockImplementation(()=>{})
  expect(await downloadArtifact({path:href,sessionId:'stored'},fetcher,base)).toEqual({saved:true})
  expect(String(fetcher.mock.calls[0][0])).toBe(href)
  expect(fetcher.mock.calls[0][1]).toMatchObject({method:'GET',credentials:'same-origin',redirect:'error'})
  expect(link.download).toBe('결과.csv'); expect(click).toHaveBeenCalledOnce()
  expect(remove).toHaveBeenCalledOnce();expect(revoke).not.toHaveBeenCalled()
  await vi.advanceTimersByTimeAsync(29_999);expect(revoke).not.toHaveBeenCalled()
  await vi.advanceTimersByTimeAsync(1);expect(revoke).toHaveBeenCalledWith('blob:result')
  create.mockRestore();revoke.mockRestore()
})
it('refuses foreign connections and mismatched session ids before fetching', async () => {
  const fetcher=vi.fn()
  await expect(downloadArtifact({path:href,sessionId:'runtime'},fetcher,base)).rejects.toThrow()
  await expect(downloadArtifact({path:href,sessionId:'stored',connectionId:'foreign'},fetcher,base)).rejects.toThrow()
  expect(fetcher).not.toHaveBeenCalled()
})
it('preserves status and both native/plugin error envelopes', async () => {
  for(const [status,body] of [[503,{detail:'catalog unavailable'}],[401,{error:'unauthenticated'}],[409,{detail:'plugin-owned'}]] as const) {
    await expect(requestJson(vi.fn().mockResolvedValue(Response.json(body,{status})), '/api/skills')).rejects.toMatchObject({status})
  }
})
