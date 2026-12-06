import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, cleanup, fireEvent, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { SkillsCatalog } from './SkillsCatalog'
afterEach(cleanup)
it('adapts native arrays including disabled skills, lazy details, toggle and draft creation', async () => {
 const fetcher=vi.fn().mockImplementation(async (url:string,init?:RequestInit) => {
  if(url.startsWith('/api/skills/content')) return Response.json({content:'Instructions',path:'/private/path'})
  if(init?.method==='PUT') return Response.json({ok:true})
  return Response.json([{name:'wafer',description:'Map skill',category:'analysis',enabled:false}])
 })
 const create=vi.fn()
 render(<QueryClientProvider client={new QueryClient()}><SkillsCatalog onCreate={create} fetcher={fetcher}/></QueryClientProvider>)
 await screen.findByText('Map skill')
 expect(fetcher.mock.calls).toHaveLength(1)
 expect(screen.getByRole('switch').getAttribute('aria-checked')).toBe('false')
 fireEvent.click(screen.getByRole('switch'))
 await waitFor(() => expect(fetcher).toHaveBeenCalledWith('/api/skills/toggle',expect.objectContaining({method:'PUT',body:JSON.stringify({name:'wafer',enabled:true})})))
 fireEvent.click(screen.getByRole('button',{name:'wafer 상세 보기'}))
 expect(await screen.findByText('Instructions')).toBeTruthy()
 expect(screen.queryByText('/private/path')).toBeNull()
 fireEvent.click(screen.getByRole('button',{name:'닫기'}))
 fireEvent.click(screen.getByRole('button',{name:'새 스킬'}));expect(create).toHaveBeenCalledOnce()
})
it('shows missing detail errors with a retry',async () => {
 const fetcher=vi.fn().mockImplementation(async (url:string) => url.includes('/content') ? Response.json({detail:'missing'},{status:404}) : Response.json([{name:'x',description:'d',category:'c',enabled:true}]))
 render(<QueryClientProvider client={new QueryClient({defaultOptions:{queries:{retry:false}}})}><SkillsCatalog onCreate={()=>{}} fetcher={fetcher}/></QueryClientProvider>)
 fireEvent.click(await screen.findByRole('button',{name:'x 상세 보기'}))
 expect(await screen.findByRole('alert')).toHaveProperty('textContent','missing 다시 시도')
})
