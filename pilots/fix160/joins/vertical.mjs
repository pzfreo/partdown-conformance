// Contact positions on the intersecting prism walls. No compile or scoring.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
const read=name=>readFileSync(new URL(name,import.meta.url))
const cases=["pilot","remaining"].flatMap(name=>JSON.parse(gunzipSync(read("../"+name+".json.gz"))).cases)
  .filter(c=>c.outcome==='unsupported' && c.family.endsWith('-spline-against-spline'))
assert.equal(cases.length,5)
import {sub,det,norm,wall,cross} from './offset.mjs'
function closestSeed(curve,p){
  let best=Infinity,t
  for(let k=0;k<100;k++){
    const d=norm(sub(curve(k/10).p,p))
    if(d<best){t=k/10;best=d}
  }
  return t
}
function setback(curve,t,sign,p){
  let a=0,b=.5
  for(let k=0;k<56;k++){
    const m=(a+b)/2
    if(norm(sub(curve(t+sign*m).p,p))<1)a=m
    else b=m
  }
  const u=t+sign*a
  assert(Math.abs(norm(sub(curve(u).p,p))-1)<1e-10)
  return u
}
for(const c of cases){
  assert.equal(c.a.op,'intersection')
  const A=wall(c.a.a),B=wall(c.a.b)
  const src=read('../../../suite/cases/'+c.id+'/step-01.part').toString()
  const edit=src.trim().split('\n').at(-2)
  const [,point]=edit.match(/edges\(near: (\[.*?\])\), 1\)$/)
  const p=JSON.parse(point)
  const [i,j]=cross(A,B,closestSeed(A,p),closestSeed(B,p),0)
  assert(norm(sub(A(i).p,p))<1e-10)
  const sign=Math.sign(det(B(j).v,A(i).v))
  const [u,v]=c.family.startsWith('fillet')?cross(A,B,i,j,1)
    :[setback(A,i,sign,p),setback(B,j,-sign,p)]
  assert((u-i)*sign>0 && (v-j)*sign<0)
  assert.equal([i,j].filter(t=>Math.floor(t)===7).length,1)
  const first=i>j
  assert.equal(Math.floor(first?u:v),8)
  const {ctrl}=(first?c.a.a:c.a.b).profile[0][0].spline
  const jump=[0,1].map(d=>[1,-4,6,-4,1].reduce((s,w,k)=>s+w*ctrl[7+k][d],0))
  const tangent=(first?A:B)(8).v
  const delta=det(tangent,jump)/norm(tangent)**4
  assert(Math.abs(delta)>1e-5)
  console.log(c.id,[i,j,u,v].map(t=>t.toFixed(8)),delta)
}
