// Measure the named products in the two public assemblies, in local coordinates.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {createHash} from 'node:crypto'

function measure(file,hash,name,axis,limits){
  const data=readFileSync(join(process.argv[2],file+'.step'))
  assert.equal(createHash('sha1').update('blob '+data.length+'\0').update(data).digest('hex'),hash)
  const rows=new Map([...data.toString().matchAll(/^#(\d+)=([A-Z_0-9]+)\((.*)\);$/gm)]
    .map(([,id,type,s])=>[id,{type,s,refs:[...s.matchAll(/#(\d+)/g)].map(m=>m[1])}]))
  function refs(id,type){
    assert.equal(rows.get(id).type,type)
    return rows.get(id).refs
  }
  function find(type,test){
    const ids=[...rows].filter(([,r])=>r.type===type&&test(r))
    assert.equal(ids.length,1)
    return ids[0][0]
  }
  let id=find('PRODUCT',r=>r.s.startsWith("'"+name+"',"))
  for(const t of ['PRODUCT_DEFINITION_FORMATION','PRODUCT_DEFINITION','PRODUCT_DEFINITION_SHAPE',
                  'SHAPE_DEFINITION_REPRESENTATION'])id=find(t,r=>r.refs.includes(id))
  const rep=rows.get(id).refs[1]
  const solid=refs(rep,'ADVANCED_BREP_SHAPE_REPRESENTATION').find(x=>rows.get(x).type==='MANIFOLD_SOLID_BREP')
  const [shell]=refs(solid,'MANIFOLD_SOLID_BREP')
  const xyz=x=>rows.get(x).s.match(/\(([^()]+)\)/)[1].split(',').map(Number)
  const round=x=>Math.round(x*1e7)/1e7
  const cylinders=[]
  for(const face of refs(shell,'CLOSED_SHELL')){
    const parts=refs(face,'ADVANCED_FACE')
    const surface=rows.get(parts.at(-1))
    if(surface.type==='PLANE')continue
    assert.equal(surface.type,'CYLINDRICAL_SURFACE')
    const [p,n]=refs(surface.refs[0],'AXIS2_PLACEMENT_3D')
    assert.equal(Math.abs(xyz(n)[axis]),1)
    const ends=new Set()
    for(const bound of parts.slice(0,-1)){
      const [loop]=refs(bound,'FACE_OUTER_BOUND')
      for(const edge of refs(loop,'EDGE_LOOP')){
        const [curve]=refs(edge,'ORIENTED_EDGE')
        for(const v of refs(curve,'EDGE_CURVE').slice(0,2)){
          const q=xyz(refs(v,'VERTEX_POINT')[0])
          ends.add(round(q[axis]))
        }
      }
    }
    assert.deepEqual(ends,new Set(limits))
    const center=xyz(p).filter((_,k)=>k!==axis).map(round)
    cylinders.push({center,r:round(+surface.s.split(',').at(-1))})
  }
  console.log(name,cylinders)
  return cylinders
}

const crest=measure('kinetic-wave-sculpture','f7d4740398ecdebc3a8f4803b1faa67a777da511',
  'Brass crest',0,[-17,17])
assert.equal(crest.length,4)
for(const r of [56,100]){
  const {center}=crest.find(c=>c.r===r)
  assert.deepEqual(crest.find(c=>c.r===r+5).center,center)
}
const glass=measure('skyscraper-earthquake-test','6946f1722225f10f13a4b2814ab908c662ad86ab',
  'Glazing',2,[0.3,84.7])
assert.equal(glass.length,4)
for(const x of [-86,86])for(const y of [-78,78]){
  assert(glass.some(c=>c.r===3&&c.center[0]===x&&c.center[1]===y))
}
