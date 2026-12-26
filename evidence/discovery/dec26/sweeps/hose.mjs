import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import {gunzipSync} from 'node:zlib'

// Measure public Partdown 3 hose pairs only. No geometry or benchmark outputs are written.
function samples(part,step,entity){
  const p=[...part.split('\n').find(x=>x.includes('spline(')).matchAll(/\[([^\[\]]+)\]/g)].map(m=>m[1].split(',').map(parseFloat))
  const face=step.split('\n').find(x=>x.startsWith('#'+entity+'='))
  const poles=new Map([...step.matchAll(/^#(\d+)=CARTESIAN_POINT\('',\(([^)]+)\)\);/gm)].map(m=>[m[1],m[2].split(',').map(Number)]))
  const knots=face.match(/SURFACE_WITH_KNOTS\(\([^)]+\),\([^)]+\),\([^)]+\),\(([^)]+)\)/)[1].split(',').map(Number)
  const rows=[...face.matchAll(/\((#[\d,#]+)\)/g)].map(m=>m[1].split(',').map(v=>poles.get(v.slice(1))))
  assert(face.includes('B_SPLINE_SURFACE(2,7,'))
  assert.deepEqual(face.match(/SURFACE_WITH_KNOTS\(\([^)]+\),\(([^)]+)\)/)[1].split(',').map(Number),
    [8,...Array(knots.length-2).fill(7),8])
  assert.equal(rows.length,5)
  const weights=[...face.split('RATIONAL_B_SPLINE_SURFACE')[1].matchAll(/\(([\d.,E+-]+)\)/g)]
  assert.equal(weights.length,5)
  for(const j of [0,2,4]){
    const w=weights[j][1].split(',').map(Number)
    assert.equal(w.length,7*(knots.length-1)+1)
    assert.equal(w.length,rows[j].length)
    assert(w.every(x=>x===1))
  }
  assert(p.every(q=>q.length===3&&q.every(Number.isFinite)))
  const centers=rows[0].map((q,i)=>q.map((_,j)=>(q[j]+rows[2][i][j]+rows[4][i][j])/3))
  return {p,centers,knots,rows}
  }

// Solve the cubic interpolation equations for all three second derivatives.
// Natural endpoints use zero second derivative. Not-a-knot endpoints
// equate the third derivatives on the first and last adjacent spans.
function spline(p,alpha,natural){
 const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]))
 const n=p.length
 const h=p.slice(1).map((v,i)=>dist(v,p[i])**alpha)
 const a=p.map(()=>Array(n+3).fill(0))
 a[0][0]=a[n-1][n-1]=1
 if(!natural){
   a[0].splice(0,3,h[1],-h[0]-h[1],h[0])
   a[n-1].splice(n-3,3,h[n-2],-h[n-2]-h[n-3],h[n-3])
 }
 for(let i=1;i<n-1;i++){
   a[i].splice(i-1,3,h[i-1],2*(h[i-1]+h[i]),h[i])
   for(let j=0;j<3;j++)a[i][n+j]=6*((p[i+1][j]-p[i][j])/h[i]-(p[i][j]-p[i-1][j])/h[i-1])
 }
 for(let i=0;i<n;i++){
   let d=a[i][i]
   a[i]=a[i].map(x=>x/d)
   for(let j=0;j<n;j++)if(i!==j)a[j]=a[j].map((x,k)=>x-a[j][i]*a[i][k])
 }
 return (i,t)=>p[i].map((x,k)=>{
   const v=1-t
   return x*v+p[i+1][k]*t+h[i]**2/6*((v**3-v)*a[i][n+k]+(t**3-t)*a[i+1][n+k])
 })
}
function compare({p,centers,rows},radius){
 const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]))
 const results=[]
 for(const alpha of [0,.5,1])for(const natural of [false,true]){
   const at=spline(p,alpha,natural)
   const deviations=[]
   for(let k=0;k<centers.length-1;k+=7)for(let t of [0,0.5]){
    let a=centers.slice(k,k+8)
    while(a.length>1)a=a.slice(1).map((v,j)=>v.map((x,l)=>a[j][l]*(1-t)+x*t))
    const q=a[0]
    if(alpha===1&&natural)for(const row of [rows[0],rows[2],rows[4]]){
      let c=row.slice(k,k+8)
      while(c.length>1)c=c.slice(1).map((v,j)=>v.map((x,l)=>c[j][l]*(1-t)+x*t))
      assert(Math.abs(dist(q,c[0])-radius)<1e-6)
    }
    let best=Infinity
    for(let i=0;i<p.length-1;i++){
      let l=0,r=1
      for(let j=0;j<85;j++){
        let u=(2*l+r)/3,v=(l+2*r)/3
        if(dist(at(i,u),q)<dist(at(i,v),q))r=v
        else l=u
      }
      best=Math.min(best,dist(at(i,(l+r)/2),q))
    }
    deviations.push(best)
   }
   const max=Math.max(...deviations)
   assert(alpha===1&&natural ? max<1e-9 : max>0.5)
   results.push(max)
 }
 return results
}

const read=name=>readFileSync(new URL(name,import.meta.url))
const frozen=JSON.parse(gunzipSync(read('../../../../results/frozen/report.json.gz')))
const held=read('../../../holds/lead-overlap.csv').toString()
const ids=new Set(read('paths.csv').toString().split('\n').slice(1).filter(l=>Number(l.split(',')[5])>0).map(l=>l.split(',')[0]))
assert.equal(ids.size,35)
const starts=[]
for(const c of frozen.cases.filter(c=>ids.has(c.id))){
  assert(!held.includes(c.id))
  assert.equal(c.outcome,'unsupported')
  const stock=c.a.kind==='boolean'?c.a.a:c.a
  assert.equal(stock.kind,'sweep_path')
  const {knots:k,ctrl:p,degree}=stock.path
  assert.equal(degree,3)
  assert.deepEqual(k.slice(0,4),[0,0,0,0])
  assert(k[4]>0&&k[5]>=k[4])
  assert.deepEqual(p[0],[0,0,0])
  assert.deepEqual(p[1].slice(0,2),[0,0])
  assert(p[1][2]>0)
  const curvature=2*k[4]*Math.hypot(p[2][0],p[2][1])/(3*k[5]*p[1][2]**2)
  assert(curvature>0)
  starts.push(curvature)
}
assert.equal(starts.length,35)
console.log('Initial curvature range (1/mm)',Math.min(...starts),Math.max(...starts))

if(process.argv[2]){
  const registry=read('../../hoses/files.csv').toString().trim().split('\n')
  function file(name){
    const matches=registry.filter(x=>x.split(',')[4]===name)
    assert.equal(matches.length,1)
    const sha=matches[0].split(',')[6]
    const b=readFileSync(join(process.argv[2],sha))
    assert.equal(createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex'),sha)
    return b.toString()
  }
  for(const [name,step,id,r] of [['hose','glueing',820,7],
    ['hose_near','destacking',40713,4],['hose_far','destacking',42866,4]]){
    const x=samples(file('model/'+name+'.part.txt'),file(step+'.step'),id)
    console.log(name,x.knots.length-1,compare(x,r))
  }
}
