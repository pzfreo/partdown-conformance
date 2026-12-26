// Read only Springcraft verdicts. No compiler calls or scoring overrides.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {gzipSync,gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'

const read=p=>readFileSync(p,'utf8')
const rows=p=>read(p).trimEnd().split('\n').slice(1).map(l=>l.split(','))
const local=p=>new URL(p,import.meta.url)
const digest=b=>createHash('sha256').update(b).digest('hex')
const source=process.argv[2]
const bytes=source?readFileSync(source):gunzipSync(readFileSync(local('report.json.gz')))
const report=JSON.parse(bytes)
const {kernel,cases}=report
assert.equal(report.suite,'3.1.1')
assert.equal(report.contract,'3.1.1')
assert.equal(report.tolerance,1e-7)
assert.equal(report.time_limit_ms,60000)
assert.equal(report.environment.threads,4)
assert.equal(kernel.name,'Partdown 2 / PartUp CLI / Quiddity')
assert.equal(kernel.version,'partup 0.2.7 / Quiddity 0.7.3')
assert(kernel.configuration.includes('STEP input enabled: true'))
assert(!('cylinder' in report.stand_ins))
assert(!report.unsupported.includes('cylinder'))
const ids=rows('suite/inventory.csv').map(r=>r[0])
assert.equal(ids.length,5217)
assert.equal(new Set(ids).size,5217)
assert.deepEqual(cases.map(c=>c.id),ids)
const history=rows('results/cases.csv')
assert.deepEqual(history.map(r=>r[0]),ids)
const counts={pass:0,fail:0,refused:0,unsupported:0}
const passes=new Map()
const changes=[]
const groups=Map.groupBy(history,r=>r[5])
const current=new Map(cases.map(c=>[c.id,c]))
for(const [path,rows] of groups){
  const previous=new Map(JSON.parse(read('results/'+path)).cases.map(c=>[c.id,c]))
  for(const [id,,,verdict] of rows){
    const a=previous.get(id), b=current.get(id)
    assert.equal(a.outcome,verdict,id)
    assert(Object.hasOwn(counts,b.outcome),id+' '+b.outcome)
    counts[b.outcome]++
    if(b.outcome==='pass')passes.set(b.result,(passes.get(b.result)||0)+1)
    if(a.outcome!==b.outcome || a.result!==b.result){
      changes.push({id,old:[a.outcome,a.result],now:[b.outcome,b.result],previous:path})
    }
  }
}
changes.sort((a,b)=>a.id<b.id?-1:1)
const delta=JSON.stringify(changes,null,2)+'\n'
const table=['| Pass | Fail | Refused | Unsupported | Total |',
  '|---:|---:|---:|---:|---:|',
  '| '+Object.values(counts).concat(ids.length).map(n=>n.toLocaleString('en-US')).join(' | ')+' |'].join('\n')
const hash=digest(bytes)
if(source){
  writeFileSync(local('report.json.gz'),gzipSync(bytes,{level:9}),{flag:'wx'})
  writeFileSync(local('changes.json'),delta,{flag:'wx'})
}else{
  assert.equal(read(local('changes.json')),delta)
  assert(read('README.md').includes(table))
  assert(read(local('README.md')).includes(hash))
}
console.log(table)
console.log({hash,passes,changed:changes.length})
if(!source){
  const list=[...read(local('changes.md')).matchAll(/\x60([a-z0-9-]+-[a-f0-9]{16})\x60/g)].map(m=>m[1])
  assert.deepEqual(list.sort(),changes.map(c=>c.id))
}
