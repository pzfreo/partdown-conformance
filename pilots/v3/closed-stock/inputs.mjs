// Annotate the checked-in Springcraft profiles with Partdown 3 length units.
// This is an original-stock diagnostic only. Never generate a moved frame here.
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {join} from 'node:path'
const [batch,dir]=process.argv.slice(2)
assert(['pilot','remaining'].includes(batch))
const cases=JSON.parse(gunzipSync(readFileSync('results/frozen/report.json.gz'))).cases
const held=readFileSync('evidence/holds/lead-overlap.csv','utf8')
const groups=['shells','puck-shells-within-rounds','puck-shells-past-rounds']
const rows=[]
for(const family of groups){
  const group=cases.filter(c=>c.family===family&&c.outcome==='unsupported'&&c.feature?.act==='shell'
    &&c.feature.points.length===0&&['box','revolve','cylinder'].includes(c.a.kind))
  assert.equal(group.length,family==='shells'?13:5)
  for(const c of group){
    // The first, middle and last box and both puck groups were the nine pilots.
    const boxes=group.filter(row=>row.a.kind==='box')
    const cohort=family==='shells'?boxes:group
    const pilot=[0,cohort.length>>1,cohort.length-1].includes(cohort.indexOf(c))
    if(pilot!==(batch==='pilot'))continue
    assert(!held.includes(c.id))
    assert.deepEqual(c.a.frame,{origin:[0,0,0],x:[1,0,0],y:[0,1,0],z:[0,0,1]})
    const base=readFileSync('suite/cases/'+c.id+'/base.part','utf8')
    let stock
    if(c.a.kind==='cylinder'){
      const tube=base.match(/solid0 = (tube\(along: .*\))/)[1]
      assert.equal(tube,'tube(along: [[0, 0, 0], [0, 0, '+c.a.height+']], d: '+2*c.a.radius+')')
      stock=['  stock = '+tube.replace(/\d+(?:\.\d+)?/g,s=>s+' mm')]
    }else{
      const outline=base.match(/loop0_0_0 = (path\(.*\))/)[1]
      assert(/^[\d .,()[\]a-z:]+$/.test(outline))
      const lengths=outline.replace(/\d+(?:\.\d+)?/g,s=>s+' mm')
      const box=c.a.kind==='box'
      if(box)assert(base.includes('extrude(plan0_0, '+c.a.size[2]+')'))
      else assert(c.a.angle===Math.PI*2&&base.includes('revolve(plan0_0, axis: y, at: 0)'))
      const command=box?'extrude(plan, '+c.a.size[2]+' mm)':'revolve(plan, axis: y)'
      stock=['  sketch plan on '+(box?'xy':'xz')+' {',
        '    outline = '+lengths.replaceAll(', line(',',\n      line(').replaceAll(', arc(', ',\n      arc('),
        '  }','  stock = '+command]
    }
    const src=['partdown 3','part "Springcraft" {',...stock,
      '  hollow = shell(wall: '+c.feature.size+' mm)','}',''].join('\n')
    writeFileSync(join(dir,c.id+'.part'),src)
    rows.push({id:c.id,a:c.a,t:c.feature.size})
  }
}
writeFileSync(join(dir,batch+'.ids'),rows.map(c=>c.id+'\n').join(''))
console.log(JSON.stringify(rows))
