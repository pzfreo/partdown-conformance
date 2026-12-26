// Input audit only. No geometry generation, sampling or judge calls.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'

const rows = path => readFileSync(path, 'utf8').trim().split('\n').map(line => line.split(','))
const held = new Set(rows('evidence/holds/lead-overlap.csv').map(row => row[0]))
const ids = rows('suite/inventory.csv').filter(row => row[4] === 'periodic control spline')
  .map(row => row[0]).sort()
assert.deepEqual(ids, ['fillet-surface-pair-matrix-09c377f2ba621343',
                       'fillet-surface-pair-matrix-5abbb4a875584fcb'])
const {cases} = JSON.parse(gunzipSync(readFileSync('results/frozen/report.json.gz')))

for (const id of ids) {
  assert(!held.has(id))
  const request = cases.find(c => c.id === id)
  assert.equal(request.outcome, 'unsupported')
  const {ctrl, knots, degree} = request.a.a.profile[0][0].spline
  assert.equal(degree, 5)
  assert.deepEqual(knots, Array.from({length: ctrl.length + 6}, (_, i) => i))
  assert.deepEqual(ctrl.slice(-5), ctrl.slice(0, 5))

  // All coordinates here fit exactly on the 2^-128 grid, including
  // the small ordinate near zero. Multiplication by a power of two
  // preserves the binary significand. BigInt rejects non-integers.
  let differences = ctrl.map(point => point.map(x => BigInt(x * 2 ** 128)))
  for (let order = 1; order <= 4; order++) {
    differences = differences.slice(1).map((p, i) => p.map((x, j) => x - differences[i][j]))
  }
  for (let i = 0; i < ctrl.length - 5; i++) {
    const [x, y] = differences[i]
    const [u, v] = differences[i + 1]
    assert.notEqual(x * v - y * u, 0n, id + ' span ' + i)
  }
  console.log(id, ctrl.length - 5, 'spans with independent leading coefficients')
}
