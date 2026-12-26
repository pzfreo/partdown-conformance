import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const here='pilots/v027/translated/'
const input=process.argv[2]
const read=p=>readFileSync(p,'utf8')
const saved=input?[]:read(here+'controls.csv').trim().split('\n').slice(1)
const rows=['control,solids,volume,area,step_sha256']
for(const [kind,pitch] of [['gap',6],['touch',4],['overlap',3]]){
  for(let n=2;n<=4;n++){
    const id=kind+'-'+n
    const text=read(here+id+'.part')
    assert(text.includes('rect(4, 3)') && text.includes('extrude(plan, 2)'))
    assert.deepEqual(JSON.parse(text.match(/at: (\[.*\])\)/)[1]),Array.from({length:n},(_,i)=>[i*pitch,0,0]))
    let row
    if(input){
      const step=input+'/'+id+'.step'
      const lines=read(input+'/measurements.txt').split(step+' unresolved []\n')[1].split('volume centroid')[0]
      const masses=[...lines.matchAll(/^solid \d+ valid true geometric true mass Some\(\(([\d.]+), ([\d.]+)\)\) volume refused false bad faces \[\]$/gm)]
      assert.equal(masses.length,lines.match(/^solid /gm).length)
      const total=k=>masses.reduce((sum,m)=>sum+Number(m[k]),0)
      row=[id,masses.length,total(1),total(2),createHash('sha256').update(readFileSync(step)).digest('hex')]
    }else row=saved.shift().split(',')
    const length=4+(n-1)*pitch
    assert.equal(row[0],id)
    assert.equal(Number(row[1]),pitch>4?n:1)
    assert(Math.abs(row[2]-(pitch>4?24*n:6*length))<1e-11)
    assert(Math.abs(row[3]-(pitch>4?52*n:10*length+12))<1e-11)
    assert.match(row[4],/^[a-f0-9]{64}$/)
    rows.push(row.join(','))
  }
}
assert.equal(saved.length,0)
if(input) console.log(rows.join('\n'))
