// Verify the failed address against the original mathematical request, independent
// of STEP. A small residual at one parameter suffices to show membership.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
const read=f=>readFileSync(new URL(f,import.meta.url))
const report=name=>JSON.parse(gunzipSync(read(name+'.json.gz'))).cases
const refused=new Map(['expand-0','expand-1','expand-2','expand-3','selection']
  .flatMap(report).filter(c=>c.outcome==='refused').map(c=>[c.id,c]))
assert.equal(refused.size,44)
function residual(profile,x,y){
  const {ctrl,degree,knots}=profile[0][0].spline
  assert.equal(degree,3)
  assert(knots.every((k,i)=>k===i))
  let best=Infinity
  for(let i=0;i<ctrl.length-3;i++){
    function error(t){
      const weights=[(1-t)**3,4-6*t*t+3*t**3,1+3*t+3*t*t-3*t**3,t**3]
      const at=d=>weights.reduce((s,w,j)=>s+w*ctrl[i+j][d],0)/6
      return Math.hypot(at(0)-x,at(1)-y)
    }
    for(let j=0;j<8;j++){
      let lo=j/8,hi=(j+1)/8
      for(let k=0;k<90;k++){
        const h=(hi-lo)/3
        if(error(lo+h)<error(hi-h))hi-=h
        else lo+=h
      }
      best=Math.min(best,error(lo),error(hi))
    }
  }
  return best
}
let worst=0,min=Infinity,max=0,delta=0
for(const row of read('edges.csv').toString().trim().split('\n').slice(1)){
  const [id,batch,hash,...values]=row.split(',')
  const [x,y,z,q64,q256,occt]=values.map(Number)
  const c=refused.get(id)
  assert(refused.delete(id))
  assert.match(hash,/^[a-f0-9]{64}$/)
  assert.deepEqual([x,y,z],JSON.parse(c.why.split('no edge at ')[1]))
  const s=c.a
  const gap=p=>residual(p,x,y)
  let e
  if(id.includes('loft-caps')){
    const l=s.kind==='loft'?s:s.a
    assert(z===0||z===l.height)
    e=gap(z===0?l.profile:l.top)
  }else if(id.includes('turned-spline-rim')){
    const cut=s.op==='intersection'?s:s.a
    assert.equal(z,cut.b.frame.origin[2])
    e=residual(cut.a.profile,Math.hypot(x,y),z)
  }else if(id.includes('sloped-rim')){
    e=Math.max(gap(s.b.profile),Math.abs(z-7.5+x/4))
  }else if(id.includes('spline-against-spline')){
    assert(z>0 && z<Math.min(s.a.height,s.b.height))
    e=Math.max(gap(s.a.profile),gap(s.b.profile))
  }else{
    assert(id.includes('spline-walls-at-a-sharp-corner'))
    assert.equal(z,s.op==='union'?s.b.a.frame.origin[2]+s.b.a.height:s.a.frame.origin[2]+s.a.size[2])
    e=Math.min(gap(s.b.a.profile),gap(s.b.b.profile))
  }
  assert(e<1e-9,id+' '+e)
  worst=Math.max(worst,e)
  min=Math.min(min,q64,q256,occt)
  max=Math.max(max,q64,q256,occt)
  delta=Math.max(delta,Math.abs(q64-q256),Math.abs(q256-occt))
}
assert.equal(refused.size,0)
assert(min>10*1e-7 && delta<1e-10)
console.log({worst,min,max,delta})
