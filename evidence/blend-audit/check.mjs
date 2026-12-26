// Read only the stock and request. Never consult the target solid.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const read = name => readFileSync(new URL('../../results/'+name, import.meta.url), 'utf8')
const rows = read('cases.csv').trim().split('\n').slice(1).map(s => s.split(','))
const records = new Map(rows.filter(r => /^(pilot|round)27\/record.json$/.test(r[5])).map(r => [r[0],r]))
assert.equal(records.size,72)
const sub = (a,b) => [a[0]-b[0],a[1]-b[1]]
const dot = (a,b) => a[0]*b[0]+a[1]*b[1]
const norm = a => Math.hypot(...a)
const counts = {}
console.log('id,action,witness,side_index,request_value,circular_rho,intervening_width,offset_curvature')
for (const part of ['pilot','round']) for (const {a,id,feature:f} of JSON.parse(read(part+'27/record.json')).cases) {
  const row = records.get(id)
  assert.equal(row[9],f.act)
  assert.equal(row[11],'no direct '+f.act+' mapping')
  assert(records.delete(id))
  counts[f.act] = (counts[f.act]??0)+1
  assert.equal(a.kind,'extrude')
  assert.deepEqual(a.frame,{origin:[0,0,0],x:[1,0,0],y:[0,1,0],z:[0,0,1]})
  assert.equal(a.profile.length,1)
  const sides = a.profile[0].map(s=>s.line)
  const n = sides.length
  const v = sides.map(([p,q],i)=>{
    assert.deepEqual(q,sides[(i+1)%n][0])
    assert(norm(sub(p,q))>0)
    return p
  })
  assert(f.size>0 && f.points.length)
  const faces = f.act==='fillet_faces'
  const indices = f.points.map(p=>{
    assert(p[2]>0 && p[2]<a.height)
    const hits = []
    sides.forEach(([u,w],i)=>{
      const d = sub(w,u), h = sub(p,u)
      if (faces) {
        const t = dot(d,h)/dot(d,d)
        if(t>0 && t<1 && Math.abs(d[0]*h[1]-d[1]*h[0])<1e-10*norm(d)) hits.push(i)
      } else if (norm(h)===0) hits.push(i)
    })
    assert.equal(hits.length,1,id)
    return hits[0]
  })
  assert.equal(new Set(indices).size,indices.length)
  if (faces) {
    assert.equal(indices.length,2)
    assert.equal((indices[0]+2)%n,indices[1])
    assert(n>3)
  } else assert(f.radii.length===1 && f.radii[0]>0)
  indices.forEach((i,k)=>{
    let rho='', width='', curvature=''
    if (faces) width=norm(sub(v[indices[1]],v[(indices[0]+1)%n]))
    if (f.act==='fillet_g2') curvature=1/f.size
    if (f.act==='fillet_conic') {
      const incoming=sub(v[i],v[(i+n-1)%n]), outgoing=sub(v[(i+1)%n],v[i])
      const cosine=dot(incoming,outgoing)/(norm(incoming)*norm(outgoing))
      assert(Math.abs(cosine)<1)
      const weight=Math.sqrt((1+cosine)/2)
      rho=weight/(1+weight)
      assert(Math.abs(rho-f.radii[0])>1e-9,id)
    }
    console.log([id,f.act,k,i,faces?f.size:f.radii[0],rho,width,curvature].join(','))
  })
}
assert.equal(records.size,0)
assert.deepEqual(counts,{fillet_conic:24,fillet_g2:24,fillet_faces:24})

// Curved-stock follow-up. Verify the named wall is planar on the post.
const posts = new Set(rows.filter(r=>r[11]==='no direct fillet_g2 mapping' &&
  r[8]==='blend-post-foot-on-a-ball-by-kind').map(r=>r[0]))
assert.equal(posts.size,4)
for (const part of ['pilot','round']) for (const {a,id,feature:f} of JSON.parse(read(part+'122/record.json')).cases) {
  if (!posts.delete(id)) continue
  assert.equal(f.act,'fillet_g2')
  assert.equal(f.points.length,1)
  assert(f.size>0 && f.radii.length===1 && f.radii[0]>0)
  assert.equal(a.kind,'boolean')
  assert.equal(a.op,'union')
  assert.equal(a.a.kind,'sphere')
  assert.equal(a.b.kind,'box')
  assert.deepEqual(a.a.frame.origin,[0,0,0])
  const {origin,...axes}=a.b.frame
  assert.deepEqual(axes,{x:[1,0,0],y:[0,1,0],z:[0,0,1]})
  const [p]=f.points
  assert(Math.abs(Math.hypot(...p)-a.a.radius)<1e-10)
  assert.equal(p[0],origin[0])
  for (const j of [1,2]) assert(p[j]>origin[j] && p[j]<origin[j]+a.b.size[j])
  console.log([id,f.act,0,'xmin',f.radii[0],'','',1/f.size].join(','))
}
assert.equal(posts.size,0)
