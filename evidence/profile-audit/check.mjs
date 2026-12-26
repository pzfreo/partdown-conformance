// Read-only classification of supplied coefficients. No compiler, CAD or judge calls.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'

const rows = file => readFileSync(file,'utf8').trim().split('\n').slice(1).map(r=>r.split(','))
const excluded = new Set(rows('evidence/holds/lead-overlap.csv').map(r=>r[0]))
const cache = new Map()
const totals = {}
const bits = new DataView(new ArrayBuffer(8))

// Every finite binary64 is an integer multiple of 2^-1074. Scale all
// coordinates alike so determinants and squared lengths are exact.
function integer(x) {
  assert(Number.isFinite(x))
  bits.setFloat64(0,x)
  const raw = bits.getBigUint64(0)
  const exp = Number((raw>>52n)&2047n)
  const mantissa = (raw&((1n<<52n)-1n)) + (exp ? 1n<<52n : 0n)
  return (x<0 ? -mantissa : mantissa)<<BigInt(Math.max(0,exp-1))
}

function classify({a,apex,b,w,order},kind) {
  assert([a,b,apex].every(p=>p.length===2))
  const leg = p => p.map((v,i)=>integer(v)-integer(apex[i]))
  const [x,y] = leg(a), [u,v] = leg(b)
  assert.notEqual(x*v-y*u,0n)
  const l = x*x+y*y, r = u*u+v*v
  assert(Number.isFinite(w))
  if(kind==='gn'){
    assert([2,3].includes(order))
    assert(w<0)
    return 'Gn order '+order
  }
  assert(w>0)
  if(w>1) return 'hyperbolic'
  if(w===1){
    assert.deepEqual([a,apex,b],[[0,0],[4,0],[8,8]])
    assert.equal(r,5n*l)
    return 'asymmetric parabolic'
  }
  // Independent of scale, rotation and segment orientation.
  const [small,large] = l<r ? [l,r] : [r,l]
  assert(10000n*large>11449n*small,'review possible near-circular flank')
  return 'elliptic unequal tangents'
}

console.log('id,record,first_gap,section,occurrences,min_weight,max_weight')
for(const [id,,,,,record,,,,,,gap] of rows('results/cases.csv')){
  if(!['rational conic','Gn curve'].includes(gap)) continue
  assert(!excluded.has(id))
  if(!cache.has(record)) cache.set(record,JSON.parse(readFileSync('results/'+record)).cases)
  const c = cache.get(record).find(entry=>entry.id===id)
  const types = new Set(), weights = []
  JSON.stringify(c,(key,s)=>{
    if((key==='conic'||key==='gn') && s?.apex){
      types.add(classify(s,key))
      weights.push(s.w)
    }
    return s
  })
  assert.equal(types.size,1,id)
  const [section] = types
  assert.equal(gap==='Gn curve',section.startsWith('Gn order '))
  const count = totals[section] ??= [0,0]
  count[0]++
  count[1]+=weights.length
  console.log([id,record,gap,section,weights.length,Math.min(...weights),Math.max(...weights)].join(','))
}
assert.deepEqual(totals,{
  hyperbolic:[10,12],
  'Gn order 2':[1,2],
  'Gn order 3':[1,2],
  'asymmetric parabolic':[6,6],
  'elliptic unequal tangents':[8,5524],
})
