// Check new second-opinion summaries against the untouched 0.2.7 records.
// Arguments are the two second-opinion directories, pilot first.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'

const read=(root,file)=>JSON.parse(readFileSync(join(root,file),'utf8'))
const dirs=process.argv.slice(2)
assert.equal(dirs.length,2,'provide pilot and confirmation replay directories')
const differences=[]
const ids=new Set()
let exports=0
for(const [i,old] of ['pilots/v027','pilots/v027/confirm'].entries()){
  const original=read(old,'comparison.json')
  const replay=read(dirs[i],'comparison.json')
  assert.equal(replay.cases.length,i===0?3:21)
  for(const pair of replay.cases){
    const {clauses_differ,clause_differences,...fields}=pair
    assert(!ids.has(pair.id))
    ids.add(pair.id)
    const saved=original.cases.find(c=>c.id===pair.id)
    // This also checks every export hash, both readers' measurements,
    // and any reported measurement issues.
    assert.deepEqual(fields,saved,pair.id)
    exports+=Object.keys(fields.exports).length
    assert.equal(clauses_differ,clause_differences.length>0)
    for(const diff of clause_differences) differences.push({id:pair.id,...diff})
  }
}
assert.equal(ids.size,24)
assert.equal(exports,288)
assert.deepEqual(differences,[{
  id:'lofts-smooth-7592ff5c22a72263',clause:'Q11',occurrence:1,
  quiddity:{ok:false,tier:'fail'},occt:{ok:true,tier:'1e-7'}
}])
console.log({lofts:ids.size,exports,differences})
