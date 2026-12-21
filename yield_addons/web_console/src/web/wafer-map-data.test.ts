import { afterEach,expect,it,vi } from 'vitest'
import { readWaferMaps } from './wafer-map-data'
const rid='a'.repeat(32),src='/api/plugins/yield/artifacts/'+rid+'.01?session_id=parent'
const result={result_id:rid,session_id:'parent',is_wafer_map:true,scope:{},artifact_refs:[{artifact_id:rid+'.01',kind:'wafer-map'}],tables:[{table_id:'wafer_map_groups',complete:true},{table_id:'wafer_map_cells',complete:true}]}
afterEach(() => vi.unstubAllGlobals())
function setup(change:Record<string,unknown>={}) {
 vi.stubGlobal('window',{location:new URL('https://employee.test/')})
 const fetcher=vi.fn().mockImplementation(async (path:string) => {
  const url=new URL(path,'https://employee.test/'),table=url.searchParams.get('table_id')
  if(!table)return Response.json(result)
  return Response.json({result_id:rid,table_id:table,offset:0,complete:true,total_rows:1,rows:table==='wafer_map_groups' ? [{group_id:'g',wafer_count:1,fail_rate:0}] : [{group_id:'g',row:1,col:2,fail_rate:0}],...change})
 });vi.stubGlobal('fetch',fetcher);return fetcher
}
it('reconstructs complete tables using the ref owner and exact result id',async () => {
 const fetcher=setup()
 expect((await readWaferMaps(src,new AbortController().signal))?.groups[0].id).toBe('g')
 expect(fetcher.mock.calls.every(([path])=>path.startsWith('/api/plugins/yield/results/'+rid+'?') && path.includes('session_id=parent'))).toBe(true)
})
it.each([{result_id:'wrong'},{table_id:'wrong'},{offset:1},{complete:false},{total_rows:2,rows:[]},{total_rows:0}])('rejects invalid pages %j',async change => {
 setup(change);await expect(readWaferMaps(src,new AbortController().signal)).rejects.toThrow()
})
it('bypasses cumulative reconstruction for matrix artifacts',async () => {
 const fetcher=setup();fetcher.mockResolvedValue(Response.json({...result,artifact_refs:[{artifact_id:rid+'.01',kind:'matrix'}]}))
 expect(await readWaferMaps(src,new AbortController().signal)).toBeNull();expect(fetcher).toHaveBeenCalledOnce()
})


it('pages tables with monotonic offsets and rejects changing totals',async () => {
 const fetcher=setup()
 fetcher.mockImplementation(async (path:string) => {
  const url=new URL(path,'https://employee.test/'),table=url.searchParams.get('table_id'),offset=Number(url.searchParams.get('offset'))
  if(!table) return Response.json(result)
  const rows=table==='wafer_map_groups' ? [{group_id:'g'+offset,wafer_count:1,fail_rate:0}] : [{group_id:'g'+offset,row:offset,col:0,fail_rate:0}]
  return Response.json({result_id:rid,table_id:table,offset,complete:true,total_rows:2,rows})
 })
 expect((await readWaferMaps(src,new AbortController().signal))?.groups).toHaveLength(2)
 expect(fetcher.mock.calls.filter(([path])=>path.includes('offset=1'))).toHaveLength(2)
 fetcher.mockImplementation(async (path:string) => {
  const url=new URL(path,'https://employee.test/'),table=url.searchParams.get('table_id'),offset=Number(url.searchParams.get('offset'))
  return Response.json(table ? {result_id:rid,table_id:table,offset,complete:true,total_rows:offset ? 3 : 2,rows:[{}]} : result)
 })
 await expect(readWaferMaps(src,new AbortController().signal)).rejects.toThrow('Incomplete wafer map page')
})

it.each([[{rows:{source:'legend',field:'EQP_ID',operation:'OP1'}},'설비'],[{rows:{source:'map',field:'END_TM',bucket:'iso_week'}},'주'],[null,undefined]])('reads a rows-only matrix as a gallery captioned by its axis %j',async (matrix,label) => {
 const fetcher=setup()
 const maps=await readWaferMaps(src,new AbortController().signal,fetcher,{...result,scope:{map_aggregate:{matrix}}} as any)
 expect(maps?.groups[0].id).toBe('g');expect(maps?.label).toBe(label)
})
it('leaves a rows × columns matrix to the matrix page',async () => {
 const fetcher=setup(),matrix={rows:{source:'legend',field:'EQP_ID'},columns:{source:'legend',field:'EQP_CH'}}
 expect(await readWaferMaps(src,new AbortController().signal,fetcher,{...result,scope:{map_aggregate:{matrix}}} as any)).toBeNull()
 expect(fetcher).not.toHaveBeenCalled()
})
it('keeps the caption of a result saved with group_by',async () => {
 const fetcher=setup()
 expect((await readWaferMaps(src,new AbortController().signal,fetcher,{...result,scope:{map_aggregate:{group_by:'equipment'}}} as any))?.label).toBe('설비')
})
