// Check recordings without generating geometry or changing any judge mark.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync, readdirSync, existsSync} from 'node:fs'
const text = p => readFileSync(p,'utf8')
const json = p => JSON.parse(text(p))
const sha = p => createHash('sha256').update(readFileSync(p)).digest('hex')
const root = process.argv[2]
const ids = new Set()
let skipped=0, programs=0
console.log('id,programs,diagnosis,stock_step_sha256,volume_mm3,expected_mm3')
for(const batch of ['nine','confirm']) {
  const dir=root+'/'+batch
  const base='pilots/profile-guard/'+(batch==='nine'?'':'confirm/')
  const session=readdirSync(dir+'/session-1')
  assert.equal(session.length,1)
  const run=dir+'/session-1/'+session[0]
  assert(!text(run+'/version.txt').includes('Raw profiles: true'))
  assert.equal(text(dir+'/order.ids'),text(base+'selection.ids'))
  const report=json(dir+'/report.json')
  assert.equal(report.kernel.version,'partup 0.2.6 / Quiddity 0.7.3')
  assert.deepEqual(report.cases.map(c=>c.id),text(dir+'/order.ids').trim().split('\n'))
  for(const [i,c] of report.cases.entries()) {
    const id=c.id, src='suite/cases/'+id, folder=run+'/'+String(i).padStart(5,'0')
    assert(!ids.has(id))
    ids.add(id)
    const files=readdirSync(src).filter(f=>f.endsWith('.part'))
    const calls=readdirSync(folder).map(n=>folder+'/'+n)
    if(c.family!=='touching-curved-profiles') {
      const reason=json(src+'/index.json').unsupported
      assert.equal(reason,'raw multi-loop constructor input')
      assert.equal(c.result,'unsupported')
      assert.equal(files.length,0)
      assert.equal(calls.length,1)
      assert.deepEqual(readdirSync(calls[0]),['unsupported.txt'])
      assert.equal(text(calls[0]+'/unsupported.txt'),reason)
      skipped++
      console.log([id,0,reason,'','',''].join(','))
      continue
    }
    assert.equal(c.result,'1e-7')
    assert.equal(files.length,8)
    const sources=calls.filter(p=>existsSync(p+'/input.part')).map(p=>sha(p+'/input.part'))
    for(const f of files) assert(sources.includes(sha(src+'/'+f)),f)
    programs+=files.length
    const stock=folder+'/0001'
    assert.equal(sha(stock+'/input.part'),sha(src+'/a.part'))
    const m=json(stock+'/measurements.json')
    assert.equal(m.sha256,sha(stock+'/output.step'))
    const {profile,kind,angle,height}=c.a
    const x=profile[0][0].line[0][0]
    const {radius:r,center}=profile[1][0].arc
    const s=4*r, hole=Math.PI*r*r
    assert.deepEqual(center,[x+r,s/2])
    assert.deepEqual(profile[0].map(l=>l.line[0]),[[x,0],[x+s,0],[x+s,s],[x,s]])
    const expected=kind==='extrude' ? height*(s*s-hole) :
      angle*(s*s*(x+s/2)-hole*center[0])
    assert(Math.abs(m.quiddity[0]-expected)<1e-7)
    console.log([id,files.length,c.result,m.sha256,m.quiddity[0],expected].join(','))
  }
}
assert.equal(ids.size,16)
assert.equal(skipped,10)
assert.equal(programs,48)
