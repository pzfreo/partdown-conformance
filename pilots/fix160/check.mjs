// Reconcile the original selection misses, repeated measurements and new marks.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
const read = path => readFileSync(new URL(path, import.meta.url))
const rows = path => read(path).toString().trim().split('\n').slice(1).map(line => line.split(','))
const cases = name => JSON.parse(gunzipSync(read(name + '.json.gz'))).cases
const old = new Map(rows('../cubic/edges.csv').map(([id,,,x,y,z]) => [id,[x,y,z].map(Number)]))
const edge = new Set()
for (const [id,batch,sha,x,y,z,q64,q256,occt] of rows('edges.csv')) {
  assert.deepEqual([x,y,z].map(Number),old.get(id))
  assert(old.delete(id))
  assert.match(sha,/^[0-9a-f]{64}$/)
  assert(cases(batch).some(c => c.id === id))
  for (const d of [q64,q256,occt]) assert(+d >= 0 && +d < 1e-6)
  edge.add(id)
}
assert.equal(old.size,0)
assert.equal(edge.size,44)
const all = [...cases('pilot'), ...cases('remaining')]
const passes = all.filter(c => c.outcome === 'pass')
assert.equal(passes.reduce((sum,c) => sum + c.checks.length,0),1703)
const totals = {}
for (const c of all) {
  const key = edge.has(c.id) ? 'stock edges' : c.family === 'spline-prisms' ? 'prisms'
    : c.family === 'paraboloid-tips' ? 'tips' : 'cam and prism rims'
  const row = totals[key] ??= {pass:0,fail:0,refused:0,unsupported:0}
  assert(Object.hasOwn(row,c.outcome))
  row[c.outcome]++
}
console.table(totals)
const failed = all.filter(c => c.outcome === 'fail')
assert.equal(failed.length,2)
const secondary = cases('occt-report')
const comparison = cases('occt-comparison')
for (const rows of [secondary,comparison]) {
  assert.deepEqual(rows.map(c => c.id),failed.map(c => c.id))
}
for (const c of secondary) {
  assert.equal(c.outcome,'timeout')
  assert.match(c.why,/volume.*60s/)
}
for (const c of comparison) {
  assert.equal(c.quiddity.outcome,'fail')
  assert.equal(c.occt.outcome,'timeout')
  assert(c.marks_differ)
}
