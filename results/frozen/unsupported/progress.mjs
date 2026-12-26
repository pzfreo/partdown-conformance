// Track targeted follow-ups separately, preserving each original unsupported verdict.
const csv=process.argv.includes('--csv')
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {gunzipSync} from 'node:zlib'
const read=name=>readFileSync(new URL(name,import.meta.url))
const report=name=>JSON.parse(gunzipSync(read(name+'.json.gz')))
const frozen=report('../report')
const pending=new Map(frozen.cases.filter(c=>c.outcome==='unsupported').map(c=>[c.id,c]))
assert.equal(pending.size,1395)
const held=new Set(read('../../../evidence/holds/lead-overlap.csv').toString().trim().split('\n').slice(1).map(s=>s.split(',')[0]))
const rows=read('../../../suite/inventory.csv').toString().trim().split('\n').slice(1).map(l=>l.split(','))
assert.deepEqual(rows.map(r=>r[0]),frozen.cases.map(c=>c.id))
const inventory=new Map(rows.map(r=>[r[0],r]))
// The current CLI still reports 0.2.8. These two archives are from
// 57c7ebded, distinct from the earlier release used for periodic plots.
const fixed=new Map()
for(const batch of ['pilot','remaining']){
  const path='../../../pilots/fix160/'+batch
  const run=report(path)
  const ids=read(path+'.ids').toString().trim().split('\n')
  assert.deepEqual(run.cases.map(c=>c.id).sort(),ids.sort())
  assert.equal(ids.length,batch==='pilot'?9:107)
  assert.equal(run.kernel.version,'partup 0.2.8 / Quiddity 0.7.3')
  for(const key of ['suite','contract','tolerance','unsupported'])assert.deepEqual(run[key],frozen[key])
  for(const c of run.cases){
    assert(!held.has(c.id)&&!fixed.has(c.id))
    const before=pending.get(c.id)
    for(const key of ['a','b','family','test','feature'])assert.deepEqual(c[key],before[key])
    if(c.outcome==='pass'){
      assert.equal(c.result,'1e-7')
      assert(c.checks.length>0&&c.checks.every(b=>b.ok))
    }
    fixed.set(c.id,c.outcome)
  }
}
function afterFix(id){
  const outcome=fixed.get(id)
  assert(fixed.delete(id),id)
  register(id,'Four-point follow-up '+outcome)
}
const counts=new Map()
const statusById=new Map()
function register(id,status){
  assert(pending.delete(id),id)
  statusById.set(id,status)
  counts.set(status,(counts.get(status)??0)+1)
}
for(const [name,outcome,status] of [
  ['b18','pass','Required refusal passes'],
  ['../../../pilots/low-degree/report','pass','Low-degree prism passes'],
  ['../../../pilots/parabolic/tips/pilot','fail','PartUp #160'],
  ['../../../pilots/parabolic/tips/remaining','fail','PartUp #160'],
]){
  const follow=report(name)
  for(const key of ['suite','contract','kernel','tolerance'])assert.deepEqual(follow[key],frozen[key])
  for(const c of follow.cases){
    assert(!held.has(c.id))
    const before=pending.get(c.id)
    assert(before,c.id)
    for(const key of ['a','b','family','test','feature'])assert.deepEqual(c[key],before[key])
    assert.equal(c.outcome,outcome)
    assert.equal(inventory.get(c.id)[4],'')
    if(status==='PartUp #160')afterFix(c.id)
    else register(c.id,status)
  }
}
const projection='../../../pilots/offset/projection/'
const sides=report(projection+'report')
const sources=read(projection+'sources.csv').toString().trim().split('\n').slice(1).map(l=>l.split(','))
assert.deepEqual(sides.cases.map(c=>c.id),read(projection+'selection.ids').toString().trim().split('\n'))
assert.equal(sides.cases.length,3)
assert.equal(sides.kernel.version,'partup 0.2.8 / Quiddity 0.7.3')
for(const k of ['suite','contract','tolerance','unsupported'])assert.deepEqual(sides[k],frozen[k])
for(const c of sides.cases){
  assert(!held.has(c.id))
  for(const k of ['a','b','family','test','feature'])assert.deepEqual(c[k],pending.get(c.id)[k])
  assert.equal(c.feature.act,'offset_faces')
  assert(c.feature.size>0)
  const names=c.family==='closing-offsets'?['base','edit-local','edit']:['base','edit']
  assert.deepEqual(inventory.get(c.id).slice(3),[String(names.length),''])
  const calls=sources.filter(([id])=>id===c.id)
  assert.equal(calls.length,names.length===3?14:10)
  for(const [i,name] of names.entries()){
    const input=read('../../../suite/cases/'+c.id+'/'+name+'.part')
    assert.equal(calls[i][2],createHash('sha256').update(input).digest('hex'))
  }
  assert.equal(c.outcome,'pass')
  assert.equal(c.result,'1e-7')
  assert(c.checks.length>=11&&c.checks.every(b=>b.ok))
  register(c.id,'Projected side offset passes')
}
const latest='../../../pilots/v028/'
const turns=report(latest+'turns')
const unrun=new Set(read(latest+'invalid-unrun.ids').toString().trim().split('\n'))
assert.equal(unrun.size,2)
assert.equal(turns.kernel.version,'partup 0.2.8 / Quiddity 0.7.3')
for(const k of ['suite','contract','tolerance'])assert.deepEqual(turns[k],frozen[k])
const recovered=new Set()
for(const c of turns.cases){
  const before=pending.get(c.id)
  assert.equal(c.family,'tangent-to-axis')
  assert.equal(c.outcome,'pass')
  assert.equal(c.result,'1e-7')
  assert(c.checks.length===29&&c.checks.every(b=>b.ok))
  for(const k of ['a','b','family','test'])assert.deepEqual(c[k],before[k])
  recovered.add(c.id)
}
assert.equal(recovered.size,3)
const cubic='../../../pilots/cubic/'
const list=name=>read(cubic+name+'.ids').toString().trim().split('\n')
const complete=new Set(list('all').filter(id=>!inventory.get(id)[4]))
assert.equal(complete.size,118)
const initial=new Set()
for(const name of ['pilot','expand-0','expand-1','expand-2','expand-3','invalid','selection']){
  const follow=report(cubic+name)
  for(const key of ['suite','contract','kernel','tolerance'])assert.deepEqual(follow[key],frozen[key])
  for(const c of follow.cases){
    assert(!held.has(c.id))
    const before=pending.get(c.id)
    assert(before,c.id)
    for(const key of ['a','b','family','test','feature'])assert.deepEqual(c[key],before[key])
    if(c.outcome==='unsupported'){
      assert(!initial.has(c.id))
      initial.add(c.id)
      continue
    }
    if(name==='selection'||(name==='invalid'&&c.family==='self-crossing-curved-profiles'))assert(initial.delete(c.id))
    assert(complete.delete(c.id))
    if(c.outcome==='pass'){
      assert.equal(name,'invalid')
      if(unrun.delete(c.id)){
        assert.equal(c.family,'dips-past-axis')
        register(c.id,'Corrected plots awaiting judge')
      }else register(c.id,'Cubic required refusal passes')
    }else if(c.outcome==='refused'){
      assert(c.why.includes(': no edge at ['))
      afterFix(c.id)
    }else{
      assert.equal(c.outcome,'fail')
      const base=c.family==='part-machined-plate-cam'||c.family==='spline-prisms'||c.family.endsWith('-spline-prism-rim')
      if(!base)assert(recovered.delete(c.id))
      if(base)afterFix(c.id)
      else register(c.id,'Periodic plots pass on 0.2.8')
    }
  }
}
assert.equal(fixed.size,0)
assert.equal(initial.size+complete.size+unrun.size+recovered.size,0)
// These experimental successes are a subset of the incomplete standard
// translations. They cannot be added to the primary pass total.
const drills=new Set()
for(const batch of ['pilot','small','large-1','large-2','large-3','large-4']){
  const run=report('../../../pilots/batch-drill/'+batch+'-report')
  for(const key of ['suite','contract','kernel','tolerance'])assert.deepEqual(run[key],frozen[key])
  assert(!run.unsupported.includes('difference_all'))
  for(const c of run.cases){
    assert(!held.has(c.id)&&!drills.has(c.id))
    const prior=pending.get(c.id)
    for(const k of ['a','b','family','test'])assert.deepEqual(c[k],prior[k])
    assert.equal(inventory.get(c.id)[4],'no direct difference_all mapping')
    assert.equal(c.outcome,'pass')
    assert.equal(c.result,'1e-7')
    assert.deepEqual(c.checks.map(b=>b.clause),['B1','B28','B28'])
    assert(c.checks.every(b=>b.ok))
    drills.add(c.id)
  }
}
assert.equal(drills.size,33)
if(!csv)console.log('Within incomplete standard translations, 33 batch drills passed provisionally.')
// Original-stock diagnostics do not fulfil the moved-stock request.
const shells=new Set()
for(const file of ['shells-2e65','closed-stock/pilot','closed-stock/remaining']){
  const lines=read('../../../pilots/v3/'+file+'.csv').toString().trim().split('\n').slice(1)
  for(const line of lines){
    const [id,hash,ev,v,ea,a]=line.split(',')
    assert(!held.has(id)&&!shells.has(id))
    assert.equal(pending.get(id)?.feature?.act,'shell')
    assert.deepEqual(pending.get(id).feature.points,[])
    assert.equal(inventory.get(id)[4],'shell without a selector')
    assert(/^[a-f0-9]{64}$/.test(hash))
    assert(Math.abs(ev-v)<1e-7 && Math.abs(ea-a)<1e-7)
    shells.add(id)
  }
}
assert.equal(shells.size,37)
if(!csv)console.log('Within partial translations, 37 closed shells have v3 stock checks only.')
for(const [id,c] of pending){
  const [,,,n,gap]=inventory.get(id)
  if(gap)register(id,+n?'Partial translation':'No program')
  else{
    assert.equal(c.family,'inscribed')
    assert(c.why.includes('cannot export a retraced planar inner wire at a non-manifold contact'))
    register(id,'PartUp #113')
  }
}
assert.equal(pending.size,0)
if(csv){
  const {registerRows}=await import('./register.mjs')
  process.stdout.write(registerRows({inventory,status:statusById,held,drills,shells,frozen}))
}else console.table(Object.fromEntries(counts))
