// Read the request only. Do not select replacement faces or alter a witness.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const read=path=>readFileSync(path,'utf8')
const records=new Map()
const ids=new Set()
console.log('id,record,walls,axes,angle_rad,top')
for(const line of read('results/cases.csv').trim().split('\n')){
  if(!line.endsWith(',no direct draft mapping'))continue
  const [id,,,,,file,,,family]=line.split(',')
  assert(!ids.has(id))
  ids.add(id)
  if(!records.has(file))records.set(file,JSON.parse(read('results/'+file)).cases)
  const {a,feature:f}=records.get(file).find(c=>c.id===id)
  assert.equal(a.kind,'box')
  assert.deepEqual(a.frame,{origin:[0,0,0],x:[1,0,0],y:[0,1,0],z:[0,0,1]})
  assert.equal(f.act,'draft')
  assert.deepEqual(f.pull,{origin:[0,0,0],direction:[0,0,1]})
  const [w,d,h]=a.size
  const stock=read('suite/cases/'+id+'/base.part')
  assert(stock.includes(' on xy(0) {'))
  assert(stock.includes('extrude(plan0_0, '+h+')'))
  const walls=f.points.map(([x,y,z])=>{
    assert.equal(z,h/2)
    if(y===d/2 && (x===0 || x===w))return x===0?'x0':'x1'
    if(x===w/2 && (y===0 || y===d))return y===0?'y0':'y1'
    assert.fail(id)
  })
  assert(walls.length>0 && walls.length===new Set(walls).size)
  const nx=walls.filter(p=>p[0]==='x').length, ny=walls.length-nx
  const axes=nx && ny?'both':nx?'x':'y'
  assert(f.size>0 && f.size!==Math.PI/2)
  const invalid=f.size>Math.PI/2
  assert.equal(invalid,family==='draft-past-its-limit')
  const closes=!invalid && Math.min(w/nx,d/ny)<h*Math.tan(f.size)
  assert.equal(closes,family==='closing-drafts'||family==='draft-inside-its-limit')
  console.log([id,file,walls.join(' '),axes,f.size,invalid?'refusal':closes?'ridge':'retained'].join(','))
}
assert.equal(ids.size,64)
