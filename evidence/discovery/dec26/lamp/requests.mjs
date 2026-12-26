// Audit supplied profile data only. No geometry creation or compiler calls.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'

// In a uniform cubic span no single basis function exceeds 2/3.
// Project onto a direction with a uniquely extreme control point.
// Its distance beyond the entire curve is at least (largest - second)/3.
function separation(points) {
  let best = 0
  for (const [x,y] of [[1,0],[0,1],[1,2],[2,-1],[-3,7],[-7,-3]]) {
    const values = points.map(([u,v]) => (u*x+v*y)/Math.hypot(x,y)).sort((a,b)=>b-a)
    best = Math.max(best,(values[0]-values[1])/3)
  }
  return best
}

const cache = new Map()
console.log('id,record,degree,spline_occurrences,minimum_control_separation_bound_mm')
for (const line of readFileSync('results/cases.csv','utf8').trim().split('\n')) {
  const row = line.split(',')
  if (row.at(-1) !== 'periodic control spline') continue
  const id = row[0], path = row[5]
  if (!cache.has(path)) cache.set(path,JSON.parse(readFileSync('results/'+path)).cases)
  const request = cache.get(path).find(x=>x.id===id)
  const splines = []
  JSON.stringify(request,(key,x)=>{
    if (key==='spline' && x?.ctrl) splines.push(x)
    return x
  })
  assert(splines.length>0)
  const degree = splines[0].degree
  const gaps = []
  for (const s of splines) {
    assert.equal(s.degree,degree)
    const n = s.ctrl.length-degree
    assert.equal(s.knots.length,n+2*degree+1)
    assert.deepEqual(s.ctrl.slice(n),s.ctrl.slice(0,degree))
    if (degree !== 3) continue
    assert(n>=4 && s.knots.every((v,i)=>i===0 || v-s.knots[i-1]===1))
    gaps.push(separation(s.ctrl.slice(0,n)))
  }
  const gap = gaps.length ? Math.min(...gaps) : ''
  console.log([id,path,degree,splines.length,gap].join(','))
}
