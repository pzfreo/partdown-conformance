// Contact positions on the original meridian. No compile or scoring.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
const read=name=>readFileSync(new URL(name,import.meta.url))
const cases=['pilot','remaining'].flatMap(name=>
  JSON.parse(gunzipSync(read('../'+name+'.json.gz'))).cases)
  .filter(c=>c.outcome==='unsupported' && c.family.endsWith('-turned-spline-rim'))
assert.equal(cases.length,5)
function root(lo,hi,fn){
  const left=fn(lo)
  assert(left*fn(hi)<0)
  for(let k=0;k<60;k++){
    const mid=(lo+hi)/2
    if(left*fn(mid)>0)lo=mid
    else hi=mid
  }
  return (lo+hi)/2
}
for(const c of cases){
  assert.equal(c.a.op,'intersection')
  const h=c.a.b.frame.origin[2]
  const {ctrl,knots,degree}=c.a.a.profile[0][0].spline
  assert.equal(degree,3)
  assert(knots.every((v,i)=>v===i))
  function wall(t){
    const i=Math.floor(t),u=t-i
    const sum=(weights,d)=>weights.reduce((s,w,j)=>s+w*ctrl[i+j][d],0)/6
    const basis=[(1-u)**3,4-6*u*u+3*u**3,1+3*u+3*u*u-3*u**3,u**3]
    const deriv=[-3*(1-u)**2,-12*u+9*u*u,3+6*u-9*u*u,3*u*u]
    const dr=sum(deriv,0),dz=sum(deriv,1)
    return {r:sum(basis,0),z:sum(basis,1),nz:dr/Math.hypot(dr,dz)}
  }
  const src=read('../../../suite/cases/'+c.id+'/step-01.part').toString()
  const edit=src.trim().split('\n').at(-2)
  assert(edit.endsWith(', 0.5)'))
  const points=[...edit.matchAll(/edges\(near: (\[.*?\])\)/g)]
  assert(points.length>0)
  for(const [,point] of points){
    const [x,y,z]=JSON.parse(point)
    assert.equal(z,h)
    const r=Math.hypot(x,y),inner=r<8
    const edge=root(inner?4:8,inner?5:9,t=>wall(t).z-h)
    assert(Math.abs(wall(edge).r-r)<1e-10)
    const residual=t=>{
      const p=wall(t)
      return c.family.startsWith('fillet') ? p.z+0.5*p.nz-(h-0.5)
        : Math.hypot(p.z-h,p.r-r)-0.5
    }
    const contact=root(inner?edge:7,inner?6:edge,residual)
    assert(Math.abs(residual(contact))<1e-12)
    assert.equal(Math.abs(Math.floor(edge)-Math.floor(contact)),1)
    // A regular single cubic has continuous curvature derivative with
    // respect to arc length. At this C² knot only C''' can jump.
    const knot=Math.max(Math.floor(edge),Math.floor(contact))
    const [dr,dz]=[0,1].map(d=>(ctrl[knot+2][d]-ctrl[knot][d])/2)
    const [jr,jz]=[0,1].map(d=>[1,-4,6,-4,1].reduce((sum,w,i)=>
      sum+w*ctrl[knot-1+i][d],0))
    const jump=(dr*jz-dz*jr)/Math.hypot(dr,dz)**4
    assert(Math.abs(jump)>1e-4)
    console.log(c.id,inner?'inner':'outer',edge.toFixed(9),contact.toFixed(9),wall(contact).z.toFixed(9),jump.toFixed(9))
  }
}
