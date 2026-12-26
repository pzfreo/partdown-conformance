// Planar normal offsets on a uniform cubic and their intersections.
import assert from 'node:assert/strict'
const sub=([x,y],[u,v])=>[x-u,y-v]
const det=([x,y],[u,v])=>x*v-y*u
const norm=p=>Math.hypot(...p)
function wall(body,z=0){
  const {ctrl,knots,degree}=body.profile[0][0].spline
  assert.equal(degree,3)
  assert.deepEqual(body.frame.origin,[0,0,z])
  assert.deepEqual(body.frame.x,[1,0,0])
  assert.deepEqual(body.frame.z,[0,0,1])
  assert(knots.every((v,i)=>i===v))
  assert.deepEqual(ctrl.slice(0,3),ctrl.slice(-3))
  return (t,r=0)=>{
    const i=Math.floor(t),u=t-i
    const sum=w=>[0,1].map(d=>w.reduce((s,v,j)=>s+v*ctrl[i+j][d],0)/6)
    const p=sum([(1-u)**3,4-6*u*u+3*u**3,1+3*u+3*u*u-3*u**3,u**3])
    const v=sum([-3*(1-u)**2,-12*u+9*u*u,3+6*u-9*u*u,3*u*u])
    const n=norm(v)
    const a=sum([6-6*u,-12+18*u,6-18*u,6*u])
    const k=det(v,a)/n**3
    assert(1-r*k>0)
    return {p:[p[0]-r*v[1]/n,p[1]+r*v[0]/n],v:v.map(x=>x*(1-r*k))}
  }
}
function cross(A,B,i,j,r){
  for(let k=0;k<12;k++){
    const a=A(i,r),b=B(j,r),delta=sub(b.p,a.p)
    const d=det(a.v,b.v)
    i+=det(delta,b.v)/d
    j+=det(delta,a.v)/d
  }
  assert(norm(sub(A(i,r).p,B(j,r).p))<1e-10)
  return [i,j]
}
export {sub,det,norm,wall,cross}
