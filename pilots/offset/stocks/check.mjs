// Join original analytical masses, Quiddity observations and exact stock hashes.
// No STEP production or benchmark scoring occurs here.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
import {frozen} from '../../stock-measures.mjs'
import {mass as independentMass} from '../../face-stock/mass.mjs'
const read=p=>readFileSync(p,'utf8').trim().split('\n')
const local=p=>read(new URL(p,import.meta.url))
const ids=local('all.ids')
assert.deepEqual([...local('pilot.ids'),...local('remaining.ids')].sort(),ids)
assert.equal(new Set(ids).size,250)
const cases=new Map(frozen().map(c=>[c.id,c]))
const [expected,measured,hashes]=process.argv.slice(2)
const digest=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
function unique(rows){
  const map=new Map(rows.map(([id,...rest])=>[id,rest]))
  assert.equal(rows.length,map.size)
  assert.deepEqual([...map.keys()].sort(),ids)
  return map
}
const truth=expected&&unique(read(expected).map(JSON.parse))
const actual=measured&&unique(read(measured).map(JSON.parse))
const sources=hashes&&unique(read(hashes).map(line=>{
  const [,sha,id]=line.match(/^([0-9a-f]{64})  suite\/cases\/([a-z0-9-]+)\/base\.part$/)
  return [id,sha]
}))
const record=expected?null:unique(local('record.jsonl').map(JSON.parse))
const secondary=uniqueSecondary()
function uniqueSecondary(){
  const rows=(process.argv[5]?read(process.argv[5]):local('occt.jsonl')).map(JSON.parse)
  const map=new Map(rows.map(([id,...rest])=>[id,rest]))
  assert.equal(rows.length,132)
  assert.equal(map.size,132)
  return map
}
// Independent profile check for failed single-parameter face searches.
// Verify the original query without substituting another point or face.
function atSeam({frame,kind,profile,height},p){
  const [x,y,z]=['x','y','z'].map(k=>frame[k].reduce((sum,t,i)=>sum+t*(p[i]-frame.origin[i]),0))
  if(kind==='extrude'){
    assert(z>0&&z<height)
    return profile.flat().some(({arc:a})=>a && Math.abs(a.sweep)===2*Math.PI &&
      Math.hypot(x-a.center[0]-a.radius,y-a.center[1])<1e-12)
  }
  assert.equal(kind,'revolve')
  assert(x>0&&Math.abs(y)<1e-12)
  return profile.flat().some(({line,arc})=>{
    if(line){
      const [[u,v],[r,s]]=line,dx=r-u,dz=s-v
      const t=((x-u)*dx+(z-v)*dz)/(dx*dx+dz*dz)
      return t>0&&t<1&&Math.hypot(x-u-t*dx,z-v-t*dz)<1e-12
    }
    const {center:[u,v],start,sweep,radius}=arc
    const angle=Math.atan2(z-v,x-u)
    return Math.abs(Math.hypot(x-u,z-v)-radius)<1e-12 &&
      [-1,0,1].some(k=>{const t=(angle-start+2*k*Math.PI)/sweep;return t>0&&t<1})
  })
}
let missing=0
let validPoints=0,outside=0,maxV=0,maxA=0,maxGap=0
for(const id of ids){
  const c=cases.get(id)
  assert.equal(c.outcome,'unsupported')
  let row=record?.get(id)
  if(expected){
    const [stock,v,a]=truth.get(id)
    assert.deepEqual(stock,c.a,id)
    row=[...sources.get(id),v,a,...actual.get(id)]
  }
  const [source,v,a,step,valid,mass,points]=row
  assert.equal(source,digest('suite/cases/'+id+'/base.part'),id)
  assert(/^[a-f0-9]{64}$/.test(step)&&valid&&v>0&&a>0,id)
  const [mv,ma]=mass
  const [iv,ia]=independentMass(c.a)
  assert(Math.abs(iv-v)<1e-7&&Math.abs(ia-a)<1e-7,id)
  maxV=Math.max(maxV,Math.abs(v-mv))
  maxA=Math.max(maxA,Math.abs(a-ma))
  assert(Math.abs(v-mv)<1e-7&&Math.abs(a-ma)<1e-7,id)
  assert.deepEqual(points.map(p=>p[0]),c.feature?.points??[],id)
  if(points.length){
    const [digest,states]=secondary.get(id)
    assert(secondary.delete(id))
    assert.equal(digest,step)
    assert.deepEqual(states,points.map(([,state])=>state==='Out'?-1:0))
  }
  for(const [p,state,hits] of points){
    if(c.family==='invalid-points'){
      assert(p[2]>c.a.size[2]&&state==='Out'&&!hits.length,id)
      outside++
    }else{
      assert.equal(state,'On',id)
      if(!hits.length){
        assert.equal(c.family,'faces-past-closing')
        assert(atSeam(c.a,p),id)
        missing++
        continue
      }
      assert.equal(hits.length,1,id)
      assert(hits[0][1]>=0&&hits[0][1]<=1e-6,id)
      maxGap=Math.max(maxGap,hits[0][1])
      validPoints++
    }
  }
  if(expected)console.log(JSON.stringify([id,...row]))
}
assert.equal(outside,7)
assert.equal(secondary.size,0)
assert.equal(missing,14)
assert.equal(validPoints,252)
console.error({missing,validPoints,outside,maxV,maxA,maxGap})
