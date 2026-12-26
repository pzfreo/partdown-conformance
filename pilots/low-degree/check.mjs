// Compare emitted profile stations with closed forms, independently of de Boor.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
const read=name=>readFileSync(new URL(name,import.meta.url))
const report=JSON.parse(gunzipSync(read('report.json.gz')))
const frozen=JSON.parse(gunzipSync(read('../../results/frozen/report.json.gz')))
for(const key of ['suite','contract','kernel','stand_ins','tolerance','unsupported']){
  assert.deepEqual(report[key],frozen[key])
}
const original=frozen.cases.filter(c=>c.family==='spline-prisms-low-degree')
const ids=read('selection.ids').toString().trim().split('\n')
assert.deepEqual(ids,original.map(c=>c.id))
assert.deepEqual(ids,report.cases.map(c=>c.id))
const counts=[0,0,0]
const close=(a,b)=>assert(Math.abs(a-b)<1e-13, [a,b].join(' vs '))
for(const [i,c] of report.cases.entries()){
  assert.equal(original[i].outcome,'unsupported')
  for(const key of ['a','b','test','family'])assert.deepEqual(c[key],original[i][key])
  assert.equal(c.outcome,'pass')
  assert.equal(c.result,'1e-7')
  assert.equal(c.checks.length,28)
  assert(c.checks.every(v=>v.ok))
  const {degree:d,knots,ctrl:p}=c.a.profile[0][0].spline
  assert.equal(c.a.kind,'extrude')
  assert.equal(c.a.height,5)
  assert.equal(p.length,48+d)
  assert.deepEqual(p.slice(48),p.slice(0,d))
  assert.equal(knots.length,49+2*d)
  const uneven=knots[2]===3
  assert(knots.every((k,j)=>k===(uneven?Math.floor(j*1.5):j)))
  for(const [j,[x,y]] of p.entries()){
    close(x,3*Math.cos(j*Math.PI/24))
    close(y,3*Math.sin(j*Math.PI/24))
  }
  const src=read('../../suite/cases/'+c.id+'/a.part').toString()
  const body=src.split('loop0_0_0 = ')[1].split('\n  }')[0]
  const pairs=[...body.matchAll(/\[([-+\d.eE]+), ([-+\d.eE]+)\]/g)].map(m=>m.slice(1).map(Number))
  if(d===1){
    counts[Number(uneven)]++
    assert(body.startsWith('polygon(['))
    assert.deepEqual(pairs,p.slice(0,48))
  }else{
    assert.equal(d,2)
    assert(!uneven)
    counts[2]++
    assert(body.startsWith('path('))
    assert.equal(body.match(/spline\(/g).length,48)
    assert.equal(pairs.length,97)
    for(let j=0;j<48;j++)for(let k=0;k<2;k++){
      const [a,b,e]=p.slice(j,j+3).map(q=>q[k])
      close(pairs[2*j][k],(a+b)/2)
      close(pairs[2*j+1][k],(a+6*b+e)/8)
      close(pairs[2*j+2][k],(b+e)/2)
    }
  }
  const h=Math.PI/48
  const area=d===1?24*9*Math.sin(2*h):
    24*9*Math.cos(h)**2*Math.sin(2*h)+32*9*Math.cos(h)*Math.sin(h)**3
  assert(Math.abs(c.ops.find(op=>op.op==='a').volume-area*5)<1e-9)
}
assert.deepEqual(counts,[3,3,3])
console.log('Nine passes verified, 252 judge checks. All input stations verified.')
