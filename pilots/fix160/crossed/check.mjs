import {gunzipSync} from "node:zlib"
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const dot = (a,b) => a.reduce((s,x,i) => s+x*b[i],0)
const cross = (a,b) => a.map((_,i) => a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3])
const det = ([x,y],[u,v]) => x*v-y*u
const sub=(a,b)=>a.map((x,i)=>x-b[i])
for(const name of ['a580','d990','e67c']){
  const source=readFileSync(new URL(name+'.part',import.meta.url),'utf8')
    .replace('xy(0)','place(origin: [0,0,0], z: [0,0,1], x: [1,0,0])')
  const wedges = source.split('  sketch ').slice(1).map(block => {
    const [origin,z,x,...points] = [...block.matchAll(/\[[-.\d, ]+\]/g)].map(m=>JSON.parse(m[0]))
    assert.equal(points.length,5)
    assert(Math.abs(dot(z,z)-1)+Math.abs(dot(x,x)-1)+Math.abs(dot(z,x)) < 1e-14)
    const height = Number(block.match(/extrude\(\w+, ([\d.]+)\)/)[1])
    return {origin,z,x,y:cross(z,x),points,height}
  })
  assert.equal(wedges.length,2)
  const normal = cross(wedges[0].z,wedges[1].z)
  const n = normal.map(v=>v/Math.hypot(...normal))
  for (const [k,{origin,z,x,y,points,height}] of wedges.entries()) {
    assert(Math.abs(dot(n,z)) < 1e-14)
    const tip = points.pop()
    const t = [0]
    for(let i=1;i<4;i++){
      const [dx,dy] = points[i].map((v,j)=>v-points[i-1][j])
      t.push(t[i-1]+Math.sqrt(Math.hypot(dx,dy)))
    }
    // Lagrange power coefficients for each planar coordinate on [0,1].
    const knots = t.map(v=>v/t[3])
    const coeff = Array.from({length:4},()=>[0,0])
    for(const [i,p] of points.entries()){
      let basis=[1]
      for(const [j,u] of knots.entries()){
        if(j===i)continue
        basis=Array.from({length:basis.length+1},(_,r)=>
          ((basis[r-1]??0)-u*(basis[r]??0))/(knots[i]-u))
      }
      basis.forEach((v,r)=>p.forEach((a,d)=>coeff[r][d]+=v*a))
    }
    const controls = [points[0],points[0].map((v,d)=>v+coeff[1][d]/3),
      points[0].map((v,d)=>v+(2*coeff[1][d]+coeff[2][d])/3),points[3]]
    const world=([a,b])=>origin.map((v,i)=>v+a*x[i]+b*y[i])
    assert.deepEqual(tip,[0,0])
    // Strict polar order gives a simple boundary after radial closure.
    for(let i=0;i<3;i++)for(let j=i+1;j<4;j++)assert(det(controls[i],controls[j])>0)
    let twiceArea=0
    for(let i=0;i<4;i++)for(let j=1;j<4;j++)twiceArea+=j*det(coeff[i],coeff[j])/(i+j)
    console.log(name,k,'isolated volume',height*twiceArea/2)
    wedges[k].wall=controls.map(world)
  }
  function verify(label,[a,b]){
    // Strict monotonicity of both cubic projections gives one ruling
    // on each wall at every shared transverse coordinate.
    const intervals=[a,b].map(({wall})=>{
      const h=wall.map(p=>dot(n,p))
      const sign=Math.sign(h[3]-h[0])
      assert(h.slice(1).every((v,i)=>sign*(v-h[i])>0))
      return [Math.min(...h),Math.max(...h)]
    })
    const width=Math.min(...intervals.map(x=>x[1]))-Math.max(...intervals.map(x=>x[0]))
    assert(width>0.28)
    // Solve p+s*z0=q+t*z1. Bound s,t by the 16 control pairs.
    const ranges=[cross(b.z,n),cross(a.z,n)].map((axis,k)=>{
      const values=a.wall.flatMap(p=>b.wall.map(q=>dot(sub(q,p),axis)/dot(normal,n)))
      const lo=Math.min(...values),hi=Math.max(...values)
      assert(lo>0.24 && hi<[a,b][k].height-0.24)
      return [lo,hi].map(v=>v.toFixed(6))
    })
    console.log(name,label,width.toFixed(6),ranges)
  }
  verify('control',wedges)
  // Check the benchmark spans directly from Springcraft's own controls.
  const {cases}=JSON.parse(gunzipSync(readFileSync(new URL('../remaining.json.gz',import.meta.url))))
  const c=cases.find(row=>row.id.startsWith('spline-prisms-'+name))
  const reverse=c.why.startsWith('b ∩ a')
  const operation=reverse?'reverse-intersection':'moved-intersection'
  const original=readFileSync(new URL('../../../suite/cases/'+c.id+'/'+operation+'.part',import.meta.url),'utf8')
  for(const line of original.split('\n').filter(s=>s.includes('sketch ')||s.includes('extrude(')))
    assert(source.includes(line.replace('xy(0)','place(origin: [0,0,0], z: [0,0,1], x: [1,0,0])')))
  const spans=[...c.why.matchAll(/extrusion face (\d+) of solid 0 of input (\d+)/g)]
  assert.equal(spans.length,2)
  for(const [,face,index] of spans){
    const {origin,x,y}=wedges[index]
    const {ctrl,knots,degree}=((index==='0')!==reverse?c.a:c.b).profile[0][0].spline
    assert.equal(degree,3)
    assert(knots.every((v,i)=>v===i))
    const start=Number(face)-2
    const p=ctrl.slice(start,start+4).map(([u,v])=>origin.map((w,i)=>w+x[i]*u+y[i]*v))
    wedges[index].wall=[[1,4,1,0],[0,4,2,0],[0,2,4,0],[0,1,4,1]].map(weights=>
      origin.map((_,i)=>weights.reduce((s,w,j)=>s+w*p[j][i],0)/6))
  }
  verify('original',wedges)
}
