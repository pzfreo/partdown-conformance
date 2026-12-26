// Read only the two supplied uniform splines. No compiler or reader answers
// enter the sectional integration.
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
const read=f=>readFileSync(new URL(f,import.meta.url))
const report=JSON.parse(gunzipSync(read('../remaining.json.gz')))
const id='spline-prisms-5047af56fefb81d4'
const {a,b,ops}=report.cases.find(c=>c.id===id)
assert.equal(a.height,b.height)
assert.deepEqual(a.frame.origin,[0,0,0])
const h=a.height, z=b.frame.origin[2]
assert(z>0 && z<h)
assert.deepEqual(b.frame.origin,[0,0,z])
const det=([x,y],[u,v])=>x*v-y*u
const dot=([x,y],[u,v])=>x*u+y*v
const subtract=(p,q)=>p.map((v,j)=>v-q[j])
const spline=s=>s.profile[0][0].spline
for(const [i,[x,y]] of spline(a).ctrl.entries()){
  const c=Math.cos(1e-6),s=Math.sin(1e-6)
  assert(Math.hypot(...subtract([x*c-y*s,x*s+y*c],spline(b).ctrl[i]))<1e-13)
}

function section(s){
  assert.deepEqual(s.frame.x,[1,0,0])
  assert.deepEqual(s.frame.z,[0,0,1])
  const {ctrl,degree,knots}=spline(s)
  assert.equal(degree,3)
  assert(knots.every((v,i)=>v===i))
  assert.deepEqual(ctrl.slice(-3),ctrl.slice(0,3))
  const n=ctrl.length-3
  // Convex control polygon surrounding zero, traversed once.
  for(let i=0;i<n;i++){
    const p=ctrl[i],edge=subtract(ctrl[i+1],p)
    assert(det(p,ctrl[i+1])>0)
    for(let j=2;j<n;j++)assert(det(edge,subtract(ctrl[(i+j)%n],p))>0)
  }
  return Array.from({length:n},(_,i)=>{
    const [p,q,r,s]=ctrl.slice(i,i+4)
    const coeff=[ [1,4,1,0],[-3,0,3,0],[3,-6,3,0],[-1,3,-3,1] ]
      .map(w=>[0,1].map(j=>(w[0]*p[j]+w[1]*q[j]+w[2]*r[j]+w[3]*s[j])/6))
    const point=t=>[0,1].map(j=>coeff[0][j]+t*(coeff[1][j]+t*(coeff[2][j]+t*coeff[3][j])))
    const tangent=t=>[0,1].map(j=>coeff[1][j]+t*(2*coeff[2][j]+3*t*coeff[3][j]))
    function area(t){
      let sum=0
      for(let j=0;j<4;j++)for(let k=1;k<4;k++)
        sum+=k*det(coeff[j],coeff[k])*t**(j+k)/(j+k)
      return sum/2
    }
    return {point,tangent,area}
  })
}

const A=section(a), B=section(b)
// Solve C_a(t)=C_b(u) by reducing to the signed radial gap at fixed t.
// Both are convex and contain zero. Every ray has one boundary point.
function radial(p,other){
  const segment=other.find(s=>det(s.point(0),p)>=0 && det(p,s.point(1))>=0)
  assert(segment)
  let lo=0,hi=1
  for(let j=0;j<54;j++){
    const v=(lo+hi)/2
    if(det(segment.point(v),p)>0)lo=v
    else hi=v
  }
  const u=(lo+hi)/2,q=segment.point(u)
  assert(dot(q,p)>0)
  return {gap:dot(subtract(p,q),p)/Math.hypot(...p),u,segment,q}
}

function integrate(N){
  let area=0
  const roots=[]
  for(const s of A){
    const at=t=>radial(s.point(t),B)
    let low=0,prev=at(0).gap
    for(let j=1;j<=N;j++){
      const next=at(j/N).gap
      if(prev*next<0){
        let l=(j-1)/N,r=j/N
        for(let k=0;k<42;k++){
          const m=(l+r)/2
          if(at(m).gap*prev>0)l=m
          else r=m
        }
        const t=(l+r)/2,p=s.point(t)
        const {u,segment,q}=at(t)
        assert(Math.hypot(...subtract(p,q))<1e-11)
        const v=s.tangent(t),w=segment.tangent(u)
        const sine=Math.abs(det(v,w))/(Math.hypot(...v)*Math.hypot(...w))
        if(prev>0)area+=s.area(t)-s.area(low)
        // At an exit, subtract the integral up to the same point on B.
        // At an entry, add it. Use a common crossing for both pieces.
        area-=Math.sign(prev)*segment.area(u)
        roots.push({p,sine})
        low=t
      }
      prev=next
    }
    if(prev>0)area+=s.area(1)-s.area(low)
  }
  // Complete the backward integral on spans of B ending inside A.
  for(const s of B)if(radial(s.point(1),A).gap<0)area-=s.area(1)
  return {roots,area}
}
const full=A.reduce((sum,s)=>sum+s.area(1),0)
let previous
for(const N of [32,256]){
  const {roots,area:sliver}=integrate(N)
  assert.equal(roots.length,4)
  assert(roots.every(r=>r.sine>1.6e-7))
  assert(roots.some(({p})=>Math.hypot(...subtract(p,[4.106317,-3.068731]))<1e-6))
  const volume=full*z+sliver*(h-z)
  if(previous)assert(Math.abs(previous-volume)<1e-10)
  previous=volume
  console.log({N,sliver,volume,roots:roots.map(r=>r.p)})
}
const reverse=ops.find(op=>op.op==='b ∖ a')
assert.equal(reverse.outcome,'done')
console.log('Recorded reverse volume',reverse.volume)
