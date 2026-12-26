import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {join} from 'node:path'
import {fileURLToPath} from 'node:url'
const dir=fileURLToPath(new URL('.',import.meta.url))
const out=process.argv[2]
const sha=path=>createHash('sha256').update(readFileSync(path)).digest('hex')
const header='control,source_sha256,step_sha256,faces,volume,area,x,y,z'
const saved=out?[]:readFileSync(join(dir,'measurements.csv'),'utf8').trim().split('\n')
if(out)console.log(header)
else assert.equal(saved.shift(),header)
for(const [family,angles] of Object.entries({retained:[10,20,30],ridge:[45,60,80],single:[55,65,88]})){
  for(const degrees of angles){
    const name=family+'-'+degrees
    const source=join(dir,name+'.part')
    const row=[name,sha(source)]
    if(out){
      const step=join(out,name+'.step')
      const log=readFileSync(join(out,name+".mass"),"utf8")
      assert(log.includes(step+" unresolved []"))
      assert.equal(log.match(/^solid /gm)?.length,1)
      const mass=log.match(/^solid 0 valid true geometric true mass Some\(\(([^,]+), ([^)]+)\)\) volume refused false bad faces \[\]$/m)
      assert(mass,name)
      const centroid=log.match(/^volume centroid Some\(\(([^,]+), \[([^\]]+)\]\)\)$/m)
      assert(centroid && Math.abs(+centroid[1]-mass[1])<1e-7)
      row.push(sha(step),log.match(/^  face /gm).length,mass[1],mass[2],...centroid[2].split(', '))
    }else{
      const fields=saved.shift().split(',')
      assert.deepEqual(fields.slice(0,2),row)
      row.push(...fields.slice(2))
    }
    assert.equal(row.length,9)
    assert.match(row[2],/^[a-f0-9]{64}$/)
    const theta=degrees*Math.PI/180
    const m=family==='single'?1:2
    const slope=m*Math.tan(theta)
    const h=Math.min(10,12/slope), top=12-h*slope
    assert.equal(h===10,family==='retained')
    assert.equal(+row[3],h===10?6:5)
    const section=h*(12+top)/2
    const z=(6*h*h-slope*h**3/3)/section
    const x=m===1?-z*slope/2:0
    const area=2*section+8*(12+top+h*(m/Math.cos(theta)+2-m))
    const expected=[8*section,area,x,0,z]
    for(const [i,value] of expected.entries()){
      assert(Math.abs(+row[i+4]-value)<1e-7,name+' field '+i)
    }
    if(out)console.log(row.join(','))
  }
}
assert.equal(saved.length,0)
