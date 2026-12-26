import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {gunzipSync} from 'node:zlib'

const read=p=>readFileSync(new URL(p,import.meta.url))
const report=JSON.parse(gunzipSync(read('../report.json.gz')))
const fields=gunzipSync(read('../inventory.csv.gz')).toString().trimEnd().split('\n').slice(1).map(l=>l.split(','))
const byId=new Map(fields.map(r=>[r[0],r]))
assert.deepEqual(report.cases.map(c=>c.id),fields.map(r=>r[0]))
const diagnostics=[]
const counts={noProgram:0,partial:0,export:0,fillet:0}
for(const c of report.cases.filter(c=>c.outcome==='unsupported')){
  const [,,op,n,gap]=byId.get(c.id)
  if(gap){
    counts[Number(n)?'partial':'noProgram']++
    continue
  }
  if(c.family==='inscribed'){
    assert(c.why.includes('cannot export a retraced planar inner wire at a non-manifold contact'))
    counts.export++
    continue
  }
  assert.equal(c.family,'fillet-plate-past-half-thickness')
  assert.equal(op,'fillet')
  const {points,size:r}=c.feature
  const {height:h}=c.a
  assert(r-h/2>10*report.tolerance)
  // Interior points on the same wall at the two opposite caps.
  const width=c.a.profile[0][0].line[1][0]
  for(const z of [0,h])assert(points.some(p=>p[2]===z && p[1]===0 && p[0]>0 && p[0]<width))
  const src=read('../../../suite/cases/'+c.id+'/edit.part')
  const hash=createHash('sha256').update(src).digest('hex')
  const message='7:3: kernel: fillet consumes support'
  assert(c.checks.some(x=>x.clause==='B18' && x.detail.endsWith(message)))
  assert(src.toString().split('\n')[6].startsWith('  solid1 = fillet('))
  diagnostics.push(hash+' input.part:'+message)
  counts.fillet++
}
assert.equal(diagnostics.sort().join('\n')+'\n',read('diagnostics.txt').toString())
assert.deepEqual(counts,{noProgram:540,partial:841,export:6,fillet:8})
console.log(counts)

// Verify the separate follow-up using the frozen selection, never overwrite a mark.
const follow=JSON.parse(process.argv[2]?readFileSync(process.argv[2]):gunzipSync(read('b18.json.gz')))
for(const key of ['contract','suite','tolerance','kernel','stand_ins','unsupported']){
  assert.deepEqual(follow[key],report[key],key)
}
const original=report.cases.filter(c=>c.outcome==='unsupported'&&c.family==='fillet-plate-past-half-thickness')
assert.deepEqual(original.map(c=>c.id),read('b18.ids').toString().trim().split('\n'))
assert.equal(follow.cases.length,original.length)
for(const [i,c] of follow.cases.entries()){
  for(const key of ['id','family','kind','test','a','b','feature']){
    assert.deepEqual(c[key],original[i][key],key)
  }
  assert.equal(c.outcome,'pass')
  assert.equal(c.result,'refused-as-required')
  assert.equal(c.checks.length,1)
  const [check]=c.checks
  assert.equal(check.clause,'B18')
  assert.equal(check.ok,true)
  assert.equal(check.tier,'1e-7')
  assert.equal(check.detail,'refused, failed: 7:3: kernel: fillet consumes support')
}
console.log('B18 targeted passes:',follow.cases.length)
