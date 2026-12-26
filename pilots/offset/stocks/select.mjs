import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const rows=p=>readFileSync(p,'utf8').trim().split('\n').slice(1).map(l=>l.split(','))
const previous=new Set(rows('pilots/cylinders/stock/measurements.csv').map(r=>r[0]))
assert.equal(previous.size,40)
const selected=rows(process.argv[2]).filter(r=>(r[4]==='pending evidence'||r[5]==='Projected side offset passes')&&['offset','offset + offset','offset_faces','draft'].includes(r[2]))
assert.equal(selected.length,290)
const cases=selected.filter(r=>!previous.has(r[0]))
assert.equal(cases.length,250)
const pilot=new Set()
for(const family of ['offset-l-prisms','closing-offsets','closing-drafts']){
  const group=cases.filter(r=>r[1]===family)
  for(const i of [0,Math.floor(group.length/2),group.length-1])pilot.add(group[i][0])
}
assert.equal(pilot.size,9)
const mode=process.argv[3]
assert(['all','pilot','remaining'].includes(mode))
for(const [id,,,n,,status] of cases){
  if(status==='Projected side offset passes')assert(['2','3'].includes(n))
  else assert.equal(n,'1')
  if(mode==='all'||pilot.has(id)===(mode==='pilot'))console.log(id)
}
