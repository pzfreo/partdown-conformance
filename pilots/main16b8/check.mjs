// Offline cross-check of the two selections, raw verdicts and reader records.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'

const here='pilots/main16b8/'
const lines = path => readFileSync(path,'utf8').trim().split('\n')
const rows = path => lines(path).map(line=>line.split(','))
const report = path => JSON.parse(readFileSync(path))
const previous = new Map(rows(here+'confirm/previous.csv'))
const outline = new Map(rows('results/pilot44/outline.csv').slice(1).map(([id,sha])=>[id,sha]))
const checkMarks = c => c.checks.map(x=>[x.clause,x.ok])
const failures = c => c.checks.filter(x=>!x.ok).map(x=>x.clause).join(' ')
assert.equal(previous.size,35)
assert.equal(outline.size,24)
let sources=0
console.log('id,prior_mark,current_mark,primary_failed_checks,occt_mark,occt_failed_checks')
for(const dir of [here,here+'confirm/']) {
  const primary=report(dir+'record.json')
  assert.equal(primary.kernel.version,'partup 0.2.6 / Quiddity 0.7.3')
  assert.deepEqual(primary.cases.map(x=>x.id),lines(dir+'selection.ids'))
  const secondary=report(dir+'occt.json')
  assert.equal(secondary.kernel.version,'partup 0.2.6 / OCCT 7.8.1 (Gauss-Kronrod)')
  const pairs=report(dir+'comparison.json').cases
  const lofts=primary.cases.filter(c=>c.family==='lofts-smooth').map(c=>c.id)
  for(const records of [pairs,secondary.cases]) assert.deepEqual(records.map(x=>x.id),lofts)
  const files = new Set()
  for(const [id,name,sha] of rows(dir+'sources.csv').slice(1)) {
    const path = 'suite/cases/'+id+'/'+name
    assert(previous.has(id) && !files.has(path))
    assert.equal(createHash('sha256').update(readFileSync(path)).digest('hex'),sha)
    files.add(path)
  }
  sources+=files.size
  for(const q of primary.cases) {
    const id=q.id
    assert(previous.has(id))
    const old=report('results/'+previous.get(id)).cases.find(c=>c.id===id)
    previous.delete(id)
    for(const k of ['a','b','outcome','result','why']) assert.deepEqual(q[k],old[k],id+' '+k)
    const loft=lofts.includes(id)
    const marks=checkMarks(q)
    assert.deepEqual(loft ? marks.filter(([k])=>k!=='B17') : marks,checkMarks(old),id)
    const row=[id,old.result,q.result,failures(q)]
    if(!loft) {
      console.log([...row,'unavailable',''].join(','))
      continue
    }
    assert.deepEqual(marks.filter(([k])=>k==='B17'),[['B17',true]])
    const pair=pairs.find(c=>c.id===id)
    const o=secondary.cases.find(c=>c.id===id)
    assert.equal(pair.exports['0001'].sha256,outline.get(id))
    outline.delete(id)
    for(const k of ['outcome','result','why']) {
      assert.equal(pair.quiddity[k],q[k])
      assert.equal(pair.occt[k],o[k])
    }
    assert.equal(pair.marks_differ,false)
    assert.equal(pair.reasons_differ,false)
    assert(q.why.startsWith('Q7:') && o.why===q.why)
    console.log([...row,o.result,failures(o)].join(','))
  }
}
assert.equal(previous.size,0)
assert.equal(outline.size,0)
assert.equal(sources,104)
