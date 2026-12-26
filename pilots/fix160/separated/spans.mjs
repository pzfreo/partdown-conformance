// Compare the two spline walls identified by each convergence diagnostic.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
const read=name=>readFileSync(new URL(name,import.meta.url))
const cases=JSON.parse(gunzipSync(read('../remaining.json.gz'))).cases
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0)
const cross=(a,b)=>a.map((_,i)=>a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3])
const selected=cases.filter(c=>c.family==='spline-prisms'&&c.why?.includes('numerical failure: intersection'))
assert.equal(selected.length,6)
for(const c of selected){
  const reverse=c.why.startsWith('b ∩ a')
  const program=reverse?'reverse-intersection':c.why.startsWith('a ∪ b')?'union':'moved-intersection'
  const source=read('../../../suite/cases/'+c.id+'/'+program+'.part').toString()
    .replace('xy(0)','place(origin: [0,0,0], z: [0,0,1], x: [1,0,0])')
  const frames=[...source.matchAll(/place\(origin: (\[.*?\]), z: (\[.*?\]), x: (\[.*?\])\)/g)]
    .map(m=>m.slice(1).map(v=>JSON.parse(v)))
  const normal=cross(frames[0][1],frames[1][1])
  const n=normal.map(v=>v/Math.hypot(...normal))
  const faces=[...c.why.matchAll(/extrusion face (\d+) of solid 0 of input (\d+) about \((.*?)\)/g)]
  assert.equal(faces.length,2)
  const intervals=faces.map(([,face,index,location])=>{
    const [o,z,x]=frames[index],y=cross(z,x)
    const {degree,ctrl,knots}=((index==='0')!==reverse?c.a:c.b).profile[0][0].spline
    assert.equal(degree,3)
    assert(knots.every((v,i)=>v===i))
    const projected=ctrl.map(([u,v])=>dot(n,o)+u*dot(n,x)+v*dot(n,y))
    const span=Number(face)-2
    const [a,b,d,e]=projected.slice(span,span+4)
    // Uniform cubic span in the Bernstein basis.
    const controls=[(a+4*b+d)/6,(2*b+d)/3,(b+2*d)/3,(b+4*d+e)/6]
    const lo=Math.min(...controls),hi=Math.max(...controls)
    const witness=dot(n,JSON.parse('['+location+']'))
    assert(lo<witness&&witness<hi)
    return [lo,hi]
  })
  const [[l,h],[u,v]]=intervals
  console.log(c.id,intervals.flat().map(x=>x.toFixed(6)),Math.max(0,l-v,u-h))
}
