// Audit the six separate follow-up marks, preserving the frozen denominator.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'

const read=p=>readFileSync(new URL(p,import.meta.url),'utf8')
const json=p=>JSON.parse(gunzipSync(readFileSync(new URL(p+'.json.gz',import.meta.url))))
const original=json('../../../results/frozen/report')
const tips=original.cases.filter(c=>c.outcome==='unsupported'&&c.family==='paraboloid-tips')
const ids=path=>read(path+'.ids').trim().split('\n')
assert.equal(tips.length,6)
assert.deepEqual(ids('all'),tips.map(c=>c.id))
assert.deepEqual([...ids('pilot'),...ids('remaining')].sort(),ids('all'))

function verifyPath(part){
  const [u,v,end]=JSON.parse(part.match(/spline\((\[.*?\])\)/)[1])
  assert.deepEqual(end,[8,8])
  const p=[[0,0],u,v,end]
  const h=p.slice(1).map(([x,y],i)=>Math.sqrt(Math.hypot(x-p[i][0],y-p[i][1])))
  const sum=h.reduce((s,a)=>s+a,0)
  const ts=[0,h[0]/sum,(h[0]+h[1])/sum,1]
  for(let i=0;i<4;i++){
    const [x,y]=p[i]
    assert(Math.hypot(x-8*ts[i],y-8*ts[i]**2)<1e-13)
  }
}
verifyPath(read('control.part'))
for(const batch of ['pilot','remaining']){
  const report=json(batch)
  for(const k of ['contract','suite','tolerance','kernel','stand_ins','unsupported'])
    assert.deepEqual(report[k],original[k])
  assert.deepEqual(report.cases.map(c=>c.id),ids(batch))
  const secondary=json(batch+'-occt')
  const comparisons=json(batch+'-comparison').cases
  assert.deepEqual(secondary.cases.map(c=>c.id),ids(batch))
  assert.deepEqual(comparisons.map(c=>c.id),ids(batch))
  for(const [i,c] of report.cases.entries()){
    const prev=tips.find(x=>x.id===c.id)
    for(const k of ['a','b','family','test'])assert.deepEqual(c[k],prev[k])
    verifyPath(read('../../../suite/cases/'+c.id+'/a.part'))
    const cmp=comparisons[i]
    const first=cmp.exports['0001']
    assert.match(first.sha256,/^[0-9a-f]{64}$/)
    for(const [row,reader] of [[c,'quiddity'],[secondary.cases[i],'occt']]){
      assert.equal(row.outcome,'fail')
      const b0=row.checks.find(x=>x.clause==='B0'&&x.detail.startsWith('a;'))
      assert.equal(b0.ok,false)
      const m=b0.measures.find(x=>x.measure==='volume')
      assert(Math.abs(m.error)>m.bound)
      assert(Math.abs(first[reader][0]-256*Math.PI-m.error)<1e-9)
    }
    console.log(c.id,first.quiddity[0],first.occt[0],cmp.reasons_differ,cmp.clauses_differ)
  }
}
