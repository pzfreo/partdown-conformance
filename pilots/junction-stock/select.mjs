import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
const rows=p=>readFileSync(p,'utf8').trim().split('\n').slice(1).map(l=>l.split(','))
const held=new Set(rows('evidence/holds/lead-overlap.csv').map(r=>r[0]))
const ledger=rows('results/cases.csv').filter(r=>!held.has(r[0]))
const prior=new Set()
for(let i=1;i<=6;i++)for(const stage of ['pilot','remaining']){
  for(const id of readFileSync('pilots/finish-stock/'+stage+i+'.ids','utf8').trim().split('\n'))prior.add(id)
}
assert.equal(prior.size,286)
const open=ledger.filter(r=>r[4].startsWith('B ') && /^no direct (chamfer|fillet|full_round)/.test(r[11]) && !prior.has(r[0]))
assert.equal(open.length,39)
const rounds=[
  ['blend-post-foot-on-a-ball-by-kind','fillet-post-feet-on-a-ball','fillet-square-hole-rim-in-a-ball'],
  ['chamfer-analytic-pairs-off-axis','chamfer-pipe-tee-junction','chamfer-surface-pair-matrix'],
  ['chamfer-analytic-pairs-ring-ring','variable-fillet-on-a-closed-chain','fillet-variable-dies-out-where-its-faces-touch']
]
const pending=new Set(open.map(r=>r[0]))
for(const [i,families] of rounds.entries()){
  const pilot=[],remaining=[]
  for(const family of families){
    const ids=open.filter(r=>r[8]===family).map(r=>r[0]).sort()
    for(const id of ids)assert(pending.delete(id))
    if(family==='chamfer-analytic-pairs-ring-ring'){
      assert.equal(ids.length,2)
      const control=ledger.find(r=>r[8]===family && r[4]==='Pass' && r[9]==='chamfer')
      assert.equal(control[0],'chamfer-analytic-pairs-ring-ring-24458ab88e59df7e')
      ids.push(control[0])
    }
    const indices=[0,Math.floor(ids.length/2),ids.length-1]
    ids.forEach((id,j)=>(indices.includes(j)?pilot:remaining).push(id))
  }
  assert.equal(pilot.length,9)
  for(const [name,ids] of Object.entries({pilot,remaining})){
    const path=new URL(name+(i+1)+'.ids',import.meta.url)
    const text=ids.join('\n')+'\n'
    if(process.argv[2]==='--write')writeFileSync(path,text)
    else assert.equal(readFileSync(path,'utf8'),text)
  }
}
assert.equal(pending.size,0)
