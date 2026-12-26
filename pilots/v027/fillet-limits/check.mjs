import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {verify} from '../verify-refusals.mjs'
const here='pilots/v027/fillet-limits/'
const partial=JSON.parse(readFileSync(here+'partial.json')).cases
assert.equal(partial.length,9)
verify(here,[
  'fillet-hole-rims-in-a-ball-past-their-limit',
  'fillet-over-limit',
  'fillet-plate-past-half-thickness'
],32,({a,feature,id,ops},msg)=>{
  const first=partial.find(c=>c.id===id)
  if(first){
    assert.equal(first.outcome,feature?'pass':'unsupported')
    assert(first.checks[0].detail.endsWith(msg))
  }
  if(feature){
    const width=feature.points.length===2?a.profile[0][0].line[1][0]:a.height
    assert(2*feature.size>width)
    assert(msg.includes('radius '+feature.size+' whose ball'))
    assert(msg.endsWith('parallel and '+width+' apart'))
    return
  }
  assert.deepEqual(ops.map(o=>[o.op,o.outcome]),[['base','done'],['1 fillet','refused']])
  const path='suite/cases/'+id+'/step-01.part'
  const edit=readFileSync(path,'utf8').trim().split('\n').at(-2)
  assert(edit.includes('fillet(edges(near:'))
  const radius=Number(edit.match(/, ([\d.]+)\)$/)[1])
  const {a:{radius:R},b:{frame:{origin:[x,y]},size:[w,h]}}=a
  const span=(R-radius)**2-(x+w+radius)**2
  assert(span>0 && span<Math.max(y*y,(y+h)**2))
  if(msg.includes('radius')) assert(msg.includes('radius '+radius+' whose ball'))
},'repeat')
