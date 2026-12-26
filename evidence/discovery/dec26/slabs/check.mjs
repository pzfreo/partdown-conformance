// Compare archived scalar coefficients with heights at their Greville sites.
// No CAD operations, program generation or reader calls.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'

const sum = a => a.reduce((s,x)=>s+x,0)
const dot = (a,b) => sum(a.map((x,i)=>x*b[i]))
function grid(knots,n) {
  assert.equal(knots.length,n+4)
  assert.deepEqual(knots.slice(0,4),[0,0,0,0])
  assert.deepEqual(knots.slice(-4),[1,1,1,1])
  assert(knots.every((v,i)=>!i || v>=knots[i-1]))
  const sites = Array.from({length:n},(_,i)=>sum(knots.slice(i+1,i+4))/3)
  return sites.map(t=>{
    // Cox-de Boor recursion. At the right boundary use the last span.
    let row = knots.slice(1).map((end,i)=>Number(t===1 ? i===n-1 : knots[i]<=t && t<end))
    const term = (weight,length)=>length===0 ? 0 : weight/length
    for(let p=1;p<=3;p++) {
      row = row.slice(1).map((_,i)=>
        term((t-knots[i])*row[i],knots[i+p]-knots[i]) +
        term((knots[i+p+1]-t)*row[i+1],knots[i+p+1]-knots[i+1]))
    }
    assert(row.every(x=>x>=0))
    assert(Math.abs(sum(row)-1)<1e-14)
    assert(Math.abs(dot(row,sites)-t)<1e-14)
    return {t,row}
  })
}

function witness({knots_u,knots_v,heights:h}) {
  const u = grid(knots_u,h.length), v = grid(knots_v,h[0].length)
  assert(h.every(row=>row.length===v.length && row.every(Number.isFinite)))
  const corners = [h[0],h.at(-1)].flatMap(row=>[row[0],row.at(-1)])
  assert(Math.max(...corners)>Math.min(...corners))
  const positive = Math.min(...h.flat())>0
  if(!positive) assert(Math.min(...corners)<0)
  let best = {gap:0}
  for(const [i,a] of u.entries()) for(const [j,b] of v.entries()) {
    const z = dot(a.row,h.map(row=>dot(row,b.row)))
    const gap = Math.abs(z-h[i][j])
    if(gap>best.gap) best={i,j,u:a.t,v:b.t,control:h[i][j],z,gap}
  }
  let form = "noninterpolating"
  if (best.gap < 1e-12) {
    assert(u.length===4 && v.length===4)
    const [a,b,c,d] = corners
    const mixed = d-c-b+a
    for(const [i,x] of u.entries()) for(const [j,y] of v.entries()) {
      const z = a+(c-a)*x.t+(b-a)*y.t+mixed*x.t*y.t
      assert(Math.abs(h[i][j]-z)<1e-12)
    }
    form = Math.abs(mixed)<1e-12 ? "tilted_plane" : "bilinear"
  } else if (positive) assert(best.gap>0.59)
  return [positive?'positive':'negative_corner',form,u.length,v.length,
          best.i,best.j,best.u,best.v,best.control,best.z,best.gap]
}

const records = new Map()
console.log('id,record,first_path,occurrences,domain,form,nu,nv,i,j,u,v,coefficient_mm,height_mm,absolute_gap_mm')
for(const line of readFileSync('results/cases.csv','utf8').trim().split('\n')) {
  const fields = line.split(',')
  if(fields.at(-1)!=='no direct slab constructor') continue
  const id=fields[0], file=fields[5]
  if(!records.has(file)) records.set(file,JSON.parse(readFileSync('results/'+file)).cases)
  const request=records.get(file).find(c=>c.id===id)
  const slabs=new Map()
  function visit(obj,path) {
    if(!obj || typeof obj!=='object') return
    if(obj.kind==='slab') {
      const key=JSON.stringify(obj)
      if(!slabs.has(key)) slabs.set(key,{obj,path,count:0})
      slabs.get(key).count++
      return
    }
    for(const [k,v] of Object.entries(obj)) visit(v,path+'.'+k)
  }
  visit(request,'$')
  assert(slabs.size>0)
  for(const {obj,path,count} of slabs.values()) {
    console.log([id,file,path,count,...witness(obj)].join(','))
  }
}
