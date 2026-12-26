import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {existsSync,readFileSync} from 'node:fs'
import {join} from 'node:path'
import {fileURLToPath} from 'node:url'

const dir=fileURLToPath(new URL('.',import.meta.url))
const read=p=>readFileSync(p,'utf8')
const results=process.argv[2]
const pi=Math.PI
const sections={
  block:[192,56,0,0],
  drum:[36*pi,12*pi,0,0],
  // Area, perimeter and first moments in YZ after removing the corner triangle.
  chamfered:[190,52+2*Math.SQRT2,-44/3,-32/3]
}
const rows=['name,source_sha256,volume,area,x,y,z,status']
for(const [group,[area,perimeter,my,mz]] of Object.entries(sections)){
  for(const diameter of [2,3,4]){
    const name=group+'-'+diameter
    const source=read(join(dir,name+'.part'))
    const hash=createHash('sha256').update(source).digest('hex')
    const r=diameter/2
    const end=area-pi*r*r
    const expected=[10*end,2*end+10*(perimeter+2*pi*r),0,my/end,mz/end]
    let status='rejected at 5:25'
    if(results){
      const step=join(results,name+'.step')
      if(existsSync(step)){
        const log=read(join(results,name+'.mass'))
        assert(log.includes(step+' unresolved []'))
        assert.equal(log.match(/^solid /gm)?.length,1)
        const m=log.match(/^solid 0 valid true geometric true mass Some\(\(([^,]+), ([^)]+)\)\) volume refused false bad faces \[\]$/m)
        const c=log.match(/^volume centroid Some\(\(([^,]+), \[([^\]]+)\]\)\)$/m)
        assert(m && c && Math.abs(+m[1]-c[1])<1e-7)
        const measured=[m[1],m[2],...c[2].split(', ')]
        assert.equal(measured.length,5)
        expected.forEach((v,i)=>assert(Math.abs(v-Number(measured[i]))<1e-7,name+' field '+i))
        status='measured'
      }else{
        assert.equal(read(join(results,name+'.log')).trim(),
          'error: pilots/v2/right-hole/'+name+'.part:5:25: expected ","')
      }
    }
    rows.push([name,hash,...expected,status].join(','))
  }
}
if(results)console.log(rows.join('\n'))
else assert.equal(rows.join('\n')+'\n',read(join(dir,'checks.csv')))
