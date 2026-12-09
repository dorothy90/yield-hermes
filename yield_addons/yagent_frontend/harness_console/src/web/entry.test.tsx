import { afterEach, expect, it, vi } from 'vitest'
import { resetEmployeeStorage, sameOriginConnection } from './entry'

afterEach(() => { document.head.innerHTML=''; localStorage.clear(); sessionStorage.clear() })
function employee(value: string) {
  document.head.innerHTML=`<meta name="yield-employee" content="${value}">`
}
it('clears persisted state before the first employee mounts or when the employee changes', () => {
  localStorage.setItem('old-draft','private'); sessionStorage.setItem('old-session','private')
  employee('aaaaaaaaaaaaaaaa'); resetEmployeeStorage()
  expect(localStorage.getItem('old-draft')).toBeNull()
  expect(sessionStorage.getItem('old-session')).toBeNull()
  localStorage.setItem('draft','mine'); sessionStorage.setItem('session','mine')
  resetEmployeeStorage()
  expect(localStorage.getItem('draft')).toBe('mine')
  expect(sessionStorage.getItem('session')).toBe('mine')
  employee('bbbbbbbbbbbbbbbb'); resetEmployeeStorage()
  expect(localStorage.getItem('draft')).toBeNull()
  expect(sessionStorage.getItem('session')).toBeNull()
})
it('clears a stale tab even if another tab already updated the shared employee marker', () => {
  employee('bbbbbbbbbbbbbbbb')
  localStorage.setItem('yield-employee','bbbbbbbbbbbbbbbb')
  sessionStorage.setItem('yield-employee','aaaaaaaaaaaaaaaa')
  sessionStorage.setItem('draft','previous employee')
  resetEmployeeStorage()
  expect(sessionStorage.getItem('draft')).toBeNull()
})
it.each(['http:', 'https:'])('resolves a secret-free same-origin socket for %s', async protocol => {
  const fetcher=vi.fn()
  const result=await sameOriginConnection({location:new URL(`${protocol}//company.test/`),profile:'default',rpcMode:'legacy',fetch:fetcher})
  expect(result).toEqual({url:`${protocol==='https:' ? 'wss:' : 'ws:'}//company.test/api/ws`})
  expect(fetcher).not.toHaveBeenCalled()
})
