// Specific to the pinned public assembly. Read stdin only, in product coordinates.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const bytes=readFileSync(0)
assert.equal(createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex'),'4a040e559244ccc8c9bc8bc5b6aa5e38592a93d9')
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
function label(id){
  return get(id).s.split("'")[1].replace(/\\X2\\([0-9A-F]+)\\X0\\/g,
    (_,codes)=>String.fromCharCode(...codes.match(/..../g).map(code=>parseInt(code,16))))
}
console.log('product,product_id,face,surface,radius,axis_y,axis_z,x_min,x_max')
for(const product of all('PRODUCT')){
  if(!/^(小臂骨架|后小腿骨架)/.test(label(product)))continue
  const roots=all('SHAPE_DEFINITION_REPRESENTATION').filter(r=>
    under(get(r).refs[0],'PRODUCT').includes(product))
  assert.equal(roots.length,1)
  const rep=get(roots[0]).refs[1]
  for(const face of under(rep,'ADVANCED_FACE')){
    const sid=get(face).refs.at(-1)
    const s=get(sid)
    if(s.type!=='CYLINDRICAL_SURFACE')continue
    const radius=Number(s.s.split(',')[2].replace(')',''))
    const [p,d]=get(s.refs[0]).refs
    if(Math.abs(vector(d)[0])<0.99999999)continue
    const [,y,z]=vector(p)
    const xs=under(face,'VERTEX_POINT').map(i=>vector(get(i).refs[0])[0])
    console.log([label(product),product,face,sid,radius,y,z,Math.min(...xs),Math.max(...xs)].join(','))
  }
}
