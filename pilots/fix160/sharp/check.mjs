// Sectional volume of a lens with the two offsets trimmed to one another.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
function integrate(n,b,f){
  let total=f(0)+f(b)
  for(let i=1;i<n;i++)total+=(i%2?4:2)*f(i*b/n)
  return total*b/(3*n)
}
function area(n,shape,d){
  if(shape==='round'){
    const r=6.25+d,c=3.75
    return 2*(r*r*Math.acos(c/r)-c*Math.sqrt(r*r-c*c))
  }
  if(shape==="new"){
    const x=t=>Math.max(0,t-4.75)
    const slope=t=>-t/5-0.3*x(t)**2
    const scale=t=>Math.hypot(1,slope(t))
    const y=t=>2.5015625-t*t/10-0.1*x(t)**3+d/scale(t)
    const dx=t=>1+d*(0.2+0.6*x(t))/scale(t)**3
    let lo=0,hi=6
    for(let k=0;k<58;k++){
      const mid=(lo+hi)/2
      if(y(mid)>0)lo=mid
      else hi=mid
    }
    const q=t=>y(t)*dx(t)
    const mid=Math.min(4.75,hi)
    return 4*(integrate(n,mid,q)+integrate(n,hi-mid,t=>q(t+mid)))
  }
  const scale=t=>Math.hypot(1,t/5)
  const y=t=>2.5-t*t/10+d/scale(t)
  const dx=t=>1+d/(5*scale(t)**3)
  let lo=0,hi=6
  assert(y(lo)>0 && y(hi)<0)
  for(let k=0;k<58;k++){
    const mid=(lo+hi)/2
    if(y(mid)>0)lo=mid
    else hi=mid
  }
  return 4*integrate(n,hi,t=>y(t)*dx(t))
}
function volume(n,feature,shape){
  const sign=feature==='pocket'?-1:1
  const slice=d=>area(n,shape,d)
  const finish=feature==='bevel'?integrate(n,1,u=>slice(-u)):
    integrate(n,Math.PI/2,t=>slice(sign*(Math.cos(t)-1))*Math.cos(t))
  return 20*16*8+sign*(3*slice(0)+finish)
}
const rows=readFileSync(new URL("measurements.csv",import.meta.url),"utf8").trim().split("\n").slice(1)
assert.equal(rows.length,13)
for(const feature of ['pocket','boss','bevel']){
  for(const shape of ['round','direct','intersect','new']){
    const v=volume(512,feature,shape)
    const prev=volume(256,feature,shape)
    assert(Math.abs(v-prev)<1e-8)
    const name=feature+"-"+shape+".part"
    const [,status,value,hash]=rows.find(row=>row.startsWith(name+",")).split(",")
    const refused=(feature==="pocket"&&shape!=="round")||(feature==="bevel"&&shape==="new")
    assert.equal(status,refused?"declined":"built")
    if(!refused){
      assert.match(hash,/^[0-9a-f]{64}$/)
      assert(Math.abs(v-Number(value))<1e-8,name)
    }
    console.log(feature,shape,v)
  }
}
