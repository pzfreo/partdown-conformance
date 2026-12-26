// Read only unmoved STEP stock. No judge result or transformed geometry.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {frozen,verifyStock} from '../stock-measures.mjs'
const read=p=>readFileSync(new URL(p,import.meta.url))
const ids=read('all.ids').toString().trim().split('\n')
const held=new Set(read('../../evidence/holds/lead-overlap.csv').toString().split('\n').map(l=>l.split(',')[0]))
const cases=frozen()
 .filter(c=>['stretches','transform-limits'].includes(c.family))
assert.deepEqual(cases.map(c=>c.id),ids)
function group(c){
 assert.equal(c.outcome,'unsupported')
 assert(!held.has(c.id))
 if(c.family==='stretches')return 'affine'
 const lengths=c.matrix.map(r=>Math.hypot(...r.slice(0,3)))
 assert(Math.abs(lengths[1]-1)>1e-5)
 return Math.abs(lengths[0]/lengths[1]-1)<1e-8?'within':'past'
}
// An import placement preserves volume. Even a reflection keeps |det|=1.
function determinant({matrix:[[a,b,c],[d,e,f],[g,h,i]]}){
 return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
}
assert.equal(cases.filter(c=>determinant(c)<0).length,11)
assert(cases.every(c=>Math.abs(Math.abs(determinant(c))-1)>0.016))
const groups=Object.groupBy(cases,group)
const pilot=new Set()
for(const [name,n] of [['affine',30],['within',8],['past',8]]){
 const g=groups[name]
 assert.equal(g.length,n)
 for(const i of [0,n/2,n-1])pilot.add(g[i].id)
}
if(process.argv[2]==="select"){
 console.log(ids.filter(id=>pilot.has(id)).join("\n"))
 process.exit(0)
}
for(const name of ["pilot","remaining"]){
 const selected=ids.filter(id=>pilot.has(id)===(name==="pilot"))
 assert.deepEqual(read(name+".ids").toString().trim().split("\n"),selected)
}
const mode=process.argv[2]
if(mode)assert(['pilot','remaining'].includes(mode))
const observed=mode?{}:{...JSON.parse(read('pilot.json')),...JSON.parse(read('remaining.json'))}
if(!mode)for(const name of ["pilot","remaining"]){
 assert.deepEqual(Object.keys(JSON.parse(read(name+".json"))),read(name+".ids").toString().trim().split("\n"))
}
if(!mode)assert.deepEqual(Object.keys(observed).sort(),ids)
for(const c of cases){
 const {id,a}=c
 if(mode&&pilot.has(id)!==(mode==='pilot'))continue
 const root='../../suite/cases/'+id+'/'
 const src=read(root+'base.part')
 const info=JSON.parse(read(root+'index.json'))
 assert.deepEqual(info.requested_matrix,c.matrix)
 assert.deepEqual(Object.keys(info.programs_and_springcraft_alternatives),['base.part'])
 assert.equal(info.unsupported,'no direct '+(group(c)==='affine'?'affine':'transform')+' mapping')
 await verifyStock(a,id,src,info.programs_and_springcraft_alternatives['base.part'],observed,process.argv[3])
}
console.log(mode?JSON.stringify(observed,null,2):'46 original stocks checked. All matrix edits remain unsupported.')
