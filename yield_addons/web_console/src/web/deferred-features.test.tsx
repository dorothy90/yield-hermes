import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { readWaferMaps } from './wafer-map-data'
import { serveMatrixPanel } from './matrix-panel-bridge'
import { isHtmlHarnessArtifact } from '../hermes/lib/media'
import { PreviewAttachment } from '../hermes/components/chat/preview-attachment'
import { WebPresentationProvider } from './presentation'
afterEach(() => {cleanup();vi.unstubAllGlobals()})
it('still rejects legacy files and unowned artifact URLs before network calls', async () => {
 const fetcher=vi.fn();vi.stubGlobal('fetch',fetcher)
 const signal=new AbortController().signal
 expect(await readWaferMaps('file:///old/map.html',signal)).toBeNull()
 expect(await isHtmlHarnessArtifact('/api/plugins/yield/artifacts/a',signal)).toBe(false)
 const reply={postMessage:vi.fn(),close:vi.fn()}
 await serveMatrixPanel('/api/plugins/yield/artifacts/a',{type:'yield-matrix-panel',offset:0,length:1},reply,signal)
 expect(reply.postMessage).toHaveBeenCalledWith({error:true})
 expect(reply.close).toHaveBeenCalledOnce();expect(fetcher).not.toHaveBeenCalled()
})
it('does not offer native file actions for legacy outputs', () => {
 const fetcher=vi.fn();vi.stubGlobal('fetch',fetcher)
 render(<WebPresentationProvider><PreviewAttachment target="/outputs/report.csv"/></WebPresentationProvider>)
 expect(screen.getByText('report.csv')).toBeTruthy()
 expect(screen.queryByRole('button')).toBeNull();expect(fetcher).not.toHaveBeenCalled()
})
