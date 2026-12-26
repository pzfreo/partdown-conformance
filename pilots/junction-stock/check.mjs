import './select.mjs'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const read=p=>readFileSync(p,'utf8')
const table=p=>new Map(read(p).trim().split('\n').slice(1).map(l=>l.split(',')).map(r=>[r[0],r]))
const cases=table('results/cases.csv'),args=table('pilots/one-radius/arguments.csv')
const local=name=>read(new URL(name,import.meta.url)).trim().split('\n')
const seen=new Set()
const counts={open:0,control:0,edge:0,face:0,from:0,seam:0,refusal:0,maxD:0}
for(const group of [1,2,3].flatMap(i=>['pilot'+i,'remaining'+i])){
  const rows=local(group+'.jsonl').map(JSON.parse)
  assert.deepEqual(rows.map(r=>r.id),local(group+'.ids'))
  for(const {id,op,refusal,points,source,step,valid,mass,incident,size,radii} of rows){
    assert(!seen.has(id))
    seen.add(id)
    const r=cases.get(id)
    assert.equal(r[9],op)
    const control=op==='chamfer'
    const closed=id.startsWith('variable-fillet-on-a-closed-chain-')
    assert.equal(refusal,closed)
    if(refusal)counts.refusal++
    counts[control?'control':'open']++
    const base=read('suite/cases/'+id+'/base.part')
    assert(base.startsWith('partdown 2\n'))
    assert.equal(createHash('sha256').update(base).digest('hex'),source)
    assert.match(step,/^[0-9a-f]{64}$/)
    assert(valid && mass?.length===2 && mass.every(x=>x>0),id)
    assert.equal(incident,op==='chamfer_two'?true:null,id)
    const req=JSON.parse(read('results/'+r[5])).cases.find(c=>c.id===id)
    if(req.feature)assert.deepEqual(points.map(w=>w.p),req.feature.points)
    if(['chamfer_two','fillet_variable','fillet_radii'].includes(op)){
      const values=op==='fillet_radii'?radii:[size,...radii]
      assert.deepEqual(values,args.get(id)[7].split(' ').map(Number))
      assert.equal(new Set(values).size,values.length)
      assert.equal(points.length,values.length)
    }
    const selected=new Set()
    for(const [j,w] of points.entries()){
      assert.equal(w.role,j===1 && op==='fillet_variable'?'from':j===1 && op==='chamfer_two'?'face':'edge')
      assert.equal(w.state,'On',id)
      assert(Number.isFinite(w.distance) && w.distance>=0 && w.distance<=1e-6,id)
      counts.maxD=Math.max(counts.maxD,w.distance)
      counts[w.role]++
      if(w.boundary!==null){
        assert.equal(w.role,'face')
        assert(id.startsWith('chamfer-pipe-tee-junction-'))
        assert.deepEqual(w.p,[10,0,6])
        counts.seam++
      }
      if(w.role==='from'){
        assert(w.hits.includes(points[0].hits[0]),id)
        if(closed){
          const {radius,height}=req.a
          for(const {p:[x,y,z]} of points){
            assert(Math.abs(Math.hypot(x,y)-radius)<1e-7 && z===height)
          }
          const V=Math.PI*radius**2*height,A=2*Math.PI*radius*(radius+height)
          assert(Math.abs(mass[0]-V)<1e-7 && Math.abs(mass[1]-A)<1e-7)
        }else assert(Number.isFinite(w.endpoint) && w.endpoint<=1e-6,id)
      }else{
        assert.equal(w.hits.length,1,id)
        if(w.role==='edge'){
          assert(!selected.has(w.hits[0]),id)
          selected.add(w.hits[0])
        }
      }
    }
  }
}
assert.equal(counts.open,39)
assert.equal(counts.control,1)
assert.equal(counts.refusal,6)
console.log(counts)
assert.deepEqual([counts.edge,counts.face,counts.from,counts.seam],[48,14,14,3])
