export const YIELD_API = '/api/plugins/yield'
export type Json = null | boolean | number | string | Json[] | { [key: string]: Json }
export interface ArtifactRef {
  artifact_id: string; result_id: string; session_id: string; title: string; filename: string
  mime: string; kind: 'wafer-map' | 'matrix' | 'html' | 'file'; href: string; markdown: string
}
export interface TableRef {
  table_id: string; title: string; columns: string[]; total_rows: number; complete: boolean
  units: Record<string, Json>; missing_reason: string | null
}
export interface ResultSummary {
  result_id: string; session_id: string; run_id: string; tool_name: string; status: string; summary: string
  scope: Record<string, Json>; source_result_ids: string[]; tables: TableRef[]; artifact_refs: ArtifactRef[]; is_wafer_map: boolean
}
export interface TablePage extends TableRef {
  result_id: string; rows: Record<string, Json>[]; offset: number; truncated: boolean; scope: Record<string, Json>
}
export async function responseError(response: Response): Promise<Error & { status: number }> {
  const body = await response.json().catch(() => ({}))
  const detail = typeof body.detail === 'string' ? body.detail : typeof body.error === 'string' ? body.error : `요청에 실패했습니다 (${response.status})`
  return Object.assign(new Error(detail), { status: response.status })
}
export async function requestJson<T>(fetcher: typeof fetch, path: string, method = 'GET', body?: unknown, signal?: AbortSignal): Promise<T> {
  if (!/^\/(?:api|harness)\//.test(path) || path.includes('\\')) throw new Error('Expected a same-origin API path')
  const response = await fetcher(path, {method, credentials:'same-origin', redirect:'error', signal,
    ...(body === undefined ? {} : {headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})})
  if (!response.ok) throw await responseError(response)
  return response.json() as Promise<T>
}
/** Canonicalize owned artifact links; never accept arbitrary file paths or credential query fields. */
export function artifactUrl(path: string, base?: URL): URL | null {
  try {
    base ??= new URL(window.location.href)
    if (path.includes('\\') || /(?:^|\/)\.{1,2}(?:\/|$)/.test(path.split('?')[0])) return null
    const url = new URL(path, base)
    if (url.origin !== base.origin || url.username || url.password || url.hash) return null
    const match = /^\/(?:api\/plugins\/yield|harness)\/artifacts\/([A-Za-z0-9_-]+(?:\.[0-9]{2,3})?)$/.exec(url.pathname)
    if (!match || !url.searchParams.get('session_id') || url.searchParams.getAll('session_id').length !== 1 ||
        [...url.searchParams.keys()].some(key => key !== 'session_id')) return null
    url.pathname = `${YIELD_API}/artifacts/${match[1]}`
    return url
  } catch { return null }
}
export const relativeUrl = (url: URL) => url.pathname + url.search
export function employeeKey(): string {
  return document.querySelector<HTMLMetaElement>('meta[name="yield-employee"]')?.content ?? 'local'
}
function downloadFilename(response: Response, fallback: string): string {
  const disposition = response.headers.get('content-disposition') ?? ''
  const utf8 = /filename\*=UTF-8''([^;]+)/i.exec(disposition)?.[1]
  let name = /filename="([^"]+)"/i.exec(disposition)?.[1] ?? fallback
  if (utf8) { try { name = decodeURIComponent(utf8) } catch { /* Use the manifest fallback for invalid encoding. */ } }
  return name.split(/[\\/]/).at(-1)?.replace(/[\r\n\x00]/g, '') || 'artifact'
}
export async function downloadArtifact(
  input: {path: string; sessionId?: string; connectionId?: string; suggestedName?: string},
  fetcher: typeof fetch = fetch, base: URL = new URL(window.location.href)
): Promise<{saved: boolean}> {
  const url = artifactUrl(input.path, base)
  if (!url || (input.connectionId && input.connectionId !== 'local') ||
      (input.sessionId && url.searchParams.get('session_id') !== input.sessionId)) throw new Error('Invalid artifact owner or URL')
  const response = await fetcher(relativeUrl(url), {method:'GET', credentials:'same-origin', redirect:'error'})
  if (!response.ok) throw await responseError(response)
  const blob = URL.createObjectURL(await response.blob())
  const link = document.createElement('a')
  try {
    link.href = blob
    link.download = downloadFilename(response, input.suggestedName ?? url.pathname.split('/').at(-1)!)
    document.body.append(link)
    link.click()
    return {saved:true}
  } finally { link.remove(); setTimeout(() => URL.revokeObjectURL(blob), 30_000) }
}
/** The map and matrix refs of a result that belong to it, once each. Other tables, plots and files stay in chat. */
export function waferRefs(result: ResultSummary) {
  const refs = [...new Map(result.artifact_refs.filter(ref => ['wafer-map', 'matrix'].includes(ref.kind) && validArtifactRef(ref, result)).map(ref => [ref.artifact_id, ref])).values()]
  return {refs,
    htmlRefs: refs.filter(ref => ref.mime.split(';')[0].trim() === 'text/html'),
    previews: refs.filter(ref => ref.mime.startsWith('image/'))}
}
export function validArtifactRef(ref: ArtifactRef, result: ResultSummary): boolean {
  const url = artifactUrl(ref.href)
  return !!url && ref.result_id === result.result_id && ref.session_id === result.session_id &&
    url.searchParams.get('session_id') === ref.session_id && url.pathname.endsWith('/'+ref.artifact_id)
}
