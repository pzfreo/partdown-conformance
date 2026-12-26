// Read only Newton Labs' two pinned STEP products. No modelling or scoring.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {join} from 'node:path'

function product(path,sha,name){
  const b=readFileSync(join(process.argv[2],path))
  assert.equal(createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex'),sha)
  const data=b.toString()
  assert(data.includes("PRODUCT('"+name+"'") && data.includes('SI_UNIT(.MILLI.,.METRE.)'))
  return observe(data)
}
function observe(data){
  const rows=new Map()
  for(const [,id,t,s] of data.matchAll(/^#(\d+)=([A-Z_0-9]+)\((.*)\);$/gm)){
    rows.set(id,{id,t,s,refs:[...s.matchAll(/#(\d+)/g)].map(m=>m[1])})
  }
  const xyz=id=>rows.get(id).s.match(/\(([^()]+)\)/)[1].split(',').map(Number)
  function axis(e){
    const [p,n]=rows.get(e.refs[0]).refs
    return [xyz(p),xyz(n)]
  }
  let out=[]
  for(const face of rows.values()){
    if(face.t!=='ADVANCED_FACE')continue
    const surface=rows.get(face.refs.at(-1))
    const [p,n]=axis(surface)
    if(!(surface.t==='PLANE'&&Math.abs(n[0]*n[1])>.49999999||surface.t==='CONICAL_SURFACE'))continue
    if(surface.t==='CONICAL_SURFACE')assert.deepEqual(n,[0,-1,0])
    const trim=[]
    for(const bound of face.refs.slice(0,-1)){
      for(const oriented of rows.get(rows.get(bound).refs[0]).refs){
        const edge=rows.get(rows.get(oriented).refs[0])
        const curve=rows.get(edge.refs[2])
        if(curve.t==='CIRCLE')assert.equal(Math.abs(axis(curve)[1][1]),1)
        trim.push(curve.t==='CIRCLE'?[...axis(curve)[0],+curve.s.split(',').at(-1)]:edge.refs.slice(0,2).map(v=>xyz(rows.get(v).refs[0])))
      }
    }
    out.push({p,n,trim})
  }
  return out
}
const rail=product('1_Funda.step','c256c846fcfa1d2959f21aceb1fedb492b53349b','Funda')
const hook=product('5_Gancho_pared.step','24d9196aa37ca93fa5b8e63f84db2f05e0d26030','Gancho de pared')
const key=p=>p.map(x=>x.toFixed(7)).join(',')
const corners=rail.map(f=>new Set(f.trim.flat().map(key)))
const depth=2*1.6+1+0.6, top=2+85.6+4.4
assert.equal(corners.length,2)
for(const sign of [-1,1]){
  const expected=[top-12.4,top].flatMap(z=>[
    [sign*(13-0.9),depth+3,z],[sign*13,depth+3-0.9,z]
  ])
  assert(corners.some(c=>c.size===4 && expected.every(p=>c.has(key(p)))))
}
assert.equal(hook.length,2)
for(const z of [62-8,32]){
  const expected=[[0,-4,z,4.2],[0,-1.9,z,2.1]]
  assert(hook.some(f=>f.trim.length===2 && expected.every(p=>f.trim.map(key).includes(key(p)))))
}
console.log('Two 0.9 mm rail bevels and two front countersinks verified')
