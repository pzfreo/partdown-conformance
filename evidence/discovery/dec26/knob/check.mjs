// Compare the two seam curves of the published Knob to four-point interpolation.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'

const data=readFileSync(process.argv[2])
assert.equal(createHash('sha1').update('blob '+data.length+'\0').update(data).digest('hex'),
  'b14b45253fcba6ce0be103868461290e0e8f0672')
const rows=new Map([...data.toString().matchAll(/^#(\d+)=(.*);$/gm)].map(m=>[+m[1],m[2]]))
function row(id,type){
  const s=rows.get(id)
  assert(s.startsWith(type+'('),id)
  return s
}
const refs=(id,type)=>[...row(id,type).matchAll(/#(\d+)/g)].map(m=>+m[1])
assert(row(21352,'PRODUCT').startsWith("PRODUCT('Knob',"))
assert(rows.get(21357).includes('SI_UNIT(.MILLI.,.METRE.)'))
const chain=[[21363,'SHAPE_DEFINITION_REPRESENTATION'],[21356,'PRODUCT_DEFINITION_SHAPE'],
  [21355,'PRODUCT_DEFINITION'],[21353,'PRODUCT_DEFINITION_FORMATION'],[21352,'PRODUCT']]
for(let i=1;i<chain.length;i++)assert(refs(...chain[i-1]).includes(chain[i][0]))
assert(refs(...chain[0]).includes(21364))
assert(refs(21364,'ADVANCED_BREP_SHAPE_REPRESENTATION').includes(21571))
const [shell]=refs(21571,'MANIFOLD_SOLID_BREP')
const seams=[]
for(const face of refs(shell,'CLOSED_SHELL')){
  if(![21539,21546].includes(face))continue
  const [bound]=refs(face,'ADVANCED_FACE')
  const [loop]=refs(bound,'FACE_OUTER_BOUND')
  for(const edge of refs(loop,'EDGE_LOOP')){
    const [e]=refs(edge,'ORIENTED_EDGE')
    const curve=refs(e,'EDGE_CURVE')[2]
    if(rows.get(curve).startsWith('B_SPLINE_CURVE_WITH_KNOTS'))seams.push(curve)
  }
}
assert.deepEqual(seams.sort(),[21488,21488,21508,21508])

// Independent source stations in (radius, height), including the preceding line end.
const p=[[6,0],[7.6,7],[6.4,14],[7,18]]
const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]))
function parameters(alpha){
  const h=p.slice(1).map((q,i)=>dist(q,p[i])**alpha)
  return h.reduce((t,d)=>[...t,t.at(-1)+d/h[0]],[0])
}
function interpolate(t,u){
  return [0,1].map(k=>p.reduce((sum,q,i)=>sum+q[k]*t.reduce((w,v,j)=>
    i===j?w:w*(u-v)/(t[i]-v),1),0))
}
for(const id of new Set(seams)){
  const type='B_SPLINE_CURVE_WITH_KNOTS'
  const m=row(id,type).match(/^B_SPLINE_CURVE_WITH_KNOTS\('',3,\([#0-9,]+\),\.UNSPECIFIED\.,\.F\.,\.F\.,\(4,3,3,4\),\(([^)]+)\),/)
  assert(m)
  const knots=m[1].split(',').map(Number)
  assert(dist(knots,parameters(0.5))<1e-12)
  const sign=id===21488?1:-1
  const poles=refs(id,type).map(n=>{
    const [x,y,z]=row(n,'CARTESIAN_POINT').match(/\(([^()]+)\)/)[1].split(',').map(Number)
    assert(Math.abs(y+sign*Math.sqrt(3)*x)<1e-12)
    return [-2*x,z]
  })
  assert.equal(poles.length,10)
  for(const alpha of [0,0.5,1]){
    const t=parameters(alpha)
    let max=0
    for(let i=0;i<3;i++)for(const u of [0,1/3,2/3,1]){
      const v=1-u
      const actual=[0,1].map(k=>[v**3,3*v*v*u,3*v*u*u,u**3].reduce(
        (sum,w,j)=>sum+w*poles[3*i+j][k],0))
      max=Math.max(max,dist(actual,interpolate(t,v*t[i]+u*t[i+1])))
    }
    console.log({id,alpha,max})
    assert(alpha===0.5?max<1e-12:max>0.01)
  }
}
