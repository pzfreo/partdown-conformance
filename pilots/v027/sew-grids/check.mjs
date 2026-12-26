// Original independent controls. Test a prediction from the paired public grids.
// A point-grid surface does not satisfy the STEP sewing protocol.
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import {spawnSync} from 'node:child_process'
import assert from 'node:assert/strict'

const folder='pilots/v027/sew-grids'
const work=process.argv[2]
const saved=work?[]:readFileSync(join(folder,'checks.csv'),'utf8').trim().split('\n').slice(1)
const out=['name,source_sha256,expected_volume,expected_x,expected_y,expected_z,build,measurement']
for(const kind of ['straight','flared','sheared'])for(const r of [1,2,3]){
  const name=kind+'-'+r
  const path=join(folder,name+'.part')
  const bytes=readFileSync(path)
  const hash=createHash('sha256').update(bytes).digest('hex')
  const grid=JSON.parse(bytes.toString().split(' = sew(')[1].split(')')[0])[0]
  const slope=+(kind==='flared'),drift=+(kind==='sheared')
  assert.equal(grid.length,6)
  for(const [y,row] of grid.entries()){
    const a=r+slope*y,x=drift*y
    assert.deepEqual(row,[[x+a,y,0],[x,y,a],[x-a,y,0],[x,y,-a],[x+a,y,0]])
  }
  // Integral of the squared radius and its first moment over 0 <= y <= 5.
  const section=5*r*r+25*r*slope+125*slope*slope/3
  const moment=25*r*r/2+250*r*slope/3+625*slope*slope/4
  const y=moment/section
  const expected=[61/20*section,drift*y,y,0]
  const prefix=[name,hash,...expected].join(',')
  if(!work){
    const row=saved.shift()
    assert(row.startsWith(prefix+','))
    assert.match(row,/,rejected,unmeasured$|,built,matched$/)
    continue
  }
  const step=join(work,name+'.step')
  const result=spawnSync(process.env.PARTUP,['build',path,'-o',step],{encoding:'utf8'})
  if(result.error)throw result.error
  if(result.status!==0){
    assert.equal(result.signal,null)
    assert(result.stderr.includes(path+':3:10: expected "tube"'),result.stderr)
    console.error(name,result.stderr.trim())
    out.push(prefix+',rejected,unmeasured')
    continue
  }
  const q=spawnSync('target/release/examples/inspect_export',[step],{encoding:'utf8'})
  assert.equal(q.status,0)
  assert(q.stdout.includes(' unresolved []'))
  assert.equal(q.stdout.match(/^solid /gm)?.length,1)
  assert(q.stdout.includes('solid 0 valid true geometric true'))
  const m=q.stdout.match(/volume centroid Some\(\(([^,]+), \[([^\]]+)\]/)
  const numbers=[m[1],...m[2].split(',')].map(Number)
  assert.equal(numbers.length,4)
  expected.forEach((v,i)=>assert(Math.abs(v-numbers[i])<=1e-7*Math.max(1,Math.abs(v)),name))
  out.push(prefix+',built,matched')
}
assert.equal(saved.length,0)
if(work)console.log(out.join('\n'))
