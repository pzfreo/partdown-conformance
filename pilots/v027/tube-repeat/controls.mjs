import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const here='pilots/v027/tube-repeat/'
const input=process.argv[2]
const read=p=>readFileSync(p,'utf8')
const saved=input?[]:read(here+'controls.csv').trim().split('\n').slice(1)
const rows=['control,solids,volume,area,step_sha256']
for(const [kind,pitch] of [['gap',3],['chain',1.5],['loop',1.5]]){
  for(let n=2;n<=4;n++){
    const id=kind+'-'+n
    const text=read(here+id+'.part')
    assert(text.includes('tube(along: [[5, 1, 0], [5, 1, 3]], d: 2)'))
    const path=Array.from({length:n},(_,i)=>{
      if(!i)return '[0, 0, 0]'
      const x=kind==='loop'&&i>1 ? (i===2?3.5:5) : 5-i*pitch
      const y=kind==='loop'&&i>1 ? 2.5 : 1
      return '['+x+' - 5, '+y+' - 1, 0]'
    })
    assert(text.includes('repeat(seed, at: ['+path.join(', ')+'])'))
    let row
    if(input){
      const step=input+'/'+id+'.step'
      const lines=read(input+'/measurements.txt').split(step+' unresolved []\n')[1].split('volume centroid')[0]
      const masses=[...lines.matchAll(/^solid \d+ valid true geometric true mass Some\(\(([\d.]+), ([\d.]+)\)\) volume refused false bad faces \[\]$/gm)]
      assert.equal(masses.length,lines.match(/^solid /gm).length)
      const total=k=>masses.reduce((sum,m)=>sum+Number(m[k]),0)
      row=[id,masses.length,total(1),total(2),createHash('sha256').update(readFileSync(step)).digest('hex')]
    }else row=saved.shift().split(',')
    const pairs=kind==='gap'?0:kind==='loop'&&n===4?4:n-1
    const half=Math.acos(0.75)
    const section=n*Math.PI-pairs*(2*half-Math.sin(2*half))
    const perimeter=2*Math.PI*n-4*pairs*half
    assert.equal(row[0],id)
    assert.equal(Number(row[1]),pairs?1:n)
    assert(Math.abs(row[2]-3*section)<1e-11)
    assert(Math.abs(row[3]-(2*section+3*perimeter))<1e-11)
    assert.match(row[4],/^[a-f0-9]{64}$/)
    rows.push(row.join(','))
  }
}
assert.equal(saved.length,0)
if(input) console.log(rows.join('\n'))
