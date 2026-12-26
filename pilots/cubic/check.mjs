// Evaluate the supplied uniform cubic directly, independently of the translator.
import assert from 'node:assert/strict'
import {readFileSync,readdirSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {join} from 'node:path'
const read=f=>readFileSync(new URL(f,import.meta.url))
const ids=read('all.ids').toString().trim().split('\n')
const old=JSON.parse(gunzipSync(read('../../results/frozen/report.json.gz')))
const cases=old.cases.filter(c=>ids.includes(c.id))
assert.equal(ids.length,141)
assert.deepEqual(cases.map(c=>c.id),ids)
const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
function error(s,p,closed){
  const n=s.ctrl.length-3
  if(p.length!==(closed?n:3*n+1))return Infinity
  function at(i,t){
    const w=[(1-t)**3,4-6*t*t+3*t**3,1+3*t+3*t*t-3*t**3,t**3]
    return [0,1].map(d=>w.reduce((sum,a,j)=>sum+a*s.ctrl[i+j][d],0)/6)
  }
  const errors=[]
  if(closed){
    const h=p.map((v,i)=>distance(v,p[(i+1)%n]))
    errors.push(Math.max(...h)-Math.min(...h))
    p.forEach((q,i)=>errors.push(distance(q,at(i,0))))
  }else{
    for(let i=0;i<n;i++){
      const q=p.slice(3*i,3*i+4)
      const h=q.slice(1).map((v,j)=>Math.sqrt(distance(q[j],v)))
      const sum=h[0]+h[1]+h[2]
      const t=[0,h[0]/sum,(h[0]+h[1])/sum,1]
      if(!t.slice(1).every((x,j)=>x>t[j]))return Infinity
      q.forEach((v,j)=>errors.push(distance(v,at(i,t[j]))))
    }
  }
  return Math.max(...errors)
}
const root=process.argv[2]||'suite/cases'
let worst=0,closedCount=0,loops=0
for(const c of cases){
  assert.equal(c.outcome,'unsupported')
  const splines=new Map()
  JSON.stringify(c,(k,s)=>{
    if(k==='spline'){
      assert.equal(s.degree,3)
      assert(s.knots.every((x,i)=>x===i))
      assert.deepEqual(s.ctrl.slice(-3),s.ctrl.slice(0,3))
      splines.set(JSON.stringify(s),s)
    }
    return s
  })
  const found=new Set()
  const dir=join(root,c.id)
  for(const f of readdirSync(dir).filter(f=>f.endsWith('.part'))){
    const src=readFileSync(join(dir,f),'utf8')
    // The current equal-chord source uses a periodic plot. Keep the
    // historical literal-list reader below for archived 1ce74656 sources.
    for(const m of src.matchAll(/ = spline\(plot\(i, from: 0, to: (\d+), count: (\d+), at: \[\n([\s\S]*?)\n    \]\)\)/g)){
      const n=Number(m[2])
      assert.equal(Number(m[1]),n-1)
      const coordinates=m[3].split(',\n').map(axis=>axis.trim().split(' +\n      ').map((term,i)=>{
        const value=term.match(/\* \(([-+\d.eE]+)\)$/)[1]
        assert.equal(term,'max(0, 1 - abs(i - '+i+')) * ('+value+')')
        return Number(value)
      }))
      assert.deepEqual(coordinates.map(a=>a.length),[n,n])
      const points=coordinates[0].map((x,i)=>[x,coordinates[1][i]])
      const list=[...splines].map(([key,s])=>[error(s,points,true),key]).sort((a,b)=>a[0]-b[0])
      assert(list[0][0]<1e-11,c.id+' '+f)
      worst=Math.max(worst,list[0][0])
      found.add(list[0][1])
      closedCount++
      loops++
    }
    for(const m of src.matchAll(/ = (spline\(\[|path\()\n([\s\S]*?)\n    \]?\)/g)){
      const closed=m[1].startsWith('spline')
      const points=[...m[2].matchAll(/\[([-+\d.eE]+), ([-+\d.eE]+)\]/g)].map(x=>x.slice(1).map(Number))
      if(!closed)assert.equal(points.length,1+3*m[2].match(/spline\(/g).length)
      const list=[...splines].map(([key,s])=>[error(s,points,closed),key]).sort((a,b)=>a[0]-b[0])
      assert(list[0][0]<1e-11,c.id+' '+f+' '+list[0][0])
      worst=Math.max(worst,list[0][0])
      found.add(list[0][1])
      closedCount+=Number(closed)
      loops++
    }
  }
  assert(splines.size && found.size===splines.size,c.id+' '+found.size+'/'+splines.size)
}
console.log({cases:cases.length,loops,closedCount,worst})

// Green's theorem. x*y' is degree at most five on each uniform span,
// so three-point Gauss-Legendre is exact in real arithmetic.
function volume({profile,height}){
  const p=profile[0][0].spline.ctrl
  let area=0
  for(let i=0;i<p.length-3;i++){
    for(const j of [-1,0,1]){
      const t=(1+j*Math.sqrt(3/5))/2
      const w=[(1-t)**3,4-6*t*t+3*t**3,1+3*t+3*t*t-3*t**3,t**3]
      const dw=[-3*(1-t)**2,-12*t+9*t*t,3+6*t-9*t*t,3*t*t]
      const dot=(a,d)=>a.reduce((sum,b,k)=>sum+b*p[i+k][d],0)/6
      area+=(j===0?8:5)*dot(w,0)*dot(dw,1)/18
    }
  }
  return Math.abs(area*height)
}
const reports=['pilot','expand-0','expand-1','expand-2','expand-3']
const rows=s=>reports.flatMap(n=>JSON.parse(gunzipSync(read(n+s+'.json.gz'))).cases)
const primary=rows('').filter(c=>c.family==='spline-prisms')
const other=rows('-report')
const comparisons=rows('-comparison')
const disagreements=comparisons.filter(c=>c.marks_differ)
console.log({marks:disagreements.map(c=>c.id),clauses:comparisons.filter(c=>c.clauses_differ).length})
assert.equal(new Set(primary.map(c=>c.id)).size,60)
let boundRatio=Infinity,readerDelta=0,referenceDelta=0
for(const c of primary){
  const diagnostic=other.find(d=>d.id===c.id)
  for(const op of ['a','b']){
    const expected=volume(c[op])
    const measured=c.ops.find(o=>o.op===op).volume
    const second=diagnostic.ops.find(o=>o.op===op).volume
    readerDelta=Math.max(readerDelta,Math.abs(measured-second))
    const b=c.checks.find(b=>b.clause==='B0'&&b.detail.startsWith(op+';'))
    assert(!b.ok)
    const m=b.measures.find(m=>m.measure==='volume')
    referenceDelta=Math.max(referenceDelta,Math.abs(measured-m.error-expected))
    boundRatio=Math.min(boundRatio,Math.abs(measured-expected)/m.bound,Math.abs(second-expected)/m.bound)
  }
}
console.log({boundRatio,readerDelta,referenceDelta})
assert(referenceDelta<1e-8 && boundRatio>1)
const rims=rows('').filter(c=>c.family.endsWith('-spline-prism-rim')&&c.outcome==='fail')
assert.equal(rims.length,5)
for(const c of rims){
  const check=r=>r.checks.find(b=>b.clause==='B7'&&!b.ok).measures.find(m=>m.measure==='volume')
  const m=check(c)
  assert(Math.abs(volume(c.a)-m.want)<1e-8)
  assert(Math.abs(check(other.find(d=>d.id===c.id)).got-m.got)<1e-8)
}

// Cam. Green's theorem for the circular bore plus three straight keyway sides.
// The central hub and full-depth bore are contained within the cam outline.
const cam=rows('').find(c=>c.family==='part-machined-plate-cam')
const hub=cam.b.a.b
const [{arc},...lines]=cam.b.b.profile[0]
assert.deepEqual(arc.center,[0,0])
const boreArea=(arc.radius**2*arc.sweep+
  lines.reduce((sum,{line:[[x,y],[u,v]]})=>sum+x*v-y*u,0))/2
const stock=volume(cam.a)
const final=stock+Math.PI*hub.radius**2*hub.height-boreArea*(hub.height+cam.a.height)
const exports=comparisons.find(c=>c.id===cam.id).exports
assert.equal(exports['0001'].sha256,'0a359a7ad9e85fa62a14533c9ece087beded2bca0038929bb98a24545d4e63cc')
const miss=cam.checks.find(b=>b.clause==='B14').measures[0]
for(const [reader,base] of [['quiddity',5380.660723781048],['occt',5380.6607237810476]]){
  const actual=exports['0005'][reader][0]
  assert(Math.abs(actual-final-miss.error)<1e-8)
  assert(Math.abs(base-stock-miss.error)<1e-8)
}
console.log({stock,final,camError:miss.error})

// Each centrally symmetric closed profile has area centroid on x = 2.4.
// Its leftmost knot has x > 0. The uniform basis on the two adjacent
// spans has zero derivative there and increases away from that knot.
const turns=rows('').filter(c=>c.family==='tangent-to-axis')
assert.equal(turns.length,3)
for(const c of turns){
  const p=c.a.profile[0][0].spline.ctrl
  for(let i=0;i<4;i++){
    assert(Math.abs(p[i][0]+p[i+4][0]-4.8)<1e-12)
    assert(Math.abs(p[i][1]+p[i+4][1])<1e-12)
  }
  assert((p[3][0]+4*p[4][0]+p[5][0])/6>0)
  const want=2.4*c.a.angle*volume({...c.a,height:1})
  const got=c.ops.find(o=>o.op==='a').volume
  const m=c.checks.find(b=>b.clause==='B0'&&b.detail.startsWith('a;')).measures[0]
  assert(Math.abs(got-want-m.error)<1e-8 && Math.abs(m.error)>m.bound)
  console.log({turn:c.a.angle,want,got})
}
