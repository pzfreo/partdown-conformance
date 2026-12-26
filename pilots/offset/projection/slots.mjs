// Check the three coordinate-plane projections of the original slot outline.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const rows=readFileSync('results/face-offsets.csv','utf8').trim().split('\n')
const slots=rows.filter(r=>r.endsWith(',fill slot'))
assert.equal(slots.length,10)
let short=0
for(const row of slots){
  const id=row.split(',')[0]
  const source=readFileSync('suite/cases/'+id+'/base.part','utf8')
  const points=[...source.matchAll(/\[([\d.]+), ([\d.]+)\]/g)].map(m=>m.slice(1).map(Number))
  const [,[w],[,h],[b],[,floor],[a]]=points
  assert.deepEqual(points,[[0,0],[w,0],[w,h],[b,h],[b,floor],[a,floor],[a,h],[0,h]])
  const d=Number(source.match(/extrude\(plan0_0, ([\d.]+)/)[1])
  assert(0<a && a<b && b<w && 0<floor && floor<h)
  assert(d>floor,id) // XZ projection includes the missing notch
  if(h>w)short++
  else assert(Math.max(a,floor)<Math.min(b,h),id) // YZ also crosses the notch
}
console.log(slots.length,'slots,',short,'with wall height beyond the YZ mask width')
