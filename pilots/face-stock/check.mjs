// Independent mass properties from primitive dimensions and signed profile integrals.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
const read=p=>readFileSync(p,'utf8')
import {mass} from './mass.mjs'

const dir=new URL('.',import.meta.url)
const ledger=new Map(read('results/cases.csv').trim().split('\n').slice(1)
  .map(l=>l.split(',')).filter(f=>['delete_faces','move_faces','thicken'].includes(f[9])).map(f=>[f[0],f]))
const cases=new Map()
const totals={}
assert.equal(ledger.size,170)
for(const group of process.argv.length>2?process.argv.slice(2):['pilot','remaining','pilot2','remaining2','pilot3','remaining3','pilot4','pilot5','remaining5','pilot6','final']){
  const ids=read(new URL(group+'.ids',dir)).trim().split('\n')
  const rows=read(new URL(group+'.csv',dir)).trim().split('\n').slice(1)
  if(group.startsWith('pilot'))assert.equal(ids.length,9)
  let maxV=0,maxA=0,maxD=0,index=0
  for(const id of ids){
    const fields=ledger.get(id)
    assert(ledger.delete(id),id)
    const record=fields[5]
    assert.equal(fields[4],'B - No public evidence either way')
    if(!cases.has(record))cases.set(record,JSON.parse(read('results/'+record)).cases)
    const {a,feature}=cases.get(record).find(c=>c.id===id)
    assert.equal(feature.act,fields[9])
    const counts=totals[feature.act]??=[0,0]
    counts[0]++
    counts[1]+=feature.points.length
    const expected=mass(a)
    const hash=createHash('sha256').update(read('suite/cases/'+id+'/base.part')).digest('hex')
    let header
    for(const [i,p] of feature.points.entries()){
      const f=rows[index++].split(',')
      assert.equal(f.length,14)
      assert.deepEqual(f.slice(0,4),[id,record,a.kind,hash])
      assert.match(f[4],/^[a-f0-9]{64}$/)
      if(i===0)header=f.slice(0,7)
      assert.deepEqual(f.slice(0,7),header)
      assert.equal(+f[7],i)
      assert.deepEqual(f.slice(8,11).map(Number),p)
      assert.deepEqual(f.slice(11,13),['On','1'],id)
      assert(+f[13]>=0 && +f[13]<=1e-6,id)
      maxD=Math.max(maxD,+f[13])
      maxV=Math.max(maxV,Math.abs(+f[5]-expected[0]))
      maxA=Math.max(maxA,Math.abs(+f[6]-expected[1]))
      assert(maxV<1e-7 && maxA<1e-7,id)
    }
  }
  assert.equal(index,rows.length)
  console.log({group,ids:ids.length,points:index,maxV,maxA,maxD})
}
if(process.argv.length===2){
  assert.equal(ledger.size,0)
  assert.deepEqual(totals,{delete_faces:[78,128],move_faces:[56,74],thicken:[36,39]})
  console.log(totals)
}
