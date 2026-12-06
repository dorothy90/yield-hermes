import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, cleanup, fireEvent, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { ProductPicker } from './ProductPicker'
beforeEach(() => {Element.prototype.scrollIntoView=vi.fn()})
afterEach(cleanup)
function setup(fetcher:typeof fetch) {
 const onChange=vi.fn()
 render(<QueryClientProvider client={new QueryClient({defaultOptions:{queries:{retry:false}}})}><ProductPicker value="" onChange={onChange} fetcher={fetcher} container={{current:null}}/></QueryClientProvider>)
 return onChange
}
it('fetches only on open, searches, selects and supports all products', async () => {
 const fetcher=vi.fn().mockResolvedValue(Response.json({products:['P1','P2']}))
 const change=setup(fetcher)
 expect(fetcher).not.toHaveBeenCalled()
 fireEvent.click(screen.getByRole('button'))
 fireEvent.click(await screen.findByText('P1'))
 expect(change).toHaveBeenCalledWith('P1')
 expect(fetcher).toHaveBeenCalledWith('/api/plugins/yield/products',expect.objectContaining({credentials:'same-origin',redirect:'error'}))
 fireEvent.click(screen.getByRole('button'))
 fireEvent.change(screen.getByRole('combobox'),{target:{value:'P2'}})
 expect(screen.queryByText('P1')).toBeNull()
 fireEvent.change(screen.getByRole('combobox'),{target:{value:''}})
 fireEvent.click(screen.getByRole('option',{name:/전체 제품/}))
 expect(change).toHaveBeenLastCalledWith('')
})
it('distinguishes a failed catalog from empty results and retries',async () => {
 const fetcher=vi.fn().mockResolvedValueOnce(Response.json({detail:'offline'},{status:503})).mockResolvedValue(Response.json({products:[]}))
 setup(fetcher);fireEvent.click(screen.getByRole('button'))
 fireEvent.click(await screen.findByRole('button',{name:'다시 시도'}))
 await waitFor(() => expect(screen.getByText('등록된 제품이 없어요.')).toBeTruthy())
})
