import { artifactUrl, relativeUrl } from './yield-api'
// The sandbox can request a slice of its own artifact, never an arbitrary fetch.
export function matrixArtifactPath(src: string): string | null {
  const url = artifactUrl(src)
  return url ? relativeUrl(url) : null
}

type Slice = { type: string; offset: number; length: number }

export async function serveMatrixPanel(src: string, data: Slice, reply: Pick<MessagePort, 'postMessage'|'close'>, signal: AbortSignal, fetcher:typeof fetch = fetch) {
  try {
    const artifact = matrixArtifactPath(src)
    if (!artifact || data.type !== 'yield-matrix-panel' || !Number.isSafeInteger(data.offset) ||
        !Number.isSafeInteger(data.length) || data.offset < 0 || data.length <= 0 || data.length > 1024 * 1024) {
      throw Error('Invalid panel range')
    }
    const url = new URL(artifact, window.location.href)
    url.searchParams.set('offset', String(data.offset))
    url.searchParams.set('length', String(data.length))
    const response = await fetcher(url.pathname + '/matrix-panels?' + url.searchParams, { credentials: 'same-origin', redirect: 'error', signal })
    if (!response.ok) throw Error('Panel unavailable')
    const bytes = await response.arrayBuffer()
    if (bytes.byteLength !== data.length) throw Error('Incomplete panel')
    reply.postMessage({ bytes }, [bytes])
  } catch {
    reply.postMessage({ error: true })
  } finally {
    reply.close()
  }
}
