import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const read=(name,hash)=>{
  const bytes=readFileSync(process.argv[2]+'/cad/'+name)
  assert.equal(createHash('sha256').update(bytes).digest('hex'),hash)
  return bytes.toString()
}
read('partdown/chassis.part.txt','d2daad51a60c1cca272e0fbd37b754b96571f5a1e33d396ca4a289b86b91b400')
const step=read('step/chassis.step','ccc6cd2df892c05878b088888f3fd0ee4239a83fd19295a8875403bbf1e27e66')
const rows=re=>new Map([...step.matchAll(re)].map(([,i,data])=>[+i,data]))
const points=rows(/#(\d+)=CARTESIAN_POINT\('',\(([^)]+)\)\);/g)
const vertices=rows(/#(\d+)=VERTEX_POINT\('',#(\d+)\);/g)
function verify(id,...expected){
  const xyz=points.get(+vertices.get(id)).split(',').map(Number)
  assert.equal(xyz.length,3)
  assert(Math.hypot(...xyz.map((v,i)=>v-expected[i]))<1e-9,id)
}
const left=-75/2,center=left+3,depth=3.4,lip=(164-162.1)/2
for(const [i,j,k,y,dy,d] of [[34,132,130,0,0.3,0.3],[30,74,76,depth,-0.25,0.25]]){
  verify(i,center,y+dy,0)
  verify(j,center,y,d)
  verify(k,left+d,y,3)
}
verify(106,center,0,lip)
verify(152,center,0.13,lip)
