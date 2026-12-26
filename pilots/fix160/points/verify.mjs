// Independent horizontal sections through the two raised rims.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
const read=name=>readFileSync(new URL(name,import.meta.url))
const cases=JSON.parse(gunzipSync(read('../remaining.json.gz'))).cases.filter(c=>c.outcome==='fail')
assert.equal(cases.length,2)
function zero(lo,hi,f){
  const a=f(lo)
  assert(a*f(hi)<0)
  for(let i=0;i<55;i++){
    const mid=(lo+hi)/2
    if(a*f(mid)>0)lo=mid
    else hi=mid
  }
  return (lo+hi)/2
}
for(const {id,a} of cases){
  const h=a.a.b.frame.origin[2],R=0.5
  assert.equal(h,a.b.frame.origin[2]+3)
  const {ctrl,knots,degree}=a.a.a.profile[0][0].spline
  assert.equal(degree,3)
  assert(knots.every((k,i)=>k===i))
  function wall(t){
    const i=Math.floor(t),u=t-i
    const basis=[(1-u)**3,4-6*u*u+3*u**3,1+3*u+3*u*u-3*u**3,u**3]
    const derivative=[-3*(1-u)**2,-12*u+9*u*u,3+6*u-9*u*u,3*u*u]
    const at=w=>[0,1].map(d=>w.reduce((s,v,j)=>s+v*ctrl[i+j][d],0)/6)
    const [r,z]=at(basis),[dr,dz]=at(derivative),speed=Math.hypot(dr,dz)
    return {r,z,cr:r+R*dz/speed,cz:z-R*dr/speed}
  }
  const feet=[4,8].map(i=>wall(zero(i,i+1,t=>wall(t).cz-h-R)))
  const inner=feet[0]
  const n=id.endsWith('4411e272ef6bba07')?10:11
  const report=JSON.parse(read(n+'.json'))
  assert.equal(report.id,id)
  const archive=JSON.parse(gunzipSync(read('../occt-comparison.json.gz')))
  assert.equal(report.sha256,archive.cases.find(c=>c.id===id).exports['0006'].sha256)
  assert.equal(report.misses.length,n===10?5:3)
  for(const m of report.misses){
    assert.equal(m.group,'near')
    assert.equal(m.expected,'In')
    assert.equal(m.occt,1)
    assert.equal(m.quiddity,m.quiddity074)
    assert(['Out','Unknown'].includes(m.quiddity))
    const [x,y,z]=m.point,r=Math.hypot(x,y)
    assert(h<z && z<inner.z && inner.cr<r && r<8)
    // On this side of the inner foot the material is outside the
    // rolling circle and extends across the centre of the annulus.
    const distance=Math.hypot(r-inner.cr,z-inner.cz)-R
    assert(distance>0)
    console.log(id,m.index,m.quiddity,distance.toFixed(9))
  }
}
