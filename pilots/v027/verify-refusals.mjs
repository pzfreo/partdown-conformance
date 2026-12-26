// Compare the CLI evidence with the original judge records. No model builds.
import assert from 'node:assert/strict'
import {readFileSync,readdirSync,existsSync} from 'node:fs'
import {createHash} from 'node:crypto'
export function verify(here,families,count,check,pilot='pilot'){
  const lines=p=>readFileSync(p,'utf8').trim().split('\n')
  const json=p=>JSON.parse(readFileSync(p))
  const hash=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
  const root=process.argv[2]
  const expected=new Map(lines('results/cases.csv').map(x=>x.split(',')).filter(r=>
    families.includes(r[8]) && !r[11]
  ).map(r=>[r[0],r[5]]))
  assert.equal(expected.size,count)
  const evidence=root?{}:json(here+'calls.json')
  const initial=new Map()
  for(const group of count===9?['before',pilot]:['before',pilot,'remaining']){
    const ids=lines(here+(group==='remaining'?'remaining':'selection')+'.ids')
    const report=json(here+group+'.json')
    assert.equal(report.kernel.version,'partup 0.2.7 / Quiddity 0.7.3')
    assert.deepEqual(report.cases.map(c=>c.id),ids)
    const dir=root+'/'+group+'/session-1'
    const sessions=root?readdirSync(dir):[]
    if(root){
      assert.equal(sessions.length,1)
      assert.deepEqual(lines(root+'/'+group+'/order.ids'),ids)
    }
    for(const [i,c] of report.cases.entries()){
      const {id,feature,a}=c
      const old=json('results/'+expected.get(id)).cases.find(x=>x.id===id)
      for(const k of ['a','b','feature','test']) assert.deepEqual(c[k],old[k])
      const prior=group==='before'
      assert.equal(c.outcome,prior?'unsupported':'pass')
      assert.deepEqual(c.checks.map(x=>[x.clause,x.ok]),[['B18',!prior]])
      if(!prior){
        assert(expected.delete(id))
        assert.equal(c.result,'refused-as-required')
        assert.equal(c.result,old.result)
      }
      const chain=c.kind==='rejection' && a.kind==='boolean'
      const files=chain?['base.part','step-01.part']:feature?['base.part','edit.part']:['make.part']
      const key=group+'/'+id
      if(root) evidence[key]={}
      for(const [j,file] of files.entries()){
        const path='suite/cases/'+id+'/'+file
        const stock=file==='base.part'
        const saved=evidence[key]
        if(root){
          const call=dir+'/'+sessions[0]+'/'+String(i).padStart(5,'0')+'/'+String(j+(chain?3:1)).padStart(4,'0')+'/'
          saved[file]=hash(call+'input.part')
          assert.equal(existsSync(call+'output.step'),stock)
          if(stock) saved.stock=hash(call+'output.step')
          else saved.message=readFileSync(call+'stderr.txt','utf8').trim().replace(/^error: .*?input\.part:/,'')
        }
        assert.equal(saved[file],hash(path))
        if(stock) assert.match(saved.stock,/^[0-9a-f]{64}$/)
      }
      const msg=evidence[key].message
      assert.match(msg,/^[1-9]\d*:[1-9]\d*: /)
      assert(c.checks[0].detail.endsWith(msg))
      if(prior) initial.set(id,evidence[key])
      else{
        if(group===pilot) assert.deepEqual(evidence[key],initial.get(id))
        assert.equal(c.checks[0].detail.replace(/: \d+:\d+: /,': '),old.checks[0].detail)
      }
      check(c,msg)
    }
  }
  assert.equal(expected.size,0)
  assert.equal(Object.keys(evidence).length,count+9)
  if(root) console.log(JSON.stringify(evidence,null,2))
}
