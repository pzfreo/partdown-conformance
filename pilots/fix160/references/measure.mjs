// Original witnesses only. No chamfer attempts and no judge marks.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {execFile} from 'node:child_process'
import {promisify} from 'node:util'
import {createHash} from 'node:crypto'
import {frozen} from '../../stock-measures.mjs'
const run=promisify(execFile)
async function query(exe,args,input){
  const proc=run(exe,args)
  proc.child.stdin.end(input+'\n')
  const result=(await proc).stdout.trim()
  assert(result.length>0)
  return result
}
const lines=p=>readFileSync(p,'utf8').trim().split('\n').slice(1).map(l=>l.split(','))
const hash=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
const inventory=new Map(lines('suite/inventory.csv').map(r=>[r[0],r]))
const original=new Map(frozen().map(c=>[c.id,c]))
const held=new Set(lines('evidence/holds/lead-overlap.csv').map(r=>r[0]))
const rows=lines('pilots/v3/cap-controls/arguments.csv').filter(([id,op,n])=>
  op==='chamfer_two'&&n==='0'&&inventory.get(id)[4]==='no direct chamfer_two mapping')
assert.equal(rows.length,23)
const pilot=new Set()
for(const family of ['chamfer-loft-caps','chamfer-spline-prism-rim','chamfer-turned-spline-rim']){
  const group=rows.filter(([id])=>original.get(id).family===family)
  for(const i of [0,Math.floor(group.length/2),group.length-1])pilot.add(group[i][0])
}
assert.equal(pilot.size,9)
const [batch,folder]=process.argv.slice(2)
assert(['pilot','remaining'].includes(batch))
const data={}
if(folder)assert.equal(hash(process.env.PARTUP),'9312b4409c03bd5c8252509a535ee2c82e57075914e400f3ec76d3ea10829267')
const archive=folder?null:JSON.parse(readFileSync(new URL(batch+'.json',import.meta.url)))
for(const row of rows){
  const id=row[0]
  if(pilot.has(id)!==(batch==='pilot'))continue
  const c=original.get(id)
  assert.equal(c.outcome,'unsupported')
  assert(!held.has(id))
  const pts=row[9].split(' / ').map(p=>p.split(' ').map(Number))
  if(c.feature)assert.deepEqual(pts,c.feature.points)
  const source='suite/cases/'+id+'/base.part'
  if(folder){
    const step=folder+'/'+id+'.step'
    await run(process.env.PARTUP,['build',source,'-o',step])
    const q=JSON.parse(await query(process.env.EDGE_GAP,['--reference'],JSON.stringify([step,...pts])))
    const occt=Number(await query('target/release/edge-gap-occt',[],[step,...pts[0]].join(' ')))
    data[id]={source:hash(source),step:hash(step),pts,q,occt}
  }else data[id]=archive[id]
  const result=data[id]
  assert.equal(result.source,hash(source))
  assert.deepEqual(result.pts,pts)
  assert(/^[a-f0-9]{64}$/.test(result.step))
  assert(result.occt>=0&&result.occt<=1e-6)
  const {valid,gap,edges,faces,incident}=result.q
  assert(valid&&gap>=0&&gap<=1e-6,id)
  assert.equal(edges.length,1,id)
  assert.equal(faces.length,1,id)
  assert(faces[0][1]>=0&&faces[0][1]<=1e-6,id)
  if(incident.length)assert.deepEqual(incident,[[edges[0],faces[0][0]]],id)
  if(row[8]==='same top plane')assert.equal(incident.length,1,id)
}
if(archive){
  assert.deepEqual(data,archive)
  assert.equal(Object.keys(data).length,batch==='pilot'?9:14)
  assert.equal(Object.values(data).filter(r=>r.q.incident.length).length,5)
}
if(folder)console.log(JSON.stringify(data,null,2))
else for(const [id,{q,occt}] of Object.entries(data))console.log(id,q.valid,q.edges.length,q.faces.length,q.incident.length,q.gap,occt)
