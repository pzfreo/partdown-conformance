// Traverse the publisher's face bounds. No compiler invocation.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
function blob(root,name,sha){
  const b=readFileSync(join(root,name))
  assert.equal(createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex'),sha)
  return b.toString()
}
const source=blob(process.argv[2],'ba_05.part.txt','4a6c7f64a9e3dfcc9a302a7c5081a2a35428e977')
const map=JSON.parse(blob(process.argv[3],'parts.json','c342a53c038dd8fd0288da0731ca93d4351363d3'))
assert.equal(map['NV-BA-05'].file,'ba_05')
assert(source.startsWith('partdown 2') && source.split('\n')[32].includes('spin(bore, count: 8, about: z)'))
const data=blob(process.argv[3],'NV-BA-05_Crown_hinge_plate.step','0843ecebdd855ab5952a9baeeb5f03b1d72b3dad')
assert(data.includes("PRODUCT('NV-BA-05'") && data.includes('SI_UNIT(.MILLI.,.METRE.)'))
const rows=new Map()
for(const [,id,t,s] of data.matchAll(/^#(\d+)=([A-Z_0-9]+)\((.*)\);$/gm)){
  rows.set(id,{id,t,s,refs:[...s.matchAll(/#(\d+)/g)].map(m=>m[1])})
}
function row(id,type){
  const e=rows.get(id)
  assert.equal(e.t,type)
  return e
}
const xyz=id=>rows.get(id).s.match(/\(([^()]+)\)/)[1].split(',').map(Number)
const dot=(a,b)=>a.reduce((sum,v,i)=>sum+v*b[i],0)
function axis(e){
  const [p,n]=row(e.refs[0],'AXIS2_PLACEMENT_3D').refs
  return [xyz(p),xyz(n)]
}
const close=(a,b)=>assert(Math.abs(a-b)<1e-7,a+' differs from '+b)
const count=Array(8).fill(0)
const result=[]
for(const face of rows.values()){
  if(face.t!=='ADVANCED_FACE')continue
  const surface=rows.get(face.refs.at(-1))
  if(surface.t!=='CYLINDRICAL_SURFACE'||+surface.s.split(',').at(-1)!==1.05)continue
  assert(face.s.endsWith('.F.'))
  const [p,n]=axis(surface)
  const k=(Math.round(Math.atan2(p[0]-dot(p,n)*n[0],-p[1]+dot(p,n)*n[1])*4/Math.PI)+8)%8
  const a=k*Math.PI/4,u=[Math.cos(a),Math.sin(a),0],v=[-u[1],u[0],0]
  close(Math.abs(dot(n,u)),1)
  const ends=face.refs.slice(0,-1).map(bound=>{
    const loop=row(row(bound,'FACE_BOUND').refs[0],'EDGE_LOOP')
    assert.equal(loop.refs.length,1)
    const edge=row(row(loop.refs[0],'ORIENTED_EDGE').refs[0],'EDGE_CURVE')
    assert.equal(edge.refs[0],edge.refs[1])
    const circle=row(edge.refs[2],'CIRCLE')
    close(+circle.s.split(',').at(-1),1.05)
    const [q,b]=axis(circle)
    close(Math.abs(dot(b,u)),1)
    close(dot(q,v),-40.5)
    close(q[2],23)
    return +dot(q,u).toFixed(9)
  }).sort((a,b)=>a-b)
  assert.deepEqual(ends,ends[0]<0?[-8.35,-5.35]:[5.35,8.35])
  count[k]++
  result.push([k*45,face.id,surface.id,...ends])
}
assert.deepEqual(count,Array(8).fill(2))
assert.equal(new Set(result.map(([a,,,x])=>a+','+x)).size,16)
console.log('degrees,face,surface,start_mm,end_mm')
for(const r of result.sort((a,b)=>a[0]-b[0]||a[3]-b[3]))console.log(r.join(','))
