// Read-only numeric comparison for two published planar section boundaries.
// This is not a STEP reader for the judge. Only the pinned files are accepted.
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'

function pinned(path, digest) {
  const data = readFileSync(path)
  assert.equal(createHash('sha256').update(data).digest('hex'), digest)
  return data.toString('utf8')
}
pinned(process.argv[2], '81230e027f4e218ebf50f03f983079a20aa5c81ed1653920d1cc2ac7f4e35ef3')
const step = pinned(process.argv[3], '32a8a46cd49df7975acfa59dbcb8567dbf975ed08ed41387fc7f785f24c1d7f4')
assert(step.includes("PRODUCT('Corona rim'"))
const entities = new Map([...step.matchAll(/^#(\d+)=(.*);$/gm)].map(m => [+m[1], m[2]]))
function segments(id) {
  const match = /^B_SPLINE_CURVE_WITH_KNOTS\('',3,\(([^)]+)\),\.UNSPECIFIED\.,\.F\.,\.F\.,\(([^)]+)\),\(([^)]+)\)/.exec(entities.get(id))
  assert(match)
  const controls = match[1].split(',').map(ref => {
    const point = /^CARTESIAN_POINT\('',\(([^)]+)\)\)$/.exec(entities.get(+ref.slice(1)))
    return point[1].split(',').map(Number)
  })
  const multiplicities = match[2].split(',').map(Number)
  const knots = match[3].split(',').map(Number)
  const n = knots.length - 1
  assert.deepEqual(multiplicities, [4, ...Array(n - 1).fill(3), 4])
  assert(knots.slice(1).every((t, i) => t > knots[i]))
  assert.equal(controls.length, 3 * n + 1)
  return Array.from({length: n}, (_, i) => controls.slice(i * 3, i * 3 + 4))
}
const add = (a,b) => a.map((x,i) => x + b[i])
const sub = (a,b) => a.map((x,i) => x - b[i])
const mul = (a,k) => a.map(x => x * k)
const dist = (a,b) => Math.hypot(...sub(a,b))
const lerp = (a,b,t) => add(mul(a,1-t), mul(b,t))
const deg = Math.PI / 180

// Algebra at the two default end heights only, in mm.
function stations(z) {
  assert(z === 0 || z === 32)
  const mean = z === 0 ? 52 + 14 * Math.cos(58 * deg) : 66 + 5 - 7.5
  return Array.from({length: 40}, (_, i) => {
    const a = i * 9 * deg
    const w = 0.5 * Math.sin(3*a + 20*deg) + 0.32 * Math.sin(5*a - 50*deg)
      + 0.22 * Math.cos(2*a + 10*deg)
    const r = mean + (z === 0 ? 4 : 11) * w
    return [r * Math.cos(a), r * Math.sin(a), z]
  })
}

// Match first and second derivatives across adjacent cubic intervals.
// Jacobi iteration contracts by 1/2 in the maximum norm.
function controls(p, alpha) {
  const n = p.length
  const h = p.map((q,i) => dist(q,p[(i+1)%n]) ** alpha)
  let m = p.map(() => [0,0,0])
  for (let iteration = 0; iteration < 70; iteration++) {
    m = p.map((q,i) => {
      const l = (i+n-1)%n, r = (i+1)%n
      const a = h[l], b = h[i]
      const rhs = mul(add(mul(sub(q,p[l]), b/a), mul(sub(p[r],q), a/b)), 3)
      return mul(sub(rhs,add(mul(m[l],b),mul(m[r],a))), 1/(2*(a+b)))
    })
  }
  return p.map((q,i) => {
    const r = (i+1)%n
    return [q, add(q,mul(m[i],h[i]/3)), sub(p[r],mul(m[r],h[i]/3)), p[r]]
  })
}

// The export splits two spans between topological edges. Recover each
// fraction from one tangent length, then check both pieces in full.
function split([a,b,c,d], t) {
  const x = lerp(a,b,t), y = lerp(b,c,t), z = lerp(c,d,t)
  const u = lerp(x,y,t), v = lerp(y,z,t), w = lerp(u,v,t)
  return [[a,x,u,w], [w,v,z,d]]
}
function check(z,ids) {
  const p = stations(z)
  const spans = ids.flatMap(segments)
  assert.equal(spans.length,42)
  const index = spans.map(([a]) => p.findIndex(b => dist(a,b)<1e-9))
  assert.equal(new Set(index.filter(i=>i>=0)).size,40)
  assert.equal(index.filter(i=>i<0).length,2)
  const complete = [], divided = []
  let maxSite = 0
  spans.forEach((span,j) => {
    const next = (j+1)%spans.length
    assert.deepEqual(span[3],spans[next][0])
    const i = index[j]
    if (i<0) return
    maxSite = Math.max(maxSite,dist(span[0],p[i]))
    const end = index[next]<0 ? (next+1)%spans.length : next
    assert.equal(index[end],(i+1)%p.length)
    if (index[next]<0) divided.push([i,span,spans[next]])
    else complete.push([i,span])
  })
  assert.equal(complete.length,38)
  const errors = {}
  for (const alpha of [0,0.5,1]) {
    const fit = controls(p,alpha)
    errors[alpha] = Math.max(...complete.flatMap(([i,v]) =>
      [1,2].map(k=>dist(v[k],fit[i][k]))))
  }
  const fit = controls(p,0.5)
  const divisions = divided.map(([i,left,right]) => {
    const t = dist(left[1],left[0])/dist(fit[i][1],fit[i][0])
    assert(t>0 && t<1)
    const expected = split(fit[i],t).flat()
    const max = Math.max(...[...left,...right].map((v,k)=>dist(v,expected[k])))
    return {station:i, fraction:t, max_mm:max}
  })
  assert(maxSite<1e-12 && errors[0.5]<1e-12 && errors[0]>0.03 && errors[1]>0.03)
  assert.deepEqual(divisions.map(d=>d.station),[13,26])
  assert(divisions.every(d=>d.max_mm<1e-12))
  return {z, ids, max_site_mm:maxSite, complete_control_max_mm:errors, divisions}
}
console.log(JSON.stringify([check(0,[43216,43261]),check(32,[43127,43300])],null,2))
