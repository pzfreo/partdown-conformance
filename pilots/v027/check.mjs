// Compare archived judge marks independently of elapsed times and numeric diagnostics.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const read = path => JSON.parse(readFileSync(path))
const here = 'pilots/v027/'
const prior = 'pilots/main16b8/'
const issueIds = new Set(readFileSync('results/cases.csv','utf8').split('\n')
  .map(x=>x.split(',')).filter(r=>r[4]==='PartUp issue').map(r=>r[0]))
// #135 was fixed on a later main build. The tagged release still declined both.
for(const id of readFileSync('pilots/cylinders/junctions/declined.ids','utf8').trim().split('\n')){
  assert(!issueIds.has(id))
  issueIds.add(id)
}
const failed = c=>c.checks.filter(x=>!x.ok).map(x=>x.clause).join(' ')
const rows=['id,quiddity,quiddity_failed_checks,occt,occt_failed_checks']
for(const batch of ['', 'confirm/']){
  const ids = readFileSync(prior+batch+'selection.ids','utf8').trim().split('\n')
  assert.equal(new Set(ids).size,batch ? 26 : 9)
  const lofts = ids.filter(id=>id.startsWith('lofts-smooth-'))
  for(const id of ids) assert(issueIds.delete(id),id)
  const marks = c => c.checks.map(x=>[x.clause,x.tier,x.ok])
  const pairs = read(here+batch+'comparison.json').cases
  assert.deepEqual(pairs,read(prior+batch+'comparison.json').cases)
  assert.deepEqual(pairs.map(p=>p.id),lofts)
  for (const [file,reader] of [['record.json','Quiddity 0.7.3'],['occt.json','OCCT 7.8.1 (Gauss-Kronrod)']]) {
    const current = read(here+batch+file)
    const previous = read(prior+batch+file)
    assert.equal(current.kernel.version,'partup 0.2.7 / '+reader)
    assert.equal(previous.kernel.version,'partup 0.2.6 / '+reader)
    assert.deepEqual(current.cases.map(c=>c.id),file==='record.json'?ids:lofts)
    for(const [i,c] of current.cases.entries()){
      const old = previous.cases[i]
      const crown = c.family==='fillet-crowned-bar-on-a-hub-in-two-calls'
      if(crown) {
        assert(old.why.includes('declined source: kernel: unsupported:'))
        assert.equal(c.why,old.why.replace('source: kernel:', 'source: 11:3: kernel:'))
      } else assert.equal(c.why,old.why)
      for(const k of ['id','a','b','outcome','result']) assert.deepEqual(c[k],old[k],c.id+' '+k)
      assert.deepEqual(marks(c),marks(old),c.id)
      if(file==='record.json'){
        const o=read(here+batch+'occt.json').cases.find(x=>x.id===c.id)
        rows.push([c.id,c.result,failed(c),o?.result??'unavailable',o?failed(o):''].join(','))
      }
      if(c.family==='lofts-smooth') {
        assert(c.checks.some(x=>x.clause==='Q7'&&!x.ok))
        const pair = pairs.find(p=>p.id===c.id)
        const mark = file==='record.json'?pair.quiddity:pair.occt
        for(const k of ['outcome','result','why']) assert.equal(c[k],mark[k])
      }
    }
  }
}
assert.equal(issueIds.size,0)
if(process.argv[2]==='--outcomes') console.log(rows.join('\n'))

// Compare the first 0.2.7 recording with the rerun. Empty results restore
// checks without changing any primary outcomes or failed export diagnostics.
const before = read(here+'before.json')
const after = read(here+'record.json')
assert.equal(before.kernel.version,after.kernel.version)
assert.equal(before.cases.length,9)
let restored = 0, empty = 0
for(const [i,c] of after.cases.entries()){
  const old = before.cases[i]
  for(const key of ['id','a','b','result','outcome','why']) assert.deepEqual(old[key],c[key])
  restored += c.checks.length-old.checks.length
  for(const op of old.ops.filter(o=>o.error?.includes('boolean removed all material'))){
    assert.match(op.error, /: [1-9]\d*:[1-9]\d*: kernel: solid2: boolean removed all material$/)
    const current = c.ops.find(x=>x.op===op.op)
    assert.equal(current.outcome,'done')
    if (op.op==='classify a ∩ b') assert.deepEqual([current.mismatched,current.excused],[0,0])
    else assert.deepEqual([current.area,current.volume],[0,0])
    empty++
  }
}
assert.equal(empty,16)
assert.equal(restored,45)
