// Read-only test of when the supplied controls give equal station chords.
// Only evaluate the cardinal cubic basis at its knots. No CAD construction.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'

function check(s) {
  const n = s.ctrl.length - 3
  assert.equal(s.degree,3)
  assert.equal(s.knots.length,n+7)
  assert(s.knots.every((v,i)=>!i || v-s.knots[i-1]===1))
  assert.deepEqual(s.ctrl.slice(n),s.ctrl.slice(0,3))
  const q = s.ctrl.slice(0,n).map(([x,y],i)=>[
    (x+4*s.ctrl[i+1][0]+s.ctrl[i+2][0])/6,
    (y+4*s.ctrl[i+1][1]+s.ctrl[i+2][1])/6
  ])
  const lengths = q.map(([x,y],i)=>Math.hypot(x-q.at(i-1)[0],y-q.at(i-1)[1]))
  assert(Math.min(...lengths)>0)
  const ratio = Math.max(...lengths)/Math.min(...lengths)
  // Roundoff screen only. Verify regularity separately on every candidate.
  if (ratio < 1+1e-13) {
    assert.equal(n,8)
    const cx=(s.ctrl[0][0]+s.ctrl[4][0])/2
    const radius=s.ctrl[0][0]-cx
    assert(radius>0)
    const r=radius*(4+Math.SQRT2)/6
    for(let i=0;i<n;i++) {
      const a=i*Math.PI/4
      for (const [p,d] of [[s.ctrl[i],radius],[q.at(i-1),r]]) {
        assert(Math.hypot(p[0]-cx-d*Math.cos(a),p[1]-d*Math.sin(a))<1e-14)
      }
    }
    return {ratio,cx,radius,r,minX:cx-r}
  }
  return {ratio}
}

let count=0,other=0,nearest=Infinity
const cases=new Map(), hits=[]
for(const row of readFileSync('results/cases.csv','utf8').trim().split('\n')) {
  const fields=row.split(',')
  if(fields.at(-1)!=='periodic control spline') continue
  const id=fields[0], path=fields[5]
  if(!cases.has(path)) cases.set(path,JSON.parse(readFileSync('results/'+path)).cases)
  const input=cases.get(path).find(x=>x.id===id)
  const profiles=[]
  JSON.stringify(input,(k,v)=>{
    if(k==='spline' && v?.ctrl) profiles.push(v)
    return v
  })
  assert(profiles.length)
  if(profiles.every(v=>v.degree!==3)) {other++; continue}
  count++
  const measures=profiles.map(check)
  if(measures.every(m=>m.r)) {
    const first=measures[0]
    assert(measures.every(m=>m.cx===first.cx && m.r===first.r))
    assert.equal(first.minX>0,id.startsWith('tangent-to-axis-'))
    hits.push({id,path,...first})
  } else {
    assert(measures.every(m=>!m.r))
    nearest=Math.min(nearest,...measures.map(m=>m.ratio))
  }
}
assert.equal(count,141)
assert.equal(other,11)
assert.equal(hits.length,5)
assert(nearest>1.07)
console.log(JSON.stringify({count,other,nearest,hits},null,2))
