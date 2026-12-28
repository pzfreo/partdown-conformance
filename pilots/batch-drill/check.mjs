// No judge calls. Verify input equality, stock orientation and the two encodings.
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {gunzipSync} from 'node:zlib'
const read=name=>readFileSync(new URL(name,import.meta.url))
const lines=name=>read(name).toString().trim().split('\n')
const csv=name=>lines(name).slice(1).map(l=>l.split(','))
const inputs=new Map(csv('../../evidence/discovery/syntax-audit/batch-inputs.csv').map(r=>[r[0],r]))
const frozen=JSON.parse(gunzipSync(read('../../results/frozen/report.json.gz')))
const ids=[...lines('pilot.ids'),...lines('remaining.ids')]
assert.equal(ids.length,33)
assert.deepEqual([...ids].sort(),[...inputs.keys()].sort())
assert.deepEqual([...lines('small.ids'),...lines('large.ids')].sort(),lines('remaining.ids'))
let tools=0,dv=0,da=0
for(const batch of ['pilot','remaining']){
  const measurements=csv(batch+'.csv')
  assert.deepEqual(measurements.map(r=>r[0]),lines(batch+'.ids'))
  for(const [id,n,v,a,hash,count,valid,gotV,gotA] of measurements){
    const [,nx,ny,nt,r,h,t,,,spacing]=inputs.get(id)
    const c=frozen.cases.find(row=>row.id===id)
    assert.equal(c.outcome,'unsupported')
    assert.equal(n,nt)
    const src=read(id+'.part').toString()
    assert(src.includes("extrude(plan0_0, "+t+")"))
    const ordered=read('each/'+id+'.part').toString()
    assert.equal(src.split('  frame entry')[0],ordered.split('  solid1 = tube')[0])
    assert(src.includes('place(origin: [0, 0, -1], z: [0, 0, -1], x: [1, 0, 0])'))
    assert.equal(src.match(/hole\(/g).length,1)
    assert(!/repeat\(|difference\(|union\(/.test(src))
    assert(src.includes('], d: '+(2*r)+', depth: '+h+')'))
    const pairs=[...src.matchAll(/\[([\d.e+-]+), 0 - \(([\d.e+-]+)\)\]/g)]
    assert.equal(pairs.length,+n)
    assert.equal(ordered.match(/difference\(/g).length,+n)
    // Compare the current sibling imports with the archived ordered tools.
    const dir=process.env.DRILL_ORDERED_DIR
    const cuts=[]
    if(dir){
      const main=readFileSync(join(dir,id+'.part'),'utf8')
      assert.equal(main.split('  solid1 = cut')[0],ordered.split('  solid1 = tube')[0])
      for(const [,file] of main.matchAll(/cut\(import: "([^"]+)"\)/g)){
        assert(file.startsWith(id+'-') && !file.includes('/'))
        cuts.push(file)
      }
      assert.equal(cuts.length,+n)
      assert.equal(new Set(cuts).size,+n)
    }
    for(const [i,[,x,y]] of pairs.entries()){
      const name=2*i+1
      const tube='tube(along: [['+x+', '+y+', -1], ['+x+', '+y+', '+(h-1)+']], d: '+(2*r)+')'
      assert(ordered.includes('solid'+name+' = '+tube))
      if(dir){
        const sibling=readFileSync(join(dir,cuts[i]),'utf8')
        assert.deepEqual(sibling.trim().split('\n'),['partdown 2','part "Springcraft" {','  solid0 = '+tube,'}'])
      }
      assert(ordered.includes('solid'+(name+1)+' = difference(solid'+(name-1)+', solid'+name+')'))
    }
    assert.equal(valid,'true')
    assert.match(hash,/^[a-f0-9]{64}$/)
    assert.equal(+count,spacing==='separated'?1:1+(nx-1)*(ny-1))
    tools+=+n
    dv=Math.max(dv,Math.abs(v-gotV))
    da=Math.max(da,Math.abs(a-gotA))
  }
}
console.log({programPairs:ids.length,tools,dv,da})
assert(dv<1e-7&&da<1e-7)

// The two blind bores enter one mm below the stock. Their floors are at
// z=2, so each cylinder removes 2π and adds 4π of lateral area.
const [[hash,v,a,x,y,z]]=csv('control.csv')
assert.match(hash,/^[a-f0-9]{64}$/)
const volume=480-4*Math.PI
const centroid=[6,4,2.5].map((m,i)=>(480*m-2*Math.PI*[10,7,2][i])/volume)
for(const [i,val] of [v,a,x,y,z].entries()){
  assert(Math.abs(+val-[volume,392+8*Math.PI,...centroid][i])<1e-10)
}

// Explicit batches only. Keep diagnostic marks out of the primary ledger.
for(const group of process.argv.slice(2)){
  const selected=group.startsWith('large-')?[lines('large.ids')[Number(group.slice(6))-1]]:lines(group+'.ids')
  const report=JSON.parse(gunzipSync(read(group+'-report.json.gz')))
  for(const k of ['suite','contract','kernel','tolerance'])assert.deepEqual(report[k],frozen[k])
  assert(!report.unsupported.includes('difference_all'))
  assert.deepEqual(report.cases.map(c=>c.id),selected)
  const hashes=new Map(csv(group+'-hashes.csv').map(r=>[r[0],r]))
  for(const c of report.cases){
    const original=frozen.cases.find(f=>f.id===c.id)
    for(const k of ['a','b','test','family'])assert.deepEqual(c[k],original[k])
    if(c.outcome!=='pass')continue
    assert.equal(c.result,'1e-7')
    assert.deepEqual(c.checks.map(b=>b.clause),['B1','B28','B28'])
    assert(c.checks.every(b=>b.ok))
    const n=inputs.get(c.id)[3]
    assert.deepEqual(c.ops.map(x=>x.op),['all at once ×'+n,'one at a time ×'+n])
    const [,session,batch,step,each,last]=hashes.get(c.id)
    assert(session && hashes.delete(c.id))
    for(const h of [step,last])assert.match(h,/^[a-f0-9]{64}$/)
    const sum=name=>createHash('sha256').update(read(name)).digest('hex')
    assert.equal(sum(c.id+'.part'),batch)
    assert.equal(sum('each/'+c.id+'.part'),each)
  }
  assert.equal(hashes.size,0)
  console.log(group,report.cases.reduce((r,c)=>({...r,[c.outcome]:(r[c.outcome]||0)+1}),{}))
}
