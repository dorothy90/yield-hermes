import { QueryClient,QueryClientProvider } from '@tanstack/react-query'
import { render, screen, cleanup } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { WaferMapGallery } from './wafer-map-gallery'
afterEach(() => {cleanup();vi.unstubAllGlobals()})
it('keeps the published fallback when reconstruction is unavailable',async () => {
 vi.stubGlobal('fetch',vi.fn().mockResolvedValue(Response.json({detail:'missing'},{status:404})))
 render(<QueryClientProvider client={new QueryClient()}><WaferMapGallery src="/api/plugins/yield/artifacts/a.01?session_id=s" title="Map"><span>Published image</span></WaferMapGallery></QueryClientProvider>)
 expect(await screen.findByText('Published image')).toBeTruthy()
})
