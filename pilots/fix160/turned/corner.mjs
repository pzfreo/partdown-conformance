// Local geometry of the point rejected in corner.part.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const src = readFileSync(new URL('corner.part',import.meta.url),'utf8')
const [P,Q]=src.split('\n').filter(l=>l.includes('path('))
  .map(l=>[...l.matchAll(/\[[-.\d,]+\]/g)].map(m=>JSON.parse(m[0])))
assert.deepEqual(P.slice(0,4),Q.slice(0,4))
const left=P.pop(),right=Q.pop()
const lengths=P.slice(1).map(([x,y],i)=>Math.sqrt(Math.hypot(x-P[i][0],y-P[i][1])))
const t=[0]
for(const l of lengths)t.push(t.at(-1)+l)
const knots=t.map(v=>v/t.at(-1))
const coeff=Array.from({length:4},()=>[0,0])
for(let i=0;i<4;i++){
  let p=[1]
  for(let j=0;j<4;j++)if(j!==i){
    p=Array.from({length:p.length+1},(_,k)=>((p[k-1]??0)-knots[j]*(p[k]??0))/(knots[i]-knots[j]))
  }
  p.forEach((w,k)=>P[i].forEach((v,d)=>coeff[k][d]+=w*v))
}
const c=0.9999999999995,s=1e-6
const rotate=([x,y])=>[c*x-s*y,s*x+c*y]
const det=([x,y],[u,v])=>x*v-y*u
const diff=([x,y],[u,v])=>[x-u,y-v]
const norm=p=>Math.hypot(...p)
const C=u=>[0,1].map(j=>coeff[0][j]+u*(coeff[1][j]+u*(coeff[2][j]+u*coeff[3][j])))
const D=u=>[0,1].map(j=>coeff[1][j]+u*(2*coeff[2][j]+3*u*coeff[3][j]))
const bezier=[P[0],P[0].map((x,j)=>x+D(0)[j]/3),P[3].map((x,j)=>x-D(1)[j]/3),P[3]]
for(const apex of [left,right]){
  const poly=[...bezier,apex]
  for(let i=0;i<5;i++)for(let k=2;k<5;k++){
    assert(det(diff(poly[(i+1)%5],poly[i]),diff(poly[(i+k)%5],poly[i]))>0)
  }
}
let u=.976,v=.975998
for(let i=0;i<12;i++){
  const delta=diff(rotate(C(v)),C(u)),a=D(u),b=rotate(D(v))
  u+=det(delta,b)/det(a,b)
  v+=det(delta,a)/det(a,b)
}
const p=C(u),a=D(u),b=rotate(D(v))
const sine=det(a,b)/(norm(a)*norm(b))
assert(u>0&&u<1&&v>0&&v<1)
assert(norm(diff(p,rotate(C(v))))<1e-12)
assert(norm(diff(p,[4.103006,-3.071011]))<1e-6)
assert(Math.abs(sine)>1e-7)
console.log({knots,u,v,p,sine})
