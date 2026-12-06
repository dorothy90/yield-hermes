import { afterEach, describe, expect, it, vi } from 'vitest'

import { isHtmlHarnessArtifact } from './media'

describe('isHtmlHarnessArtifact', () => {
  afterEach(() => vi.unstubAllGlobals())

  it('probes same-origin HTML artifacts', async () => {
    const fetch = vi.fn().mockResolvedValue(
      new Response(null, { headers: { 'Content-Type': 'text/html; charset=utf-8' } })
    )
    vi.stubGlobal('fetch', fetch)

    const href = '/api/plugins/yield/artifacts/opaque-id?session_id=session%201'
    await expect(isHtmlHarnessArtifact(href)).resolves.toBe(true)
    expect(fetch).toHaveBeenCalledWith(href, expect.objectContaining({method:'HEAD',redirect:'error'}))
  })

  it('rejects non-HTML, external, redirected, and failed probes', async () => {
    const fetch = vi
      .fn()
      .mockResolvedValueOnce(new Response(null, { headers: { 'Content-Type': 'image/png' } }))
      .mockResolvedValueOnce(new Response(null, { status: 302 }))
      .mockRejectedValueOnce(new Error('offline'))
    vi.stubGlobal('fetch', fetch)

    await expect(isHtmlHarnessArtifact('/api/plugins/yield/artifacts/image?session_id=s')).resolves.toBe(false)
    await expect(isHtmlHarnessArtifact('https://example.com/api/plugins/yield/artifacts/x?session_id=s')).resolves.toBe(false)
    await expect(isHtmlHarnessArtifact('/api/plugins/yield/artifacts/redirect?session_id=s')).resolves.toBe(false)
    await expect(isHtmlHarnessArtifact('/api/plugins/yield/artifacts/error?session_id=s')).resolves.toBe(false)
    expect(fetch).toHaveBeenCalledTimes(3)
  })
})
