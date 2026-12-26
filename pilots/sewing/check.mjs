// Compare complete opaque STEP inputs. Never parse or repair their contents.
import assert from 'node:assert/strict'
import {readFileSync,readdirSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {join} from 'node:path'
const root=process.argv[2]??'suite'
const files=new Map([
 ['fixture-sew-ball','ball-as-one-face.stp'],
 ['fixture-sew-cone','cone-as-one-face-and-its-base.stp'],
 ['fixture-sew-lens','lens-prism-faces.stp'],
 ['fixture-sew-two-squares','two-squares-apart.stp']
])
const read=p=>readFileSync(p,'utf8').trim().split('\n')
const hashes=new Map(read('pilots/sewing/inputs.sha256').map(line=>{
 const [hash,id]=line.split('  ')
 return [id,hash]
}))
assert.equal(hashes.size,28)
let prisms=0
for(const line of read(join(root,'inventory.csv'))){
 const [id,family,request,count,reason]=line.split(',')
 if(request!=='sew')continue
 const dir=join(root,'cases',id)
 assert.equal(count,'0')
 assert.equal(reason,'no direct sew mapping')
 assert.deepEqual(readdirSync(dir).sort(),['index.json','input.step'])
 const info=JSON.parse(readFileSync(join(dir,'index.json')))
 assert.equal(info.id,id)
 assert.equal(info.request,request)
 assert.equal(info.unsupported,reason)
 assert.equal(info.requested_sew_tolerance_mm,0.002)
 const bytes=readFileSync(join(dir,'input.step'))
 assert.equal(createHash('sha256').update(bytes).digest('hex'),hashes.get(id),id)
 assert(hashes.delete(id))
 if(family==='sewing')prisms++
 else {
  assert(files.has(family))
  assert.deepEqual(bytes,readFileSync(join('upstream/suite/fixtures/step',files.get(family))))
  files.delete(family)
 }
}
assert.equal(prisms,24)
assert.equal(files.size,0)
assert.equal(hashes.size,0)
console.log('24 generated inputs and four fixtures preserved with the 0.002 mm sewing argument.')
