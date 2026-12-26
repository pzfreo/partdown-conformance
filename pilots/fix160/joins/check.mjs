import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
const rows=readFileSync(new URL("measurements.csv",import.meta.url),"utf8").trim().split("\n").slice(1)
assert.equal(rows.length,6)
const f=z=>10-z*z/8, slope=z=>-z/4
const R=0.5
function bisect(a,b,fn){
  if(!(fn(a)<0&&fn(b)>0))throw Error('bracket')
  for(let i=0;i<64;i++){
    const m=(a+b)/2
    if(fn(m)<0)a=m
    else b=m
  }
  return (a+b)/2
}
const area=z=>10*z-z**3/24
const vol=z=>100*z-5*z**3/6+z**5/320
for(const h of [.125,1]){
  const cz=h-R
  const t=bisect(-4,h,z=>z+R*slope(z)/Math.hypot(1,slope(z))-cz)
  const cr=f(t)-R/Math.hypot(1,slope(t))
  const arc=z=>R*R-z*z
  const integral=z=>(z*Math.sqrt(arc(z))+R*R*Math.asin(z/R))/2
  const A=z=>cr*z+integral(z)
  const V=z=>(cr*cr+R*R)*z-z**3/3+2*cr*integral(z)
  const rim=Math.PI*(vol(t)-vol(-4)+V(R)-V(t-cz))
  const corner=6*(area(t)-area(-4)+A(R)-A(t-cz))
  const b=bisect(-4,h,z=>R-Math.hypot(h-z,f(z)-f(h)))
  const r1=f(b),r2=f(h)-R
  const bevel=Math.PI*(vol(b)-vol(-4)+(h-b)*(r1*r1+r1*r2+r2*r2)/3)
  for(const [kind,want] of Object.entries({corner,rim,bevel})){
    const name=kind+(h===1?"-deep":"-whole")+".part"
    const [file,hash,volume]=rows.find(row=>row.startsWith(name+",")).split(",")
    assert.equal(file,name)
    assert.match(hash,/^[a-f0-9]{64}$/)
    assert(Math.abs(Number(volume)-want)<1e-8,name)
  }
  console.log({h,cz,t,cr,b,rim,corner,bevel})
}
