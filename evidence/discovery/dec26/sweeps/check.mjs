// Input-only invariants for the open sweep requests. No models or samples.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'

function profileName(profile) {
  assert.equal(profile.length,1)
  const [loop] = profile
  if (loop.length===1) {
    const {center,sweep,radius} = loop[0].arc
    assert(radius>0 && Math.abs(sweep)===2*Math.PI)
    return center.every(x=>x===0) ? 'centred disc' : 'offset disc'
  }
  assert.equal(loop.length,8)
  assert(loop.every((s,i)=>i%2 ? s.line : s.arc))
  return 'four lines and arcs'
}

// For a clamped cubic the first span uses P0 through P3. The first
// off-axis pair must be linearly independent in the transverse plane.
function spine({degree,knots,ctrl}) {
  assert.equal(degree,3)
  assert.equal(knots.length,ctrl.length+4)
  assert.deepEqual(knots.slice(0,4),[0,0,0,0])
  assert.deepEqual(knots.slice(-4),[1,1,1,1])
  assert(knots.slice(4,-3).every((x,i)=>x>knots[i+3]))
  assert.deepEqual(ctrl[0],[0,0,0])
  assert.deepEqual(ctrl[1].slice(0,2),[0,0])
  const dz = Math.min(...ctrl.slice(1).map((p,i)=>p[2]-ctrl[i][2]))
  assert(dz>0)
  const [[x,y],[u,v]] = ctrl.slice(2,4)
  const det = x*v-y*u
  assert(Math.abs(det)>1e-6 && Math.abs(det)>1e-10*(Math.abs(x*v)+Math.abs(y*u)))
  return [ctrl.length,dz,det]
}

const records = new Map()
const gaps = new Set(['no direct sweep_path constructor','sweep needs separate bend radii'])
console.log('id,record,operation,section,twist_rad,controls,min_z_step_mm,xy_det_mm2,r1_mm,r2_mm,curvature_difference_per_mm')
for (const line of readFileSync('results/cases.csv','utf8').trim().split('\n')) {
  const fields = line.split(',')
  if (!gaps.has(fields.at(-1))) continue
  const id=fields[0], file=fields[5]
  if (!records.has(file)) records.set(file,JSON.parse(readFileSync('results/'+file)).cases)
  const request = records.get(file).find(c=>c.id===id)
  const sweeps = new Map()
  function visit(x) {
    if (!x || typeof x!=='object') return
    if (x.kind==='sweep_path' || x.kind==='sweep') sweeps.set(JSON.stringify(x),x)
    else Object.values(x).forEach(visit)
  }
  visit(request)
  assert.equal(sweeps.size,1)
  const [{kind,path,profile,twist}] = sweeps.values()
  const row = [id,file,fields[9],profileName(profile)]
  if (kind==='sweep_path') {
    assert(Number.isFinite(twist))
    row.push(twist,...spine(path),'','','')
  } else {
    const bends = path.filter(s=>s.arc).map(s=>s.arc)
    assert.equal(bends.length,2)
    assert(bends.every(b=>b.radius>0 && Math.abs(b.angle)>0))
    const [r,s] = bends.map(b=>b.radius)
    assert(r!==s)
    row.push('','','','',r,s,Math.abs(1/r-1/s))
  }
  console.log(row.join(','))
}
