import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {gunzipSync} from 'node:zlib'
const read=p=>readFileSync(new URL(p,import.meta.url))
const report=JSON.parse(gunzipSync(read('../report.json.gz')))
const group=report.cases.filter(c=>c.family==='lofts-equal-sections' && c.outcome==='fail')
assert.equal(group.length,3)
for(const c of group){
  const failures=c.checks.filter(x=>!x.ok)
  assert.deepEqual(failures.map(x=>x.clause),['B17'])
  const area=failures[0].measures.find(m=>m.measure==='area')
  const [[before,x],[after,y]]=['0003','0012'].map(call=>{
    const base=c.id+'/'+call
    const step=gunzipSync(read(base+'.step.gz'))
    const q=JSON.parse(read(base+'.json'))
    assert.deepEqual(q.quiddity_issues,[])
    assert.equal(createHash('sha256').update(step).digest('hex'),q.sha256)
    const [version,line]=read(base+'.occt').toString().trim().split('\n')
    assert.equal(version,'OCCT 7.8.1')
    return [q.quiddity,JSON.parse(line)]
  })
  const primary=after[1]-before[1],secondary=y[1]-x[1]
  assert(Math.abs(primary-area.error)<1e-9)
  assert(primary>area.bound && secondary>area.bound)
  console.log(c.id,{primary,secondary,bound:area.bound,volumeBefore:[before[0],x[0]],volumeAfter:[after[0],y[0]]})
}
