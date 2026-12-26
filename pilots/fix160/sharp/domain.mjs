// STEP support-domain audit on the unedited compiler output.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const read=name=>readFileSync(new URL(name,import.meta.url))
const data=read('one.step')
const row=read('measurements.csv').toString().split('\n').find(r=>r.startsWith('one.part,'))
assert.equal(createHash('sha256').update(data).digest('hex'),row.split(',')[3])
const rows=new Map([...data.toString().matchAll(/^#(\d+)=(.*);$/gm)].map(m=>[+m[1],m[2]]))
function entity(i,type){
  const v=rows.get(i)
  assert(v.startsWith(type+'('))
  return v
}
const refs=(i,type)=>[...entity(i,type).matchAll(/#(\d+)/g)].map(m=>+m[1])
const point=i=>entity(i,'CARTESIAN_POINT').split('(').at(-1).split(')')[0].split(',').map(Number)
for(const [i,type,j] of [[489,'CLOSED_SHELL',481],[481,'ADVANCED_FACE',480],
  [480,'FACE_OUTER_BOUND',479],[479,'EDGE_LOOP',477],[477,'ORIENTED_EDGE',476],
  [476,'EDGE_CURVE',401],[401,'VERTEX_POINT',400],[476,'EDGE_CURVE',475],
  [475,'SURFACE_CURVE',468],[468,'PCURVE',467],[467,'DEFINITIONAL_REPRESENTATION',466],
  [466,'LINE',463],[468,'PCURVE',49],[481,'ADVANCED_FACE',49],[48,'VECTOR',16]]){
  assert(refs(i,type).includes(j))
}
assert.deepEqual(refs(49,'SURFACE_OF_LINEAR_EXTRUSION'),[47,48])
assert.equal(entity(16,'DIRECTION'),"DIRECTION('',(0.0,0.0,1.0))")
const type='B_SPLINE_CURVE_WITH_KNOTS'
const x=refs(47,type).map(i=>point(i)[0])
const knots=entity(47,type).match(/,3,.*\.F\.,\.F\.,\(4,4\),\(0.0,([\d.]+)\)/)
const limit=Number(knots[1]),[u]=point(463)
assert(u>4.99*limit)
assert(Math.min(...x)===3 && Math.max(...x)===5)
assert.deepEqual(point(400),[-5,0,4])
console.log({x,limit,u,vertex:point(400)})
