// Independent projection bounds and Green integral for the two diagnostic wedges.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const point = process.argv.includes('--point')
const source = readFileSync(new URL(point ? 'point.part' : 'wedges.part',import.meta.url),'utf8')
const dot = (a,b) => a.reduce((s,x,i) => s+x*b[i],0)
const cross = (a,b) => a.map((_,i) => a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3])
const det = ([x,y],[u,v]) => x*v-y*u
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
  const distances = [...controls,tip].map(([a,b])=>dot(n,origin)+a*dot(n,x)+b*dot(n,y))
  if (point) assert(distances.every(h=>k===0 ? h > -8.972 : h < -9.345))
  else assert(distances.every(h=>k===0 ? h < -30 : h > -28.89))
  // Both wedges have a simple boundary. The control polygon and closing
  // lines turn strictly left and each remaining vertex lies to their left.
  const polygon = [...controls,tip]
  for(let i=0;i<5;i++){
    const rel = j=>polygon[(i+j)%5].map((v,d)=>v-polygon[i][d])
    for(let j=2;j<5;j++)assert(det(rel(1),rel(j))>0)
  }
  let twiceArea = det(points[3],tip)+det(tip,points[0])
  for(let i=0;i<4;i++)for(let j=1;j<4;j++)twiceArea+=j*det(coeff[i],coeff[j])/(i+j)
  console.log({distances,volume:height*twiceArea/2})
}
