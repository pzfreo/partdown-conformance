// Run without arguments to verify saved evidence. With a recording root,
// compare primary inputs, stock export hashes and exact CLI diagnostics.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {existsSync,readFileSync,readdirSync} from 'node:fs'

const here='pilots/v027/invalid/'
const lines=p=>readFileSync(p,'utf8').trim().split('\n')
const hash=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
const root=process.argv[2]
const saved=root?[]:lines(here+'calls.csv').slice(1)
const ledger=new Map(lines('results/cases.csv').map(x=>x.split(',')).filter(r=>
  ['invalid-blend-sizes','invalid-calls','invalid-sizes'].includes(r[8]) && Number(r[10])>0
).map(r=>[r[0],r[5]]))
assert.equal(ledger.size,35)
const rows=['run,id,source,sha256,stock_step_sha256,diagnostic']
const pilot=new Map()
for(const group of ['before','pilot','remaining']){
  const ids=lines(here+(group==='remaining'?'remaining':'selection')+'.ids')
  const report=JSON.parse(readFileSync(here+group+'.json'))
  assert.equal(report.kernel.version,'partup 0.2.7 / Quiddity 0.7.3')
  assert.deepEqual(report.cases.map(c=>c.id),ids)
  const dir=root+'/'+group+'/session-1'
  const sessions=root?readdirSync(dir):[]
  if(root) assert.equal(sessions.length,1)
  for(const [i,c] of report.cases.entries()){
    const {id,feature,a}=c
    const previous=JSON.parse(readFileSync('results/'+ledger.get(id))).cases.find(x=>x.id===id)
    for(const k of ['a','b','feature','test']) assert.deepEqual(c[k],previous[k])
    if(group==='before'){
      assert.equal(c.outcome,a.kind==='extrude'&&a.height===0?'pass':'unsupported')
    }else{
      assert(ledger.delete(id))
      assert.equal(c.outcome,'pass')
      assert.equal(c.result,feature?.size===0?'refused-as-allowed':'refused-as-required')
      assert.equal(c.result,previous.result)
      assert.deepEqual(c.checks.map(x=>[x.clause,x.ok]),[['B18',true]])
    }
    const files=feature?['base.part','edit.part']:[c.family==='invalid-calls'?'loft.part':'make.part']
    for(const [j,file] of files.entries()){
      const path='suite/cases/'+id+'/'+file
      const fields=[id,file,hash(path)]
      let step,diagnostic
      if(root){
        const call=dir+'/'+sessions[0]+'/'+String(i).padStart(5,'0')+'/'+String(j+1).padStart(4,'0')+'/'
        assert.equal(hash(call+'input.part'),fields[2])
        step=existsSync(call+'output.step')?hash(call+'output.step'):''
        diagnostic=readFileSync(call+'stderr.txt','utf8').trim().replace(/^error: .*?input\.part:/,'')
      }else{
        const row=saved.shift().split(',')
        assert.deepEqual(row.slice(0,4),[group,...fields])
        ;[step,diagnostic]=row.slice(4)
      }
      if(file==='base.part'){
        assert.match(step,/^[0-9a-f]{64}$/)
        assert.equal(diagnostic,'')
      }else{
        assert.equal(step,'')
        const expected=feature?'invalid edge finish solid1':
          file==='loft.part'?'loft sections must advance monotonically':
          a.kind==='extrude'?'expected positive sweep depth':
          a.height===0?'kernel: zero length tube segment':'invalid tube solid0'
        assert.match(diagnostic,/^[1-9]\d*:[1-9]\d*: /)
        assert.equal(diagnostic.replace(/^\d+:\d+: /,''),expected)
      }
      const row=[...fields,step,diagnostic].join(',')
      if(group==='before') pilot.set(path,row)
      if(group==='pilot') assert.equal(row,pilot.get(path))
      rows.push(group+','+row)
    }
  }
}
assert.equal(ledger.size,0)
assert.equal(saved.length,0)
if(root) console.log(rows.join('\n'))
