// Check the two recordings, including judge-generated auxiliary operations.
// Hash STEP bytes opaquely. No geometry processing or compiler invocation.
import assert from 'node:assert/strict'
import {readFileSync, readdirSync, existsSync} from 'node:fs'
import {createHash} from 'node:crypto'

const root = process.argv[2]
const pilotOnly = process.argv[3] === '--v027-pilot'
const v027 = pilotOnly || process.argv[3] === '--v027'
assert(root, 'expected a directory with pilot and confirm recordings')
const hash = data => createHash('sha256').update(data).digest('hex')
const lines = path => readFileSync(path,'utf8').trim().split('\n')
const json = path => JSON.parse(readFileSync(path))
const seen = new Set()
console.log('id,calls,exports,import_call,import_sha256,manifest_sha256')
for (const group of (pilotOnly ? ['pilot'] : ['pilot','confirm'])) {
  const run = root+'/'+group
  const base = 'pilots/main16b8'+(group==='pilot' ? '' : '/confirm')
  const ids = lines(base+'/selection.ids')
  assert.deepEqual(lines(run+'/order.ids'),ids)
  const sessions = readdirSync(run+'/session-1')
  assert.equal(sessions.length,1)
  const report = json(run+'/report.json')
  assert.equal(report.kernel.version,v027 ? 'partup 0.2.7 / Quiddity 0.7.3' : 'partup 0.2.6 / Quiddity 0.7.3')
  assert.deepEqual(report.cases.map(c=>c.id),ids)
  for (const [i,c] of report.cases.entries()) {
    assert(!seen.has(c.id))
    seen.add(c.id)
    const folder = run+'/session-1/'+sessions[0]+'/'+String(i).padStart(5,'0')
    const calls = readdirSync(folder).filter(n=>/^\d{4}$/.test(n)).sort()
    const manifest = []
    let previous, count=0, imported='', call=''
    for (const [index,n] of calls.entries()) {
      assert.equal(Number(n),index+1)
      const dir = folder+'/'+n+'/'
      const source = readFileSync(dir+'input.part')
      assert(source.toString().startsWith('partdown 2\n'))
      let input=''
      if (existsSync(dir+'input.step')) {
        assert(!imported && previous && source.includes('import("input.step")'))
        input = hash(readFileSync(dir+'input.step'))
        assert.equal(input,previous)
        imported=input
        call=n
      }
      previous = existsSync(dir+'output.step') ? hash(readFileSync(dir+'output.step')) : ''
      if (previous) count++
      manifest.push([n,hash(source),input,previous])
    }
    const crown = c.family==='fillet-crowned-bar-on-a-hub-in-two-calls'
    assert.equal(Boolean(imported),!crown)
    assert.deepEqual(c.checks.filter(x=>x.clause==='B17').map(x=>x.ok),crown ? [] : [true])
    console.log([c.id,calls.length,count,call,imported,hash(JSON.stringify(manifest))].join(','))
  }
}
assert.equal(seen.size,pilotOnly ? 9 : 35)
