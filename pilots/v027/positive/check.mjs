// No geometry operations. Compare CLI inputs and STEP handoffs byte for byte.
import assert from 'node:assert/strict'
import {existsSync, readFileSync, readdirSync} from 'node:fs'
import {createHash} from 'node:crypto'
const here='pilots/v027/positive/'
const root=process.argv[2]
const lines=p=>readFileSync(p,'utf8').trim().split('\n')
const hash=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
const rows=['id,call,part_sha256,input_step_sha256,output_step_sha256']
const saved=root?[]:lines(here+'calls.csv').slice(1)
const wanted=new Set(lines('results/cases.csv').map(s=>s.split(',')).filter(f=>
  ['step-nist','closing-offsets','equal-variable-fillet-on-a-closed-chain'].includes(f[8])&&!f[11]
).map(f=>f[0]))
assert.equal(wanted.size,44)
for(const run of ['pilot','remaining']){
  const ids=lines(here+(run==='pilot'?'selection':'remaining')+'.ids')
  const report=JSON.parse(readFileSync(here+run+'.json'))
  assert.equal(report.kernel.version,'partup 0.2.7 / Quiddity 0.7.3')
  assert.deepEqual(report.cases.map(c=>c.id),ids)
  const base=root+'/'+run+'/session-1'
  const sessions=root?readdirSync(base):[]
  if(root){
    assert.equal(sessions.length,1)
    assert.deepEqual(lines(root+'/'+run+'/order.ids'),ids)
  }
  for(const [i,c] of report.cases.entries()){
    assert(wanted.delete(c.id))
    const folder=base+'/'+sessions[0]+'/'+String(i).padStart(5,'0')
    const suite='suite/cases/'+c.id+'/'
    const index=JSON.parse(readFileSync(suite+'index.json'))
    const nist=c.family==='step-nist'
    const shelf=c.family==='closing-offsets'
    const names=nist?['read.part']:shelf?['base.part','edit-local.part','edit.part']:['base.part','edit.part']
    assert.deepEqual(Object.keys(index.programs_and_springcraft_alternatives).sort(),names.slice().sort())
    assert.equal(c.result,'1e-7')
    assert.equal(c.outcome,'pass')
    assert(c.checks.every(x=>x.ok))
    if(nist){
      assert.equal(index.external_input,'upstream/nist/'+c.file)
      assert.deepEqual(c.checks.map(x=>x.clause),['Q1','Q2'])
    }else assert(c.checks.some(x=>x.clause==='B17'))
    const total=nist?1:shelf?14:9
    if(root) assert.equal(readdirSync(folder).filter(x=>/^\d{4}$/.test(x)).length,total)
    let previous=''
    for(let j=1;j<=total;j++){
      const call=String(j).padStart(4,'0')
      const p=folder+'/'+call+'/'
      const row=root?[c.id,call,hash(p+'input.part'),existsSync(p+'input.step')?hash(p+'input.step'):'',hash(p+'output.step')]:saved.shift().split(',')
      const [id,n,program,input,output]=row
      assert.deepEqual([id,n],[c.id,call])
      if(j<=names.length) assert.equal(program,hash(suite+names[j-1]))
      for(const digest of [program,output]) assert.match(digest,/^[0-9a-f]{64}$/)
      const handoff=(shelf?[3,6,8,9,11,14]:[6]).includes(j)
      assert.equal(input,nist?hash(index.external_input):handoff?previous:'')
      previous=output
      rows.push(row.join(','))
    }
  }
}
assert.equal(wanted.size,0)
assert.equal(saved.length,0)
if(root) console.log(rows.join('\n'))
