import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {gunzipSync} from 'node:zlib'
import {promisify} from 'node:util'
import {execFile} from 'node:child_process'
import {join} from 'node:path'
const hash=b=>createHash('sha256').update(b).digest('hex')
const pi=Math.PI
function measures(p){
 const {size,radius:r,height:h,major:R,minor:t,bottom:b,top:a}=p
 switch(p.kind){
  case 'sphere':return [4*pi*r**3/3,4*pi*r*r,[0,0,0]]
  case 'torus':return [2*pi*pi*R*t*t,4*pi*pi*R*t,[0,0,0]]
  case 'cylinder':return [pi*r*r*h,2*pi*r*(h+r),[0,0,h/2]]
  case 'box':{
   const [x,y,z]=size
   return [x*y*z,2*(x*y+x*z+y*z),size.map(v=>v/2)]
  }
  case 'cone':{
   const sum=b*b+a*b+a*a
   return [pi*h*sum/3,pi*(b*b+a*a+(a+b)*Math.hypot(h,a-b)),[0,0,h*(b*b+2*a*b+3*a*a)/(4*sum)]]
  }
  default:throw Error(p.kind)
 }
}

const run=promisify(execFile)
export function frozen(){
 return JSON.parse(gunzipSync(readFileSync(new URL('../results/frozen/report.json.gz',import.meta.url)))).cases
}
export async function verifyStock(a,id,src,alternatives,observed,directory){
 const expected=a.kind==="cylinder"?[]:[a.kind+" -> "+(a.kind==="box"?"extrude":"revolve")]
 assert.deepEqual(alternatives,expected)
 const [volume,area,local]=measures(a)
 const f=a.frame
 const centroid=f.origin.map((x,i)=>x+local[0]*f.x[i]+local[1]*f.y[i]+local[2]*f.z[i])
 if(directory){
  const path=join(directory,id+'.step')
  const {stdout}=await run('target/release/examples/inspect_export',[path])
  assert(stdout.includes('unresolved []'))
  assert.equal(stdout.match(/^solid \d+ valid /gm)?.length,1)
  const mass=stdout.match(/solid 0 valid true geometric true mass Some\(\(([\d.e+-]+), ([\d.e+-]+)\)\)/)
  const center=stdout.match(/volume centroid Some\(\([^,]+, (\[.*?\])/)
  assert(mass&&center,id)
  observed[id]={source:hash(src),step:hash(readFileSync(path)),volume:+mass[1],area:+mass[2],centroid:JSON.parse(center[1])}
 }
 const row=observed[id]
 assert.equal(row.source,hash(src))
 assert(/^[0-9a-f]{64}$/.test(row.step))
 assert.equal(row.centroid.length,3)
 const actual=[row.volume,row.area,...row.centroid]
 for(const [i,x] of [volume,area,...centroid].entries())
  assert(Math.abs(x-actual[i])<1e-7,id+' '+i+' '+x+' vs '+actual[i])
}
