// Independent projection bounds and Green integral for the two diagnostic wedges.
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const point = process.argv.includes('--point')
const union = process.argv.includes('--union')
const source = readFileSync(new URL(union ? 'union.part' : point ? 'point.part' : 'curve.part',import.meta.url),'utf8')
const dot = (a,b) => a.reduce((s,x,i) => s+x*b[i],0)
const cross = (a,b) => a.map((_,i) => a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3])
const det = ([x,y],[u,v]) => x*v-y*u
const interior=[]
const wedges = source.replace('xy(0)','place(origin: [0,0,0], z: [0,0,1], x: [1,0,0])').split('  sketch ').slice(1).map(block => {
  const [origin,z,x,...points] = [...block.matchAll(/\[[-.\d, ]+\]/g)].map(m=>JSON.parse(m[0]))
  assert.equal(points.length,5)
  assert(Math.abs(dot(z,z)-1)+Math.abs(dot(x,x)-1)+Math.abs(dot(z,x)) < 1e-14)
  const height = Number(block.match(/extrude\(\w+, ([\d.]+)\)/)[1])
  return {origin,z,x,y:cross(z,x),points,height}
})
assert.equal(wedges.length,2)
const normal = cross(wedges[0].z,wedges[1].z)
const n = normal.map(v=>v/Math.hypot(...normal))
console.log('separating normal',n)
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
  wedges[k].polygon=[...controls,tip].map(world)
  const middle=world(points[0].map((v,d)=>(v+points[3][d])/2))
  const start=world(tip), level=union?-0.5:point?-10.7:-29.5
  const fraction=(level-dot(n,start))/(dot(n,middle)-dot(n,start))
  assert(fraction>0.1&&fraction<0.9)
  interior.push(start.map((v,i)=>v+fraction*(middle[i]-v)))
  const distances = controls.map(([a,b])=>dot(n,origin)+a*dot(n,x)+b*dot(n,y))
  if (union) {
    assert(distances.every(h=>k===0 ? h < -1.948 : h > -1.202))
    // Each prism also contains material outside the other.
    if(k===0)assert([...controls,tip].every(([r])=>r<2.425))
    else {
      assert(world(tip)[0]>5.98)
      assert(dot(n,start)>-1.202)
    }
  }
  else if (point) assert(distances.every(h=>k===0 ? h > -8.972 : h < -9.345))
  else assert(distances.every(h=>k===0 ? h < -30 : h > -28.89))
  // Positive pairwise determinants give strictly increasing polar
  // angle about the closing vertex. The inner controls bow away from
  // the chord, so the open chord triangle lies inside the sector.
  const rays=controls.map(([r,s])=>[r-tip[0],s-tip[1]])
  for(let i=0;i<3;i++)for(let j=i+1;j<4;j++)assert(det(rays[i],rays[j])>0)
  const fromFirst=([r,s])=>[r-rays[0][0],s-rays[0][1]]
  for(const ray of rays.slice(1,3))assert(det(fromFirst(rays[3]),fromFirst(ray))<0)
  if(!union){
    // The two difference controls have the stronger convexity property.
    const polygon = [...controls,tip]
    for(let i=0;i<5;i++){
      const rel = j=>polygon[(i+j)%5].map((v,d)=>v-polygon[i][d])
      for(let j=2;j<5;j++)assert(det(rel(1),rel(j))>0)
    }
  }
  let twiceArea = det(points[3],tip)+det(tip,points[0])
  for(let i=0;i<4;i++)for(let j=1;j<4;j++)twiceArea+=j*det(coeff[i],coeff[j])/(i+j)
  wedges[k].area=twiceArea/2
  if(union && k===1){
    // The second sector closes at local zero. Integrate the moment
    // over radial fraction r, whose area element is r det(q,q') dr dt.
    assert.deepEqual(tip,[0,0])
    const h=coeff.map(([u,v])=>u*dot(n,x)+v*dot(n,y))
    h[0]+=dot(n,origin)
    let moment=0
    for(let i=0;i<4;i++)for(let j=1;j<4;j++)for(let l=0;l<4;l++)
      moment+=j*det(coeff[i],coeff[j])*h[l]/(3*(i+j+l))
    wedges[k].moment=moment
  }
  console.log({distances,volume:height*twiceArea/2})
}
// Interior points of the two chord triangles at the same projection.
// Solve p0 + u z0 = p1 + v z1. Both axial coordinates must be internal.
const delta=interior[1].map((v,i)=>v-interior[0][i])
const [a,b]=wedges.map(w=>w.z)
const den=dot(n,cross(a,b))
const u=dot(n,cross(delta,b))/den,v=dot(n,cross(delta,a))/den
console.log({u,v,common:interior[0].map((x,i)=>x+u*a[i])})
assert(u>0&&u<wedges[0].height&&v>0&&v<wedges[1].height)
assert(Math.hypot(...delta.map((d,i)=>d-u*a[i]+v*b[i]))<1e-12)

if(union){
  const [left,right]=wedges
  // Each axial position is linear in the two profile points. Bound
  // both over their control hulls, even for nonmatching projections.
  for(const p of left.polygon)for(const q of right.polygon){
    const d=q.map((x,i)=>x-p[i])
    const s=dot(n,cross(d,b))/den,t=dot(n,cross(d,a))/den
    assert(1.32<s && s<5.65 && s<left.height)
    assert(3.07<t && t<7.04 && t<right.height)
  }
  // The full right profile projects strictly between the left tip
  // and its curved wall. Hence only straight sides set the width.
  const tip=left.polygon[4],top=dot(n,tip)
  assert(right.polygon.every(p=>dot(n,p)<top && dot(n,p)>-1.202))
  const side=i=>left.polygon[i].map((x,j)=>x-tip[j])
  const slope=Math.abs(dot(a,cross(side(0),side(3))))/(dot(n,side(0))*dot(n,side(3)))
  const overlap=slope*(top*right.area-right.moment)/den
  assert(overlap>0&&overlap<Math.min(left.area*left.height,right.area*right.height))
  const volume=(s,t)=>s*left.area+t*right.area-overlap
  console.log({slope,overlap,expected:volume(left.height,right.height)})
  for(const [s,t,quiddity,occt] of [
    [12,right.height,54.5959183185083,54.595918318508254],
    [left.height,15,53.749488133576925,53.749488133576875],
    [12,15,55.23156689975165,55.231566899751606]
  ]){
    console.log(s,t,volume(s,t))
    for(const measured of [quiddity,occt])assert(Math.abs(measured-volume(s,t))<1e-10)
  }
}

if(!point){
  const archive=name=>JSON.parse(gunzipSync(readFileSync(new URL(name+'.json.gz',import.meta.url))))
  const prior=archive('../fix160/remaining'), current=archive('report')
  const ids=readFileSync(new URL('selected.ids',import.meta.url),'utf8').trim().split('\n')
  assert.equal(new Set(ids).size,3)
  assert.deepEqual(current.cases.map(c=>c.id).sort(),ids)
  for(const key of ['suite','contract','kernel','tolerance','unsupported'])assert.deepEqual(current[key],prior[key])
  for(const c of current.cases){
    const old=prior.cases.find(p=>p.id===c.id)
    assert(['unsupported','refused'].includes(c.outcome))
    for(const key of ['a','b','test','family','outcome','why'])assert.deepEqual(c[key],old[key])
  }
}
