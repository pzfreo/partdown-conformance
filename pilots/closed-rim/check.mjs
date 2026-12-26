// Compare original PartUp inputs, STEP hashes and Quiddity's recorded measures.
// No worker calls. The area and volume expressions are independent controls.
import {readFileSync as read,readdirSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const hash=p=>createHash('sha256').update(read(p)).digest('hex')
const wanted=new Set(read('pilots/closed-rim/all.ids','utf8').trim().split('\n'))
let controls=0
console.log('id,base_sha256,edit_sha256,step_sha256,volume,area,delta_volume,delta_area')
for(const run of process.argv.slice(2)){
  const sessions=readdirSync(run+'/session-1')
  assert.equal(sessions.length,1)
  const rows=JSON.parse(read(run+'/report.json')).cases
  const ids=read(run+'/order.ids','utf8').trim().split('\n')
  assert.deepEqual(rows.map(c=>c.id),ids)
  for(const [i,c] of rows.entries()){
    const dir=run+'/session-1/'+sessions[0]+'/'+String(i).padStart(5,'0')
    const {id,feature:f}=c
    assert.equal(f.act,'fillet_variable')
    if(!wanted.delete(id)){
      assert.notEqual(f.size,f.radii[0])
      assert.equal(c.outcome,'unsupported')
      assert.equal(read(dir+'/0002/unsupported.txt','utf8'),'no direct fillet_variable mapping')
      controls++
      continue
    }
    assert.equal(c.result,'1e-7')
    assert.equal(c.a.kind,'cylinder')
    assert.deepEqual(f.radii,[f.size])
    const {height:h,radius:R}=c.a,r=f.size,p=Math.PI
    const v=p*R*R*h-2*p*((R-r)*r*r*(1-p/4)+r**3/6)
    const a=p*(R**2+(R-r)**2)+2*p*(R*(h-r)+r*((R-r)*p/2+r))
    const base=hash('suite/cases/'+id+'/base.part'),edit=hash('suite/cases/'+id+'/edit.part')
    assert.equal(hash(dir+'/0001/input.part'),base)
    assert.equal(hash(dir+'/0002/input.part'),edit)
    const step=hash(dir+'/0002/output.step')
    const m=JSON.parse(read(dir+'/0002/measurements.json'))
    assert.equal(m.sha256,step)
    assert.deepEqual(m.quiddity_issues,[])
    const [V,A]=m.quiddity
    assert(Math.abs(V-v)<1e-10 && Math.abs(A-a)<1e-10)
    console.log([id,base,edit,step,V,A,V-v,A-a].join(','))
  }
}
assert.equal(controls,6)
assert.equal(wanted.size,0)
