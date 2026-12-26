import assert from 'node:assert/strict'
import {readFileSync,readdirSync,existsSync} from 'node:fs'
import {createHash} from 'node:crypto'
const here='pilots/v027/curved-refusals/'
const lines=p=>readFileSync(p,'utf8').trim().split('\n')
const json=p=>JSON.parse(readFileSync(p))
const hash=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
const root=process.argv[2]
const saved=root?{}:json(here+'calls.json')
const groups={pilot:'selection',repeat:'selection',remaining:'remaining',controls:'controls',confirmed:'controls'}
const fixtures=lines(here+'fixtures.ids')
const families=['dips-past-axis','self-crossing-curved-profiles','sweeps-past-a-bend',
  'shell-past-its-limit','fixture-assembly-missing-part','fixture-void-outside']
const expected=new Map(lines('results/cases.csv').map(l=>l.split(','))
  .filter(r=>families.includes(r[8])&&!r[11]).map(r=>[r[0],r[5]]))
assert.equal(expected.size,24)
assert.equal(fixtures.length,2)
function verifyShape({a,feature,family},detail){
  const loop=a.profile?.[0]
  if(family==='shell-past-its-limit'){
    const [w,d,h]=a.size
    assert.deepEqual(feature.points,[[w/2,d/2,h]])
    assert(feature.size>Math.min(w/2,d/2,h))
  }else if(family==='sweeps-past-a-bend'){
    const section=loop[0].arc
    assert.deepEqual(section.center,[0,0])
    assert.equal(section.sweep,2*Math.PI)
    assert(section.radius>a.path[1].arc.radius)
  }else if(family==='dips-past-axis'){
    assert(loop[1].line[0][0]>0)
    const {arc,conic}=loop.at(-1)
    if(arc){
      assert(arc.start<Math.PI && arc.start+arc.sweep>Math.PI)
      assert(arc.center[0]-arc.radius<0)
    }else assert(conic.a[0]<0)
  }else if(family==='self-crossing-curved-profiles'){
    const {center:[x,y],radius:r}=loop[2].arc
    let point
    if(loop[0].line){
      const [[u,v],[b,c]]=loop[1].line
      const dx=u-b,dy=v-c
      const t=-2*((b-x)*dx+(c-y)*dy)/(dx*dx+dy*dy)
      assert(t>0 && t<1 && c+t*dy>y)
      assert.equal(loop[2].arc.start,0)
      assert.equal(loop[2].arc.sweep,Math.PI)
      point=[b+t*dx,c+t*dy]
    }else{
      for(const {arc} of loop){
        assert.deepEqual(arc.center,[x,y])
        assert.equal(arc.radius,r)
        assert((arc.start-Math.PI)*(arc.start+arc.sweep-Math.PI)<0)
      }
      point=[x-r,y]
    }
    const reported=JSON.parse('['+detail.split('near (')[1].slice(0,-1)+']')
    assert.deepEqual(reported,point.map(n=>Number(n.toFixed(6))))
  }
}
for(const [group,selection] of Object.entries(groups)){
  const ids=lines(here+selection+'.ids')
  const report=json(here+group+'.json')
  assert.equal(report.kernel.version,'partup 0.2.7 / Quiddity 0.7.3')
  assert.deepEqual(report.cases.map(c=>c.id),ids)
  const dir=root+'/'+group+'/session-1/'
  const sessions=root?readdirSync(dir):[]
  if(root){
    assert.equal(sessions.length,1)
    assert.deepEqual(lines(root+'/'+group+'/order.ids'),ids)
  }
  for(const [i,c] of report.cases.entries()){
    const {id,family}=c
    const prior=group==='pilot'||group==='controls'
    const fixture=fixtures.includes(id)
    assert.equal(fixture,family.startsWith('fixture-'))
    const missed=prior&&(fixture||family==='sweeps-past-a-bend')
    const old=json('results/'+expected.get(id)).cases.find(x=>x.id===id)
    for(const k of ['a','b','feature','test','asset','family']) assert.deepEqual(c[k],old[k])
    const detail=c.checks[0]?.detail??c.why
    if(missed) assert.equal(c.outcome,'unsupported')
    else{
      assert.equal(c.outcome,'pass')
      assert.equal(c.result,fixture?'refused-as-allowed':'refused-as-required')
      assert.equal(c.result,old.result)
      assert.deepEqual(c.checks.map(x=>[x.clause,x.ok]),[['B18',true]])
      assert.equal(detail.replace(/: \d+:\d+: /,': '),old.checks[0].detail)
    }
    verifyShape(c,detail)
    const key=group+'/'+id
    const suite='suite/cases/'+id+'/'
    const folder=dir+sessions[0]+'/'+String(i).padStart(5,'0')+'/'
    const files=fixture?['read.part']:c.feature?['base.part','edit.part']:['make.part']
    const evidence=root?saved[key]={}:saved[key]
    for(const [j,file] of files.entries()){
      const path=folder+String(j+1).padStart(4,'0')+'/'
      if(root){
        evidence[file]=hash(path+'input.part')
        if(fixture) evidence.input=hash(path+'input.step')
        assert.equal(existsSync(path+'output.step'),file==='base.part')
        if(file==='base.part') evidence.stock=hash(path+'output.step')
        else evidence.message=readFileSync(path+'stderr.txt','utf8').trim().replace(/^error: .*?input\.part:/,'')
      }
      assert.equal(evidence[file],hash(suite+file))
      if(file==='base.part') assert.match(evidence.stock,/^[0-9a-f]{64}$/)
    }
    if(fixture){
      const filename=family==='fixture-void-outside'?'void-outside-its-shell.stp':'assembly-naming-a-missing-part.stp'
      assert.equal(evidence.input,hash(suite+'input.step'))
      assert.equal(evidence.input,hash('upstream/suite/fixtures/step/'+filename))
    }
    assert(detail.endsWith(evidence.message))
    assert.match(evidence.message,/^[1-9]\d*:[1-9]\d*: /)
    if(!prior){
      if(group!=='remaining') assert.deepEqual(evidence,saved[(group==='repeat'?'pilot':'controls')+'/'+id])
      assert(expected.delete(id))
    }
  }
}
assert.equal(expected.size,0)
assert.equal(Object.keys(saved).length,43)
if(root) console.log(JSON.stringify(saved,null,2))
