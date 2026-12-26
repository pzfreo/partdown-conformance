// Verify that every unheld, non-provisional partial program has an
// archived build of these exact bytes. This does not check the missing edit.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync,readdirSync} from 'node:fs'
const report=readFileSync(process.argv[2],"utf8")
const pending=report.trim().split('\n').map(l=>l.split(',')).filter(r=>r[4]==='pending evidence')
const todo=new Set(pending.filter(r=>r[3]==='1').map(r=>r[0]))
assert.equal(pending.length,1169)
assert.equal(todo.size,994)
const lines=p=>readFileSync('pilots/'+p,'utf8').trim().split('\n')
const csv=p=>lines(p).slice(1).map(l=>l.split(','))
const totals={}
function match(group,id,source,step,program='base'){
  assert(todo.delete(id),id)
  const bytes=readFileSync('suite/cases/'+id+'/'+program+'.part')
  assert.equal(source,createHash('sha256').update(bytes).digest('hex'),id)
  assert(/^[0-9a-f]{64}$/.test(step),id)
  totals[group]=(totals[group]??0)+1
}
for(const group of ['finish-stock','face-stock','junction-stock']){
  for(const file of readdirSync('pilots/'+group)){
    const path=group+'/'+file
    if(file.endsWith('.csv')){
      for(const [id,,,src,step,,,point] of csv(path))if(point==='0')match(group,id,src,step)
    }else if(file.endsWith('.jsonl')){
      for(const {id,source,step} of lines(path).map(JSON.parse)){
        if(id!=='chamfer-analytic-pairs-ring-ring-24458ab88e59df7e')match(group,id,source,step)
      }
    }
  }
}
for(const group of ['fix160/references','matrix-stock','companions']){
  for(const batch of ['pilot','remaining']){
    const record=JSON.parse(readFileSync('pilots/'+group+'/'+batch+'.json'))
    for(const [id,{source,step}] of Object.entries(record))
      match(group,id,source,step,group==='companions'?'b':'base')
  }
}
for(const [id,program,src,step] of csv('rigid/sources.csv'))
  if(program==='base'&&todo.has(id))match('rigid',id,src,step)
for(const [id,,src,step] of csv('cylinders/stock/measurements.csv'))match('cylinders',id,src,step)
assert.equal(todo.size,247)
// Keep validating the three original stock records after the full edits passed.
const completed=lines('offset/projection/selection.ids')
assert.equal(completed.length,3)
for(const id of completed){
  assert(!todo.has(id))
  const row=report.split('\n').find(line=>line.startsWith(id+','))
  assert.deepEqual(row.split(',').slice(4,6),['pass','Projected side offset passes'])
  todo.add(id)
}
for(const [id,src,,,step] of lines('offset/stocks/record.jsonl').map(JSON.parse))
  match('offset/draft',id,src,step)
assert.equal(todo.size,0)
console.table(totals)
