import { expect,it,vi } from 'vitest'
import { saveMcpEdit,serializeMcpWrite } from './native-mcp-api'
it('merges fresh raw config preserving unrelated entries, fields and untouched secrets',async () => {
 const original={command:'python',args:['old'],env:{KEY:'initial',REMOVE:'x'}}
 const fetcher=vi.fn().mockResolvedValueOnce(Response.json({mcp_servers:{a:{...original,env:{KEY:'new-from-other-client',REMOVE:'x',ADDED:'keep'},timeout:30},b:{url:'remote'}}})).mockResolvedValueOnce(Response.json({ok:true}))
 await serializeMcpWrite(() => saveMcpEdit(fetcher,'a',{command:'uvx',args:['new'],env:{KEY:'initial',NEW:'value'}},original))
 expect(fetcher.mock.calls[0][0]).toBe('/api/config?include_defaults=false')
 expect(JSON.parse(fetcher.mock.calls[1][1].body)).toEqual({servers:{a:{command:'uvx',args:['new'],env:{KEY:'new-from-other-client',ADDED:'keep',NEW:'value'},timeout:30},b:{url:'remote'}}})
})
it('serializes writes even after a failed mutation and preserves native status',async () => {
 const order:number[]=[]
 const a=serializeMcpWrite(async () => {order.push(1);throw Object.assign(Error('plugin'),{status:409})})
 const b=serializeMcpWrite(async () => {order.push(2)})
 await expect(a).rejects.toMatchObject({status:409});await b
 expect(order).toEqual([1,2])
})
