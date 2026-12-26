// Inspect only the two pinned Springcraft records. No geometry generation.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const read = path => JSON.parse(readFileSync(path))
const tau = 2*Math.PI
const records = ['pilot104','round104'].flatMap(batch=>
  read('results/'+batch+'/record.json').cases.map(c=>[batch,c]))
const gaps = new Set(['raw multi-loop constructor input','arc sweep cannot be preserved'])
console.log('id,batch,constructor,profile,scale_mm')
for (const [batch,c] of records) {
  const index = read('suite/cases/'+c.id+'/index.json')
  if (!gaps.has(index.unsupported)) continue
  assert.equal(c.result,'unsupported')
  assert.equal(index.request,'make')
  assert.deepEqual(index.programs_and_springcraft_alternatives,{})
  const {kind,profile}=c.a
  assert(['extrude','revolve'].includes(kind))
  const [outer,inner]=profile
  let label,scale
  if (inner) assert.equal(index.unsupported,"raw multi-loop constructor input")
  if (!inner) {
    assert.equal(index.unsupported,"arc sweep cannot be preserved")
    assert.equal(profile.length,1)
    const [{arc},{line}]=outer
    scale=arc.radius
    assert.equal(outer.length,2)
    assert.equal(arc.start,0)
    assert.equal(arc.sweep,1.25*tau)
    const [x,y]=arc.center
    assert.deepEqual(line,[[x,y+scale],[x+scale,y]])
    label='450 degree arc'
  } else if (outer[0].arc) {
    assert.equal(profile.length,2)
    assert.equal(outer.length,1)
    const {center:[x,y],radius,sweep}=outer[0].arc
    assert.equal(sweep,tau)
    assert.equal(inner.length,4)
    scale=radius/5
    // Strictly opposite signs on the adjacent spans certify crossings.
    const sides=inner.map(({conic:{a:[u,v],b,w}},i)=>{
      assert.deepEqual(b,inner[(i+1)%4].conic.a)
      assert(w>0)
      return Math.sign(Math.hypot(u-x,v-y)-radius)
    })
    assert.deepEqual(sides,[1,-1,-1,-1])
    label='ellipse crossing circle'
  } else {
    assert.equal(profile.length,2)
    assert.equal(inner.length,1)
    const {center:[u,v],radius,sweep}=inner[0].arc
    assert.equal(sweep,-tau)
    const [x,y]=outer[0].line[0], [r,t]=outer[2].line[0]
    assert.deepEqual(outer.map(s=>s.line),[
      [[x,y],[r,y]],[[r,y],[r,t]],[[r,t],[x,t]],[[x,t],[x,y]]])
    if (u-radius>r && v-radius>t) {
      label='outside hole'
      scale=r-x
    } else {
      assert(u===r && v===t && radius<Math.min(r-x,t-y))
      label='circle crossing corner'
      scale=radius
    }
  }
  assert(scale>0)
  console.log([c.id,batch,kind,label,scale].join(','))
}
