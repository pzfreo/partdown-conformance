// Read-only diagnosis of the three frozen B17 misses. Run from the repository root.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {gunzipSync} from 'node:zlib'
import {createHash} from 'node:crypto'
const read=p=>readFileSync(new URL(p,import.meta.url))
const report=JSON.parse(gunzipSync(read('../report.json.gz')))
const misses=report.cases.filter(c=>c.family==='lofts-equal-sections' && c.outcome==='fail')
assert.equal(misses.length,3)
const close=(a,b,t=1e-7)=>assert(Math.abs(a-b)<t,`${a} vs ${b}`)
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)

function inspect(c,call){
  const base=c.id+'/'+call
  const bytes=gunzipSync(read(base+'.step.gz'))
  const saved=JSON.parse(read(base+'.json'))
  assert.equal(createHash('sha256').update(bytes).digest('hex'),saved.sha256)
  const log=readFileSync(join(process.argv[2],c.id+'-'+call+'.log'),'utf8')
  const rows=new Map()
  for(const [,id,s] of bytes.toString().matchAll(/^#(\d+)=(.*);$/gm)){
    rows.set(id,{s,refs:[...s.matchAll(/#(\d+)/g)].map(m=>m[1])})
  }
  const get=(id,type)=>{
    const row=rows.get(id)
    assert(row.s.startsWith(type+'('))
    return row.refs
  }
  const {origin,z}=c.a.frame
  const height=id=>{
    const s=rows.get(id).s
    const p=s.match(/^CARTESIAN_POINT\('',\(([^)]+)\)\)$/)[1].split(',').map(Number)
    return dot(p.map((x,i)=>x-origin[i]),z)
  }
  const faces=[]
  for(const [,index,area,id] of log.matchAll(/^  face (\d+) mass Some\(\[([^,]+),.*source Some\(Source \{ entity: (\d+), instance: 0 \}\)/gm)){
    const refs=get(id,'ADVANCED_FACE'),surface=refs.at(-1)
    const f={index:+index,area:+area,id,surface,label:rows.get(id).s.split("'")[1]}
    faces.push(f)
    const support=rows.get(surface)
    if(!support.s.includes('B_SPLINE_SURFACE(2,1,'))continue
    const weights=support.s.match(/RATIONAL_B_SPLINE_SURFACE\((.*?)\) REPRESENTATION_ITEM/)[1]
    const nums=weights.replace(/[()]/g,'').split(',').map(Number)
    assert.equal(nums.length,6)
    assert(nums.every(w=>w>0))
    assert.equal(support.refs.length,6)
    const poles=support.refs.map(height)
    const vertices=new Set()
    for(const bound of refs.slice(0,-1)){
      const [loop]=get(bound,'FACE_OUTER_BOUND')
      for(const use of get(loop,'EDGE_LOOP')){
        const [edge]=get(use,'ORIENTED_EDGE')
        for(const v of get(edge,'EDGE_CURVE').slice(0,2))vertices.add(v)
      }
    }
    const ends=[...vertices].map(v=>height(get(v,'VERTEX_POINT')[0]))
    f.min=Math.min(...poles)
    f.max=Math.max(...poles)
    f.low=Math.min(...ends)
    f.high=Math.max(...ends)
    f.gap=Math.max(0,f.min-f.low,f.high-f.max)
  }
  close(faces.reduce((s,f)=>s+f.area,0),saved.quiddity[1])
  return {faces,mass:saved.quiddity}
}
console.log('id,union_face,import_face,union_surface,import_surface,union_min,union_max,vertex_min,vertex_max,import_min,import_max,union_area,import_area,exact_patch,exact_total')
for(const c of misses){
  const {height:h,profile}=c.a
  const arcs=profile[0].filter(s=>s.arc).map(s=>s.arc)
  assert.equal(arcs.length,4)
  const {radius:r,center:[x,y]}=arcs[0]
  for(const a of arcs){
    close(a.radius,r)
    close(Math.abs(a.sweep),Math.PI/2)
    close(Math.abs(a.center[0]),Math.abs(x))
    close(Math.abs(a.center[1]),Math.abs(y))
  }
  const w=2*(Math.abs(x)+r),d=2*(Math.abs(y)+r),t=h/2+1
  const F=w*d-(4-Math.PI)*r*r,P=2*(w+d)+(2*Math.PI-8)*r
  const V=800*t+3*F*h/4,A=1600+120*t+F+3*P*h/4-d*h/2
  const before=inspect(c,'0003'),after=inspect(c,'0012')
  const affected=before.faces.filter(f=>f.gap>1e-7)
  close(before.mass[0],V)
  close(after.mass[0],V)
  close(after.mass[1],A)
  assert(before.mass[1]<A-1)
  assert.equal(before.faces.length,after.faces.length)
  assert(affected.length>0)
  assert(!after.faces.some(f=>f.gap>1e-7))
  const areaLoss=affected.reduce((s,f)=>s+Math.PI*r*h/4-f.area,0)
  close(areaLoss,A-before.mass[1])
  for(const f of before.faces){
    const g=after.faces.find(x=>x.index===f.index)
    assert.equal(f.label,g.label)
    if(!affected.includes(f))close(f.area,g.area)
  }
  for(const f of affected){
    const g=after.faces.find(x=>x.index===f.index)
    close(f.low,h/2)
    close(f.high,h)
    close(f.min,h/2)
    close(g.min,h/2)
    close(g.max,h)
    close(g.low,h/2)
    close(g.high,h)
    close(g.area,Math.PI*r*h/4)
    console.log([c.id,f.id,g.id,f.surface,g.surface,f.min,f.max,f.low,f.high,g.min,g.max,f.area,g.area,Math.PI*r*h/4,A].join(','))
  }
}
