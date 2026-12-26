// Check all contact stocks, the accepted blends and the required refusals.
import {readFileSync,readdirSync,existsSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const here='pilots/v027/point-contact/'
const lines=p=>readFileSync(p,'utf8').trim().split('\n')
const json=p=>JSON.parse(readFileSync(p))
const root=process.argv[2]
const hash=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
const measures=new Map(lines(here+'mass.csv').slice(1).map(line=>{const [id,...row]=line.split(',');return [id,row]}))
assert.equal(measures.size,16)
const before=json(here+'before.json')
const rows=['id,base_sha256,stock_step_sha256,edit_sha256,edited_step_sha256']
const near=(a,b)=>assert(Math.abs(a-b)<1e-9, a+' vs '+b)
for(const [run,group,file] of [['repeat','pilot82','record'],['remaining','round82','remaining']]){
  const report=json(here+file+'.json')
  const ledger=json('results/'+group+'/polygon/record.json')
  assert.equal(report.kernel.version,'partup 0.2.7 / Quiddity 0.7.3')
  assert.deepEqual(report.cases.map(c=>c.id),lines(here+(run==='repeat'?'selection':'remaining')+'.ids'))
  assert.deepEqual(ledger.cases,report.cases.filter(c=>c.feature))
  const dir=root+'/'+run+'/session-1'
  const sessions=root?readdirSync(dir):[]
  if(root) assert.equal(sessions.length,1)
  for(const [i,c] of report.cases.entries()){
    const {id,feature:f}=c
    assert.equal(c.outcome,'pass')
    if(!f){
      assert.equal(c.result,'refused-as-required')
      assert.equal(c.test,'constructions/rejects-self-crossing-profile')
      continue
    }
    const s=c.a.height
    const [step,n,v,a,x,y,z]=measures.get(id)
    measures.delete(id)
    assert.equal(n,'2')
    near(v,2*s**3);near(a,12*s*s);near(x,s);near(y,s);near(z,s/2)
    const on=c.family==='blend-on-a-self-touching-edge'
    const [px,py,pz]=f.points[0]
    assert.deepEqual([px,py],on?[s,s]:[0,0])
    assert(pz>0 && pz<s)
    if(on){
      assert.equal(c.result,'refused-as-required')
      assert.deepEqual(c.checks.map(x=>[x.clause,x.ok]),[['B18',true]])
      assert(c.checks[0].detail.endsWith('kernel: solid1: ambiguous edge at ['+f.points[0].join(', ')+']'))
    }else{
      assert.equal(c.result,'1e-7')
      const r=f.size,round=f.act==='fillet'
      const lost=(round?1-Math.PI/4:0.5)*r*r
      const shorter=(round?2-Math.PI/2:2-Math.SQRT2)*r
      assert.deepEqual(c.ops.map(o=>o.op),[f.act,'moved','through STEP'])
      for(const op of c.ops){
        near(op.volume,2*s**3-lost*s)
        near(op.area,12*s*s-2*lost-shorter*s)
      }
    }
    const base=hash('suite/cases/'+id+'/base.part')
    const edit=hash('suite/cases/'+id+'/edit.part')
    if(run==='repeat'){
      assert.equal(hash(here+id+'.part'),base)
      assert.equal(before.cases[i].id,id)
      assert.equal(before.cases[i].outcome,on?'unsupported':'pass')
    }
    if(root){
      const folder=dir+'/'+sessions[0]+'/'+String(i).padStart(5,'0')
      assert.equal(hash(folder+'/0001/input.part'),base)
      assert.equal(hash(folder+'/0001/output.step'),step)
      assert.equal(hash(folder+'/0002/input.part'),edit)
      const result=folder+'/0002/output.step'
      assert.equal(existsSync(result),!on)
      rows.push([id,base,step,edit,on?'':hash(result)].join(','))
    }
  }
}
assert.equal(measures.size,0)
if(root) console.log(rows.join('\n'))
