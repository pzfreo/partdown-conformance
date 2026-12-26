// Offline independent prism check. No geometry or expected edited solid is built.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
import './select.mjs'
const read=p=>readFileSync(p,'utf8')
const local=name=>read(new URL(name,import.meta.url)).trim().split('\n')
const ledger=new Map(read('results/cases.csv').trim().split('\n').map(l=>l.split(',')).map(r=>[r[0],r]))
const records=new Map()
function mass(a){
  if(a.kind==='revolve'){
    const pi=Math.PI, loop=a.profile[0]
    assert.equal(a.angle,2*pi)
    if(loop[1].conic){
      const {a:[r,z],b:[,c]}=loop[1].conic
      const x=r*2/Math.sqrt(3)
      assert.equal(z,c/2)
      // z=c*u, radial distance x*sqrt(1-u^2), u from 1/2 to 1.
      const speed=u=>Math.hypot(c*Math.sqrt(1-u*u),x*u)
      let sum=speed(.5)+speed(1)
      for(let i=1;i<2048;i++)sum+=(i%2?4:2)*speed(.5+i/4096)
      return [5*pi*x*x*c/24, pi*r*r+2*pi*x*sum/(4096*3)]
    }
    if(loop[0].arc){
      const R=loop[0].arc.radius,b=loop[1].line[0][0],h=Math.sqrt(R*R-b*b)
      return [4*pi*h**3/3,4*pi*h*(R+b)]
    }
    const {radius:r,center:[R,z],start,sweep}=loop[1].arc
    assert.deepEqual([z,start,sweep],[0,0,pi/2])
    return [2*pi*(R*pi*r*r/4+r**3/3),2*pi*(R*r*pi/2+r*r)+2*pi*R*r+pi*(2*R*r+r*r)]
  }
  if(a.kind==='box'){
    const [x,y,z]=a.size
    return [x*y*z,2*(x*y+x*z+y*z)]
  }
  assert.equal(a.kind,'extrude')
  assert.equal(a.profile.length,1)
  const arc=a.profile[0].find(s=>s.arc)?.arc
  if(arc){
    const r=arc.radius
    assert.deepEqual(arc,{center:[0,0],radius:r,start:0,sweep:Math.PI})
    assert.deepEqual(a.profile[0].find(s=>s.line).line,[[-r,0],[r,0]])
    assert.equal(a.profile[0].length,2)
    return [Math.PI*r*r*a.height/2, Math.PI*r*r+(Math.PI+2)*r*a.height]
  }
  if(a.profile[0][0].conic){
    const points=[[10,0],[0,6],[-10,0],[0,-6]]
    for(const [i,u] of points.entries()){
      const v=points[(i+1)%4]
      assert.deepEqual(a.profile[0][i].conic,{a:u,b:v,apex:u.map((x,j)=>x+v[j]),w:Math.SQRT1_2})
    }
    assert.equal(a.profile[0].length,4)
    assert.equal(a.height,8)
    // Periodic trapezoidal quadrature of the ellipse speed.
    let perimeter=0
    for(let i=0;i<1024;i++){
      const t=2*Math.PI*i/1024
      perimeter+=Math.hypot(10*Math.sin(t),6*Math.cos(t))*2*Math.PI/1024
    }
    return [480*Math.PI,120*Math.PI+8*perimeter]
  }
  let twice=0,length=0
  for(const {line:[[x,y],[u,v]]} of a.profile[0]){
    twice+=x*v-u*y
    length+=Math.hypot(u-x,v-y)
  }
  assert(twice>0)
  return [twice*a.height/2,twice+length*a.height]
}
function roles(f){
  switch(f.act){
    case 'chamfer_two':return ['edge','face']
    case 'fillet_variable':return ['edge','endpoint']
    case 'full_round':return ['face','face','face']
    case 'fillet_faces':return ['face','face']
    default:return f.points.map(()=>'edge')
  }
}
const all=[1,2,3,4,5,6].flatMap(i=>['pilot'+i,'remaining'+i])
const summary={missingMass:0,stocks:0,edge:0,face:0,endpoint:0,maxV:0,maxA:0,maxD:0}
for(const group of process.argv.length===2?all:process.argv.slice(2)){
  const ids=local(group+'.ids'),rows=local(group+'.csv').slice(1)
  let n=0
  for(const id of ids){
    const fields=ledger.get(id)
    assert(ledger.delete(id))
    const record=fields[5]
    if(!records.has(record))records.set(record,JSON.parse(read('results/'+record)).cases)
    const {a,feature:f}=records.get(record).find(c=>c.id===id)
    assert.equal(fields[9],f.act)
    const [volume,area]=mass(a)
    const source=createHash('sha256').update(read('suite/cases/'+id+'/base.part')).digest('hex')
    const names=roles(f),seen=new Set()
    assert.equal(names.length,f.points.length)
    let header
    for(const [i,p] of f.points.entries()){
      const r=rows[n++].split(',')
      assert.equal(r.length,/[56]$/.test(group)?17:16)
      if(r.length===17){
        const other=fields[8]==='chamfer-two-elliptic-drum' && p[2]===4
        if(other){
          const [x,y]=f.points[0]
          const angle=Math.atan2(y/6,x/10)+2
          assert(Math.hypot(p[0]-10*Math.cos(angle),p[1]-6*Math.sin(angle))<1e-7)
        }
        assert.equal(r[16],names[i]==='face'?(other?'other_quarter':'direct'):'-')
      }
      assert.deepEqual(r.slice(0,4),[id,record,a.kind,source])
      assert.match(r[4],/^[a-f0-9]{64}$/)
      header??=r.slice(0,7)
      assert.deepEqual(r.slice(0,7),header)
      assert.deepEqual(r.slice(7,11).map(Number),[i,...p])
      assert.deepEqual(r.slice(11,13),['On','1'],id)
      assert(+r[13]>=0 && +r[13]<=1e-6,id)
      assert.equal(r[14],names[i])
      assert.match(r[15],names[i]==='endpoint'?/^[01]$/:/^\d+$/)
      const key=r[14]+r[15]
      assert(!seen.has(key),id)
      seen.add(key)
      summary[names[i]]++
      summary.maxD=Math.max(summary.maxD,+r[13])
      if(r[5]==='missing'){
        assert.equal(r[6],'missing')
        const cap=JSON.parse(local('cap.json')[0])
        assert.equal(id,cap.id)
        assert.equal(r[4],cap.sha)
        assert.match(cap.version,/^OCCT /)
        assert(Math.abs(cap.volume-volume)<1e-7 && Math.abs(cap.area-area)<1e-7)
        if(!i)summary.missingMass++
        continue
      }
      summary.maxV=Math.max(summary.maxV,Math.abs(+r[5]-volume))
      summary.maxA=Math.max(summary.maxA,Math.abs(+r[6]-area))
      assert(summary.maxV<1e-7 && summary.maxA<1e-7,id)
    }
    summary.stocks++
  }
  assert.equal(n,rows.length)
}
console.log(summary)
