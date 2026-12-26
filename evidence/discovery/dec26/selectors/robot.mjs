// Specific to the pinned public assembly. Read stdin only, in product coordinates.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const bytes=readFileSync(0)
assert.equal(createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex'),'6c359633eab6e299c058e8f22b4745c5b11b30e3')
const records=new Map()
for(const [,id,s] of bytes.toString().matchAll(/#(\d+)\s*=\s*([^;]+);/g))
  records.set(+id,{s,type:s.split('(')[0],refs:Array.from(s.matchAll(/#(\d+)/g),m=>+m[1])})
const get=id=>records.get(id)
const all=type=>[...records.keys()].filter(i=>get(i).type===type)
function under(root,kind){
  const seen=new Set()
  function visit(i){
    if(seen.has(i))return
    seen.add(i)
    get(i).refs.forEach(visit)
  }
  visit(root)
  return [...seen].filter(i=>get(i).type===kind)
}
const vector=i=>get(i).s.match(/,\(([^()]+)\)\)$/)[1].split(',').map(Number)
const rounded=x=>Number(x.toFixed(8))
console.log('product,face,x,y,surface,radius,z_min,z_max,circles')
for(const label of ['Battery clamp','Keel with bumpers','Training bumpers']){
  const roots=all('SHAPE_DEFINITION_REPRESENTATION').filter(r=>
    under(get(r).refs[0],'PRODUCT').some(i=>get(i).s.startsWith("PRODUCT('"+label+"'")))
  assert.equal(roots.length,1)
  const rep=get(roots[0]).refs[1]
  const faces=under(rep,'ADVANCED_FACE')
  assert(faces.length)
  for(const f of faces){
    if(![26482,26496,15519,15533,15547,15554,17577,17584,17591,17598].includes(f))continue
    const surface=get(get(f).refs.at(-1))
    if(!['CYLINDRICAL_SURFACE','CONICAL_SURFACE'].includes(surface.type))continue
    const [p,d]=get(surface.refs[0]).refs
    if(Math.abs(vector(d)[2])<0.99999999)continue
    const [x,y]=vector(p).map(rounded)
    const radius=rounded(Number(surface.s.split(',')[2].replace(')','')))
    const z=under(f,'VERTEX_POINT').map(i=>vector(get(i).refs[0])[2])
    const circles=under(f,'CIRCLE').map(i=>{
      const c=get(i)
      return rounded(vector(get(c.refs[0]).refs[0])[2])+'@'+rounded(Number(c.s.split(',')[2].replace(')','')))
    })
    console.log([label,f,x,y,surface.type,radius,rounded(Math.min(...z)),rounded(Math.max(...z)),[...new Set(circles)].sort().join(' ')].join(','))
  }
}
