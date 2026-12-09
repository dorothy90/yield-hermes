import { WebPresentationProvider } from '../../../../web/presentation'
import { act, cleanup, render } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { YieldTableArtifactFrame } from './frame-embed'

afterEach(cleanup)

function post(frame: HTMLIFrameElement, data: unknown, source = frame.contentWindow) {
  act(() => {
    window.dispatchEvent(new MessageEvent('message', { data, source }))
  })
}

describe('YieldTableArtifactFrame', () => {
  it('uses a tall fallback, keeps the sandbox, and offers a visible new-window link', () => {
    const { getByRole, getByTitle } = render(
      <YieldTableArtifactFrame src="/api/plugins/yield/artifacts/table?session_id=s" title="table"><a href="/api/plugins/yield/artifacts/table?session_id=s">table</a></YieldTableArtifactFrame>
    )
    const frame = getByTitle('table') as HTMLIFrameElement

    expect(frame.classList.contains('yield-table-artifact-frame')).toBe(true)
    expect(frame.style.height).toBe('')
    expect(frame.className).toContain('h-[calc(100%-2rem)]')
    expect(frame.parentElement?.className).toContain('h-[720px]')
    expect(frame.parentElement?.className).toContain('max-h-[85vh]')
    expect(frame.getAttribute('sandbox')).toBe('allow-scripts')
    const openLink = getByRole('link', { name: 'Open in new window' })
    expect(openLink.getAttribute('href')).toBe('/api/plugins/yield/artifacts/table?session_id=s')
    expect(openLink.getAttribute('target')).toBe('_blank')
  })

  it('accepts only its own well-shaped height messages and clamps the height', () => {
    const { getByTitle } = render(
      <YieldTableArtifactFrame src="/api/plugins/yield/artifacts/table?session_id=s" title="table"><a href="/api/plugins/yield/artifacts/table?session_id=s">table</a></YieldTableArtifactFrame>
    )
    const frame = getByTitle('table') as HTMLIFrameElement

    post(frame, { type: 'yield-table-height', height: 80 })
    expect(frame.style.height).toBe('120px')

    post(frame, { type: 'yield-table-height', height: 1200 })
    expect(frame.style.height).toBe('900px')

    post(frame, { type: 'resize', height: 300 })
    post(frame, { type: 'yield-table-height', height: '300' })
    post(frame, { type: 'yield-table-height', height: 300 }, window)
    expect(frame.style.height).toBe('900px')

    post(frame, { type: 'yield-table-height', height: 321.4 })
    expect(frame.style.height).toBe('321px')
  })

  it('returns to the non-reporting fallback when the artifact source changes', () => {
    const { getByTitle, rerender } = render(
      <YieldTableArtifactFrame src="/api/plugins/yield/artifacts/table?session_id=s" title="artifact"><span>artifact</span></YieldTableArtifactFrame>
    )
    const tableFrame = getByTitle('artifact') as HTMLIFrameElement
    post(tableFrame, { type: 'yield-table-height', height: 321 })
    expect(tableFrame.style.height).toBe('321px')

    rerender(
      <YieldTableArtifactFrame src="/api/plugins/yield/artifacts/plot?session_id=s" title="artifact"><span>artifact</span></YieldTableArtifactFrame>
    )
    const plotFrame = getByTitle('artifact') as HTMLIFrameElement
    expect(plotFrame.style.height).toBe('')
    expect(plotFrame.parentElement?.className).toContain('h-[720px]')
  })
})

it('places the web heading and original link immediately before the iframe container', () => {
 const {getByRole,getByTitle}=render(<WebPresentationProvider><YieldTableArtifactFrame src="/api/plugins/yield/artifacts/table?session_id=s" title="실제 리포트 제목"><a href="/api/plugins/yield/artifacts/table?session_id=s">duplicate</a></YieldTableArtifactFrame></WebPresentationProvider>)
 const heading=getByRole('heading',{name:'실제 리포트 제목'})
 expect(heading.parentElement?.contains(getByRole('link',{name:'원본 열기'}))).toBe(true)
 expect(heading.parentElement?.nextElementSibling?.contains(getByTitle('실제 리포트 제목'))).toBe(true)
 expect(getByTitle('실제 리포트 제목').getAttribute('sandbox')).toBe('allow-scripts')
 const link=getByRole('link',{name:'원본 열기'})
 expect(link.getAttribute('href')).toBe('/api/plugins/yield/artifacts/table?session_id=s')
 expect(link.getAttribute('target')).toBe('_blank')
 post(getByTitle('실제 리포트 제목') as HTMLIFrameElement, {type:'yield-table-height',height:250})
 expect((getByTitle('실제 리포트 제목') as HTMLIFrameElement).style.height).toBe('250px')
})


it('serves matrix bytes only to its own iframe and ignores message URLs',async () => {
 const fetcher=vi.fn().mockResolvedValue(new Response(new Uint8Array([1,2])))
 vi.stubGlobal('fetch',fetcher)
 const src='/api/plugins/yield/artifacts/a.01?session_id=parent'
 const view=render(<YieldTableArtifactFrame src={src} title="matrix">{null}</YieldTableArtifactFrame>)
 const frame=view.getByTitle('matrix') as HTMLIFrameElement
 const port={postMessage:vi.fn(),close:vi.fn()} as unknown as MessagePort
 const data={type:'yield-matrix-panel',offset:0,length:2,url:'https://foreign.test/'}
 await act(async () => window.dispatchEvent(new MessageEvent('message',{source:window,data,ports:[port]})))
 expect(fetcher).not.toHaveBeenCalled()
 await act(async () => window.dispatchEvent(new MessageEvent('message',{source:frame.contentWindow,data,ports:[port]})))
 expect(fetcher).toHaveBeenCalledWith('/api/plugins/yield/artifacts/a.01/matrix-panels?session_id=parent&offset=0&length=2',expect.objectContaining({redirect:'error'}))
 expect(port.close).toHaveBeenCalledOnce()
 vi.unstubAllGlobals()
})
