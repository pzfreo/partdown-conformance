// Serialize one polygon from each original ordered line loop. No splitting,
// joining or changing the order of the supplied boundary segments.
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const here='pilots/v027/point-contact/'
const lines=p=>readFileSync(p,'utf8').trim().split('\n')
const ledger=new Map(lines('results/cases.csv').map(row=>row.split(',')).map(r=>[r[0],r[5]]))
const ids=lines(here+'selection.ids')
assert.equal(new Set(ids).size,9)
for(const id of ids){
  const c=JSON.parse(readFileSync('results/'+ledger.get(id))).cases.find(x=>x.id===id)
  const {frame,profile,height,kind}=c.a
  assert.equal(kind,'extrude')
  assert.deepEqual(frame,{origin:[0,0,0],x:[1,0,0],y:[0,1,0],z:[0,0,1]})
  assert.equal(profile.length,1)
  const loop=profile[0]
  const points=loop.map(({line})=>line[0])
  loop.forEach(({line},i)=>assert.deepEqual(line[1],points[(i+1)%loop.length]))
  const vertex=p=>'['+p.join(', ')+']'
  const stock='suite/cases/'+id+'/'+(c.feature?'base':'make')+'.part'
  const source=readFileSync(stock,'utf8')
  const path='path('+[vertex(points[0]),...points.slice(1).map(p=>'line('+vertex(p)+')')].join(', ')+')'
  assert(source.includes('extrude(plan0_0, '+height+')'))
  const polygon='polygon(['+points.map(vertex).join(', ')+'])'
  assert(source.includes(c.feature?polygon:path))
  const program=source.replace(path,polygon)
  if(process.argv[2]) writeFileSync(process.argv[2]+'/'+id+'.part',program)
  else assert.equal(program,readFileSync(here+id+'.part','utf8'))
}
