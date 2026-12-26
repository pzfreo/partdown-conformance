// Read only the pinned publisher's AP214 entities, in part coordinates.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { basename, join } from 'node:path'

const files = new Map()
const manifest = fs.readFileSync(new URL('files.tsv', import.meta.url), 'utf8')
for (const line of manifest.trim().split('\n')) {
  const [path, hash, size] = line.split('\t')
  const data = fs.readFileSync(join(process.argv[2], basename(path)))
  assert.equal(data.length, +size)
  assert.equal(createHash('sha1').update('blob ' + size + '\0').update(data).digest('hex'), hash)
  files.set(basename(path), data.toString())
}
const map = JSON.parse(files.get('parts.json'))
const source = name => files.get(name + '.part.txt').split('\n')
const near = (a,b) => Math.abs(a-b) < 1e-6
const dot = (a,b) => a.reduce((s,x,i) => s+x*b[i],0)

function part(code, name) {
  const key = 'NV-' + code
  assert.equal(map[key].file, name)
  const data = files.get([...files.keys()].find(f => f.startsWith(key + '_')))
  assert(data.includes("PRODUCT('" + key + "'") && data.includes('SI_UNIT(.MILLI.,.METRE.)'))
  const rows = new Map()
  for (const [,id,type,s] of data.matchAll(/^#(\d+)=([A-Z_0-9]+)\((.*)\);$/gm)) {
    rows.set(id, {id,type,s,refs:[...s.matchAll(/#(\d+)/g)].map(m => m[1])})
  }
  const all = t => [...rows.values()].filter(v => v.type === t)
  const xyz = id => rows.get(id).s.match(/\(([^()]+)\)/)[1].split(',').map(Number)
  const faces = all('ADVANCED_FACE')
  function axes(t) {
    return all(t).map(({id,refs,s}) => {
      const [p,n] = rows.get(refs[0]).refs
      const senses = faces.filter(f => f.refs.at(-1) === id).map(f => f.s.endsWith('.T.') ? 1 : -1)
      return {id,p:xyz(p),n:xyz(n),r:Number(s.split(',').at(-1)),senses}
    })
  }
  return {axes,vertices:all('VERTEX_POINT').map(v => xyz(v.refs[0]))}
}

assert.deepEqual(map['NV-HD-08L'].helpers,['hd_08l_t1','hd_08l_t1_t1'])
const peg = part('HD-08L','hd_08l')
const coaxial = ({r,p,n}) => near(r,2.2) && near(p[1],6) && near(p[2],-4.5) && near(Math.abs(n[0]),1)
const ends = peg.axes('CIRCLE').filter(coaxial).map(v => v.p[0])
assert.equal(peg.axes("CYLINDRICAL_SURFACE").filter(coaxial).length,2)
assert(peg.axes('CYLINDRICAL_SURFACE').filter(coaxial).every(v => v.senses.includes(1)))
assert.deepEqual([...new Set(ends)].sort((a,b)=>a-b),[9,12.15,12.95,13])
console.log('HD-08L peg circle stations', [...new Set(ends)])

for (const code of ['113','121']) {
  const name = 'tl_' + code + 'l'
  const planes = part('TL-'+code+'L',name).axes('PLANE').filter(v => v.senses.length &&
    near(dot(v.p,v.n),110*v.n[2]))
  assert.equal(planes.length, code==='113' ? 13 : 30)
  const lines = source(name)
  const seat = lines.find(s => s.includes('frame seat ='))
  const [origin,z] = [...seat.matchAll(/\[([^\]]+)\]/g)].map(m => m[1].split(',').map(Number))
  const length = Math.hypot(...z)
  function world([u,v]) {
    return [u, origin[1]+v*z[2]/length, origin[2]-v*z[1]/length]
  }
  // Match each straight sketch edge by both ends and the apex.
  for (const i of (code==='113' ? [19] : [22,30])) {
    const nodes = [...lines[i-1].matchAll(/(path|line|arc)\(\[([^\]]+)\]/g)]
      .map(([,op,p]) => ({op,p:p.split(',').map(Number)}))
    nodes.push({...nodes[0],op:'line'})
    const matches = new Set(), signs = new Set()
    let winding = 0
    for (let j=1;j<nodes.length;j++) {
      const a = nodes[j-1].p, b = nodes[j].p
      winding += a[0]*b[1]-b[0]*a[1]
      if (nodes[j].op!=='line' || Math.hypot(b[0]-a[0],b[1]-a[1])<1e-8) continue
      const left = world([a[0]+a[1]-b[1],a[1]+b[0]-a[0]])
      for (const {id,n,p,senses} of planes) {
        if ([a,b].every(q => near(dot(world(q),n),dot(p,n)))) {
          matches.add(id)
          for (const sense of senses) {
            const sign = Math.sign((dot(left,n)-dot(p,n))*sense)
            signs.add(sign)
          }
        }
      }
    }
    assert.equal(matches.size, {19:13,22:8,30:22}[i])
    assert(winding > 0)
    assert.deepEqual([...signs],[i===22 ? 1 : -1])
    console.log(name,i,planes.length,matches.size,...signs)
  }
}

const gear = part('DR-01','dr_01')
const cylinders = gear.axes('CYLINDRICAL_SURFACE')
for (const r of [13.6,15.4,2.19641376,3.64615645,5.15774840,6.61070382]) {
  const group = cylinders.filter(v => near(v.r,r))
  const count = group.reduce((s,v) => s+v.senses.length,0)
  assert.equal(group.length, r>10 ? 1 : 72)
  assert.equal(count, r>10 ? 36 : 72)
  console.log('DR-01',r,group.length,count)
}

const values = key => source('neck_core').find(s => s.includes('let '+key+' =')).match(/\[([^\]]+)\]/)[1].split(',').map(Number)
for (let k=1;k<=8;k++) {
  const code = 'NK-'+k+'1'
  assert.equal(map['NV-'+code].args,'k: '+k)
  const planes = part(code,'neck_core').axes('PLANE')
  const a = values('sweep_from')[k-1], b = a+values('sweep_turn')[k-1]
  for (const [deg,sense] of [[a-9,-1],[b+9,1],[a-0.8,1],[b+0.8,-1]]) {
    const t = deg*Math.PI/180
    const hits = planes.filter(({p,n}) => near(dot(p,n),0) && near(n[0],0) &&
      near(n[1],Math.cos(t)) && near(n[2],Math.sin(t)))
    assert.equal(hits.length,1)
    assert.deepEqual([...new Set(hits[0].senses)],[sense])
  }
  console.log(code,...[a-9,b+9,a-0.8,b+0.8].map(x=>x.toFixed(3)))
}
