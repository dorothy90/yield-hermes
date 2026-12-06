import { requestJson } from './yield-api'

export interface McpEdit { command:string; args:string[]; env:Record<string,string> }
type Entry = Partial<McpEdit> & Record<string,unknown>
let writes:Promise<unknown>=Promise.resolve()
export function serializeMcpWrite<T>(write:()=>Promise<T>):Promise<T> {
  const next=writes.then(write,write)
  writes=next.catch(() => undefined)
  return next
}
export async function readMcpConfig(fetcher:typeof fetch,signal?:AbortSignal) {
  return requestJson<{mcp_servers?:Record<string,Entry>}>(fetcher,'/api/config?include_defaults=false','GET',undefined,signal)
}
/** Merge against a fresh map, including untouched secret values changed by another client. */
export async function saveMcpEdit(fetcher:typeof fetch,name:string,edit:McpEdit,original:McpEdit) {
  const config=await readMcpConfig(fetcher)
  const servers={...config.mcp_servers}
  if(!servers[name]) throw Error('서버가 삭제되었습니다. 다시 불러오세요.')
  const current=servers[name]
  const env={...current.env}
  for(const key of new Set([...Object.keys(original.env),...Object.keys(edit.env)])) {
    if(edit.env[key]===original.env[key]) continue
    if(Object.hasOwn(edit.env,key)) env[key]=edit.env[key]
    else delete env[key]
  }
  servers[name]={...current,command:edit.command===original.command ? current.command : edit.command,
    args:JSON.stringify(edit.args)===JSON.stringify(original.args) ? current.args : edit.args,env}
  return requestJson(fetcher,'/api/mcp/servers','PUT',{servers})
}
