import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const rows=p=>readFileSync(p,'utf8').trim().split('\n').slice(1).map(l=>l.split(','))
const held=new Set(rows('evidence/holds/lead-overlap.csv').map(r=>r[0]))
const groups=[
  ['chamfer-uneven','fillet-variable','full-rounds'],
  ['fillet-faces','fillet-conic','fillet-g2'],
  ['chamfer-uneven-corners','fillet-uneven-corners','fillet-short-edges'],
  ['fillet-setbacks','fillet-setbacks-g2','invalid-new-acts'],
  ['chamfer-half-cylinder-straight-distances','chamfer-two-elliptic-drum','fillet-variable-radius-along-an-arc'],
  ['chamfer-bored-ball-upper-rim','chamfer-spheroid-cap-rim','chamfer-turned-rims']
]
const eligible=rows('results/cases.csv').filter(r=>!held.has(r[0]) && r[4].startsWith('B ') &&
  /^no direct (chamfer|fillet|full_round)/.test(r[11]) && groups.flat().includes(r[8]))
assert.equal(eligible.length,286)
for(const [i,group] of groups.entries()){
  const pilot=[],remaining=[]
  for(const family of group){
    const ids=eligible.filter(r=>r[8]===family).map(r=>r[0]).sort()
    const sample=[0,Math.floor(ids.length/2),ids.length-1]
    ids.forEach((id,k)=>(sample.includes(k)?pilot:remaining).push(id))
  }
  assert.equal(pilot.length,9)
  for(const [name,ids] of Object.entries({pilot,remaining})){
    const path=new URL(name+(i+1)+'.ids',import.meta.url)
    const data=ids.join('\n')+'\n'
    if(process.argv[2]==='--write')writeFileSync(path,data)
    else assert.equal(readFileSync(path,'utf8'),data)
  }
}
