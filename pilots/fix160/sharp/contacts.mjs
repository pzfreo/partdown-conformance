import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {wall,cross,det,norm} from '../joins/offset.mjs'

const read=name=>readFileSync(new URL(name,import.meta.url))
const cases=JSON.parse(gunzipSync(read('../remaining.json.gz'))).cases.filter(c=>
  c.family.endsWith('spline-walls-at-a-sharp-corner') && c.outcome==='unsupported')
assert.equal(cases.length,8)
for(const c of cases){
  const pocket=c.family.startsWith('fillet')
  assert.equal(c.a.op,pocket?'difference':'union')
  assert.equal(c.a.b.op,'intersection')
  const z=pocket?-4:-1
  const A=wall(c.a.b.a,z),B=wall(c.a.b.b,z)
  const src=read('../../../suite/cases/'+c.id+'/step-01.part').toString()
  const edit=src.trim().split('\n').at(-2)
  const r=Number(edit.match(/, ([\d.]+)\)$/)[1])
  assert(r>=.5&&r<=1.5)
  assert.equal(edit.match(/edges\(near:/g).length,2)
  for(const [t,u] of [[7.94,1.54],[1.54,7.94]]){
    const [i,j]=cross(A,B,t,u,0)
    const [p,q]=cross(A,B,i,j,pocket?-r:r)
    const a=A(i).v,b=B(j).v
    const turn=Math.asin(Math.abs(det(a,b))/(norm(a)*norm(b)))*180/Math.PI
    const changed=[i,j].filter((x,k)=>Math.floor(x)!==Math.floor([p,q][k])).length
    assert.equal(changed,pocket?0:1)
    console.log(c.id,r,turn.toFixed(5),[i,j,p,q].map(v=>v.toFixed(6)))
  }
}
