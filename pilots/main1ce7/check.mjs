// Verify the recorded sources, judge checks, and hashes without modelling.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync, readdirSync} from 'node:fs'
const root=process.argv[2]
const d='pilots/main1ce7/'
const text=p=>readFileSync(p,'utf8')
const json=p=>JSON.parse(text(p))
const sha=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
const lines=p=>text(p).trim().split('\n')
const saved=root?[]:lines(d+'calls.csv').slice(1)
const rows=['id,call,input_sha256,step_sha256,volume,area']
const ledger=new Map(lines('results/cases.csv').map(s=>s.split(',')).filter(r=>r[5].includes('/main1ce7/')).map(r=>[r[0],r]))
assert.equal(ledger.size,8)
const historical=lines('pilots/cylinders/junctions/measurements.csv').map(s=>s.split(','))
const previous=json('pilots/v027/record.json').cases
const secondary=json(root?root+'/reader/report.json':d+'occt.json').cases
const pairs=json(root?root+'/reader/comparison.json':d+'comparison.json').cases
assert.equal(secondary.length,3)
assert.equal(pairs.length,3)
for(const name of ['pilot','remaining']){
  const run=root+'/'+name
  const report=json(root?run+'/report.json':d+name+'.json')
  assert.equal(report.kernel.version,'partup 0.2.7 / Quiddity 0.7.3')
  assert.equal(report.tolerance,1e-7)
  const ids=lines(d+(name==='pilot'?'selection':name)+'.ids')
  assert.deepEqual(report.cases.map(c=>c.id),ids)
  let folder
  if(root){
    const sessions=readdirSync(run+'/session-1')
    assert.equal(sessions.length,1)
    folder=run+'/session-1/'+sessions[0]+'/'
  }
  for(const [i,c] of report.cases.entries()){
    const id=c.id
    if(!id.startsWith('fillet-crowned-bar-')){
      const old=previous.find(x=>x.id===id)
      for(const key of ['a','b','result','outcome','test'])assert.deepEqual(c[key],old[key])
      if(id.startsWith('line-contact-')){
        assert.equal(c.result,'refused')
        assert.match(c.why,/non-manifold contact/)
      }else{
        const other=secondary.find(x=>x.id===id)
        const pair=pairs.find(x=>x.id===id)
        for(const r of [other,c]){
          assert.equal(r.result,'fail')
          assert(r.checks.some(k=>k.clause==='Q7'&&!k.ok))
        }
        assert.deepEqual(other.a,c.a)
        if(root)for(const [call,value] of Object.entries(pair.exports)){
          const path=folder+String(i).padStart(5,'0')+'/'+call+'/output.step'
          assert.equal(sha(path),value.sha256)
        }
      }
      continue
    }
    const entry=ledger.get(id)
    assert.equal(entry[2],'partup 0.2.7+1ce74656 / Quiddity 0.7.3')
    assert(ledger.delete(id))
    const stored=json('results/'+entry[5]).cases.find(x=>x.id===id)
    if(!root)assert.deepEqual(c,stored)
    assert.equal(c.result,'1e-7')
    assert.equal(c.steps,3)
    assert.deepEqual(c.ops.map(op=>[op.op,op.outcome]),['base','1 fillet','2 fillet','3 fillet'].map(s=>[s,'done']))
    assert.deepEqual(c.checks.map(k=>[k.clause,k.ok]),['B1','B14','B15','B15'].map(k=>[k,true]))
    for(const [j,step] of ['0002','base','step-01','step-02','step-03'].entries()){
      const old=historical.find(r=>r[0]===id&&r[1]===step)
      const src=j===0?old[2]:sha('suite/cases/'+id+'/'+step+'.part')
      assert.equal(src,old[2])
      let row
      if(root){
        const path=folder+String(i).padStart(5,'0')+'/'+String(j+2).padStart(4,'0')+'/'
        const stepPath=path+'output.step'
        const report=text(root+'/masses.txt').split(stepPath+' unresolved []\n')[1].split('volume centroid')[0]
        assert.equal(report.match(/^solid /gm)?.length,1)
        const mass=report.match(/^solid 0 valid true geometric true mass Some\(\(([^,]+), ([^)]+)\)\) volume refused false bad faces \[\]$/m)
        assert(mass,stepPath)
        row=[id,step,sha(path+'input.part'),sha(stepPath),mass[1],mass[2]]
      }else row=saved.shift().split(',')
      assert.deepEqual(row.slice(0,3),[id,step,src])
      assert.match(row[3],/^[0-9a-f]{64}$/)
      for(const k of [4,5]){
        assert(+row[k]>0)
        if(old[3])assert(Math.abs(+row[k]-old[k])<1e-7*Math.max(1,+old[k]))
      }
      if(step==='step-03'){
        const detail=c.checks[1].detail
        for(const [k,v] of ['volume','area'].entries()){
          const actual=Number(detail.match(new RegExp(v+' ([0-9.]+) against'))[1])
          assert(Math.abs(actual-row[4+k])<1e-7)
        }
      }
      rows.push(row.join(','))
    }
  }
}
assert.equal(ledger.size,0)
assert.equal(saved.length,0)
if(root)console.log(rows.join('\n'))
