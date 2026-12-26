// Verify the independent companion programs without running any Boolean.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {frozen,verifyStock} from '../stock-measures.mjs'
const read=file=>readFileSync(new URL(file,import.meta.url))
const lines=file=>read(file).toString().trim().split('\n')
const held=new Set(lines('../../evidence/holds/lead-overlap.csv').map(l=>l.split(',')[0]))
const ids=new Set(lines('candidates.ids'))
const cases=frozen().filter(c=>ids.has(c.id))
assert.equal(cases.length,145)
for(const c of cases){
 assert.equal(c.outcome,'unsupported')
 assert(!held.has(c.id))
}
const groups=Object.groupBy(cases,c=>c.b.kind)
const pilot=new Set()
for(const [kind,n] of [['box',68],['cylinder',52],['sphere',10]]){
 const g=groups[kind]
 assert.equal(g.length,n)
 for(const i of [0,n/2,n-1])pilot.add(g[i].id)
}
assert.equal(groups.slab.length,13)
assert.equal(groups.extrude.length,2)
const mode=process.argv[2]
const measured={}
for(const name of ['pilot','remaining']){
 const list=cases.filter(c=>['box','cylinder','sphere'].includes(c.b.kind)&&pilot.has(c.id)===(name==='pilot')).map(c=>c.id)
 if(mode==='select'){
  console.log(list.join('\n'))
  continue
 }
 assert.deepEqual(lines(name+'.ids'),list)
 if(!mode){
  const data=JSON.parse(read(name+'.json'))
  assert.deepEqual(Object.keys(data),list)
  Object.assign(measured,data)
 }
}
if(mode==='select')process.exit(0)
if(mode)assert(['pilot','remaining'].includes(mode))
const inventory=new Map(lines('../../suite/inventory.csv').slice(1).map(l=>l.split(',')).map(row=>[row[0],row]))
for(const {id,b} of cases){
 const root='../../suite/cases/'+id+'/'
 const info=JSON.parse(read(root+'index.json'))
 const [,,op,n,gap]=inventory.get(id)
 assert(gap && gap===info.unsupported)
 assert.equal(op,info.request)
 const available=['box','cylinder','sphere'].includes(b.kind)
 assert.equal(+n,Number(available))
 const alternatives=info.programs_and_springcraft_alternatives
 assert.deepEqual(Object.keys(alternatives),available?['b.part']:[])
 if(!available||mode&&pilot.has(id)!==(mode==='pilot'))continue
 await verifyStock(b,id,read(root+'b.part'),alternatives['b.part'],measured,process.argv[3])
}
assert.equal(Object.keys(measured).length,mode==='pilot'?9:mode==='remaining'?121:130)
console.log(mode?JSON.stringify(measured,null,2):'130 B operands verified. All 145 A gaps preserved.')
