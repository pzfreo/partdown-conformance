// Read the six successful control exports. Never generate or modify a solid.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {promisify} from 'node:util'
import {execFile} from 'node:child_process'
import {join} from 'node:path'
const hash=data=>createHash('sha256').update(data).digest('hex')
const directory=process.argv[2]
const saved=JSON.parse(readFileSync(new URL('measurements.json',import.meta.url)))
const result={}
for(const shape of ['wall','shelf','slot']){
 for(const mask of ['stock','partial','full']){
  const name=shape+'-'+mask
  const src=readFileSync(new URL(name+'.part',import.meta.url),'utf8')
  const d=mask==='partial'?1:3
  assert(src.includes('by: '+d+', within: '+(mask==='stock'?'plan':'zone')+')'))
  const source=hash(src)
  if(mask==='stock'){
   result[name]={source}
   continue
  }
  const file=directory&&join(directory,name+'.step')
  let row=saved[name]
  if(file){
   const {stdout:text}=await promisify(execFile)('target/release/examples/inspect_export',[file],{encoding:'utf8'})
   assert(text.includes('unresolved []'))
   assert.equal(text.match(/^solid \d+ valid /gm)?.length,1)
   const match=text.match(/solid 0 valid true geometric true mass Some\(\(([\d.e+-]+), ([\d.e+-]+)\)\)/)
   assert(match)
   row={source,step:hash(readFileSync(file)),volume:Number(match[1]),area:Number(match[2])}
  }
  assert.equal(row.source,source)
  const width=shape==='wall'?10+d:10
  // Missing rectangle in the cross section. A slot has two exposed
  // internal returns until it closes, a corner recess has none extra.
  const gap=shape==='wall'?0:(3-d)*(shape==='slot'?4:6)
  const area=6*width-gap
  const perimeter=2*(width+6)+(shape==='slot'&&d<3?8:0)
  assert(Math.abs(row.volume-4*area)<1e-10)
  assert(Math.abs(row.area-(2*area+4*perimeter))<1e-10)
  result[name]=row
 }
}
if(directory)console.log(JSON.stringify(result,null,2))
else {
 assert.deepEqual(result,saved)
 console.log('Nine sources verified. Six measured exports agree with volume and area formulas.')
}
