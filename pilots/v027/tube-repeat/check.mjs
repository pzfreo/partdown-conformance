import {readFileSync,readdirSync,existsSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const base='pilots/v027/tube-repeat/'
const read=p=>readFileSync(p,'utf8')
const ids=p=>read(base+p+'.ids').trim().split('\n')
const hash=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
const ledger=new Map(read('results/cases.csv').trim().split('\n').slice(1)
  .map(l=>l.split(',')).filter(r=>r[5].includes('/tube-repeat/')).map(r=>[r[0],r[5]]))
assert.deepEqual([...ledger.keys()],ids('tubes'))
const root=process.argv[2]
const saved=root?[]:read(base+'calls.csv').trim().split('\n').slice(1)
const rows=['id,count,all_source,all_step,each_source,each_step']
for(const run of ['pilot','remaining']){
  const report=JSON.parse(read(root ? root+'/'+run+'/report.json' : base+run+'.json'))
  assert.equal(report.kernel.version,'partup 0.2.7 / Quiddity 0.7.3')
  assert.deepEqual(report.cases.map(c=>c.id),ids(run==='pilot'?'selection':run))
  const dir=root+'/'+run+'/session-1/'
  const sessions=root?readdirSync(dir):[]
  if(root) assert.equal(sessions.length,1)
  for(const [i,c] of report.cases.entries()){
    const {id,a}=c
    const old=JSON.parse(read('results/'+ledger.get(id))).cases.find(x=>x.id===id)
    if(!root) assert.deepEqual(c,old)
    else assert.deepEqual(c.a,old.a)
    assert(ledger.delete(id))
    assert.equal(c.result,'1e-7')
    assert.deepEqual(c.checks.map(k=>[k.clause,k.ok]),[['B1',true],['B28',true],['B28',true]])
    const suite='suite/cases/'+id+'/'
    const all=read(suite+'all.part'),each=read(suite+'each.part')
    const ring=a.frame.origin[0],n=2*ring,r=a.radius,h=a.height
    assert([8,24,60].includes(n))
    assert.equal(a.kind,'cylinder')
    assert.equal(c.test,'booleans/patterns/ring-of-pins-in-one-operation')
    const pins=[...each.matchAll(/tube\(along: (\[\[.*?\]\]), d: ([0-9.]+)\)/g)]
    assert.equal(pins.length,n)
    assert.equal(each.match(/union\(/g).length,n-1)
    assert(!each.includes('repeat(')&&!all.includes('union('))
    assert(all.includes('solid0 = '+pins[0][0]+'\n'))
    assert.equal(all.match(/tube\(/g).length,1)
    const offsets=pins.map(([,coords,diameter],j)=>{
      const [[x,y,z],end]=JSON.parse(coords)
      assert.deepEqual(end,[x,y,h])
      assert.equal(z,0)
      assert.equal(+diameter,2*r)
      const angle=2*Math.PI*j/n
      assert(Math.hypot(x-ring*Math.cos(angle),y-ring*Math.sin(angle))<1e-12)
      const raw=coords.slice(2,coords.indexOf(']')).split(', ')
      return '['+(x===ring?'0':raw[0]+' - ('+ring+')')+', '+raw[1]+', 0]'
    })
    assert.equal(all.match(/repeat\(/g).length,1)
    assert(all.includes('repeat(solid0, at: ['+offsets.join(', ')+'])'))
    const d=2*ring*Math.sin(Math.PI/n)
    assert(d<2*r && 2*ring*Math.sin(2*Math.PI/n)>2*r)
    const theta=Math.acos(d/(2*r))
    const section=n*r*r*(Math.PI-2*theta+Math.sin(2*theta))
    const volume=section*h,area=2*section+n*r*h*(2*Math.PI-4*theta)
    assert.deepEqual(c.ops.map(o=>o.op),['all at once ×'+n,'one at a time ×'+n])
    for(const op of c.ops){
      assert.equal(op.outcome,'done')
      assert(Math.abs(op.volume-volume)<1e-10 && Math.abs(op.area-area)<1e-10)
    }
    const folder=dir+sessions[0]+'/'+String(i).padStart(5,'0')+'/'
    const row=root?[id,String(n)]:saved.shift().split(',')
    if(root){
      assert.equal(readdirSync(folder).filter(s=>/^\d{4}$/.test(s)).length,2*n)
      for(const k of [n+1,2*n]){
        const call=folder+String(k).padStart(4,'0')+'/'
        assert(!existsSync(call+'input.step'))
        row.push(hash(call+'input.part'),hash(call+'output.step'))
      }
    }
    assert.deepEqual(row.slice(0,2),[id,String(n)])
    assert.equal(row[2],hash(suite+'all.part'))
    assert.equal(row[4],hash(suite+'each.part'))
    for(const k of [3,5])assert.match(row[k],/^[a-f0-9]{64}$/)
    rows.push(row.join(','))
  }
}
assert.equal(ledger.size,0)
assert.equal(saved.length,0)
if(root)console.log(rows.join('\n'))
