// Compare native classifiers only on discrepancies from the original B15 samples.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
import {execFile} from 'node:child_process'
import {gunzipSync} from 'node:zlib'
function run(command,args,input){
  return new Promise((resolve,reject)=>{
    const proc=execFile(command,args,{timeout:30000},(err,out)=>err?reject(err):resolve(out.trim().split('\n')))
    proc.stdin.end(input)
  })
}
const [report,file,reader]=process.argv.slice(2)
const {id,sha256,misses}=JSON.parse(readFileSync(report))
const archive=JSON.parse(gunzipSync(readFileSync(new URL('../occt-comparison.json.gz',import.meta.url))))
assert.equal(archive.cases.find(c=>c.id===id).exports['0006'].sha256,sha256)
assert.equal(createHash('sha256').update(readFileSync(file)).digest('hex'),sha256)
assert(misses.length>0)
const coords=misses.map(m=>m.point.join(' ')).join('\n')
const newer=await run(reader,[file],coords+'\n')
const query='classify 1e-7 '+misses.length+' '+coords.replaceAll('\n',' ')
const response=await run('target/release/occt-measure',[],file+'\n'+query+'\n')
assert.equal(response.length,2)
assert.equal(response[0],'OCCT 7.8.1')
const occt=JSON.parse(response[1])
assert.equal(newer.length,misses.length)
assert.equal(occt.length,misses.length)
console.log(JSON.stringify({id,sha256,misses:misses.map((m,i)=>({...m,quiddity074:newer[i],occt:occt[i]}))},null,2))
