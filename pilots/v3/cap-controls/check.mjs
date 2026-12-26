// Offline check, or collect the ordinary CLI logs and Quiddity measurements.
import {readFileSync,existsSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const base='pilots/v3/cap-controls/'
const work=process.argv[2]
const read=p=>readFileSync(p,'utf8')
const hash=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
const saved=work?[]:read(base+'measurements.csv').trim().split('\n').slice(1)
const rows=['name,source_sha256,status,step_sha256,volume,area,x,y,z']
const pi=Math.PI
// Ellipse perimeter from the speed of (10 cos t,6 sin t).
function perimeter(n){
  let sum=0
  for(let i=0;i<n;i++){
    const t=2*pi*i/n
    sum+=Math.hypot(10*Math.sin(t),6*Math.cos(t))
  }
  return sum*2*pi/n
}
const ellipse=perimeter(4096)
assert(Math.abs(ellipse-perimeter(2048))<1e-11)
function predict(kind,a,b){
  const slope=Math.hypot(a,b)
  if(kind==='block'){
    const lost=6*a*b,V=1920-lost
    return [V,992+12*(slope-a-b)-a*b,-lost*(10-a/3)/V,0,(7680-lost*(8-b/3))/V]
  }
  const P=kind==='round'?12*pi:ellipse,S=kind==='round'?36*pi:60*pi
  assert(a<3.6)
  const I=P*a/2-pi*a*a/3,J=P*a/3-pi*a*a/4
  const V=S*8-b*I
  const A=2*S-P*a+pi*a*a+P*(8-b)+(P-pi*a)*slope
  return [V,A,0,0,(32*S-b*((8-b)*I+b*J))/V]
}
function matches(actual,expected){
  return expected.every((v,i)=>Math.abs(v-actual[i])<=1e-7*Math.max(1,Math.abs(v)))
}
for(const kind of ['block','round','oval','interior','rim','point']){
  const folder=['block','round','oval'].includes(kind)?'':'selectors/'
  for(const [a,b] of [[1,2],[2,1],[1,3]]){
    const name=kind+'-'+a+'-'+b
    const path=base+folder+name+'.part'
    const source=hash(path)
    const expected=kind==='oval'?'ambiguous edge':kind==='point'?'expected face group':'measured'
    const prefix=[name,source,expected]
    let row
    if(work){
      const root=work+'/'+name
      const log=read(root+'.log')
      if(expected!=='measured'){
        assert(log.includes('error: '+path+':7:') && log.includes(expected))
        assert(!existsSync(root+'.step'))
        row=[...prefix,...Array(6).fill('')]
      }else{
        const report=read(root+'.txt')
        assert(report.includes(' unresolved []'))
        assert.equal(report.match(/^solid /gm)?.length,1)
        const mass=report.match(/^solid 0 valid true geometric true mass Some\(\(([^,]+), ([^)]+)\)\) volume refused false bad faces \[\]$/m)
        const centroid=report.match(/^volume centroid Some\(\(([^,]+), \[([^\]]+)\]/m)
        assert(Math.abs(+mass[1]-Number(centroid[1]))<1e-8)
        row=[...prefix,hash(root+'.step'),mass[1],mass[2],...centroid[2].split(', ')]
      }
    }else row=saved.shift().split(',')
    assert.deepEqual(row.slice(0,3),prefix)
    assert.equal(row.length,9)
    if(expected==='measured'){
      assert.match(row[3],/^[0-9a-f]{64}$/)
      const actual=row.slice(4).map(Number)
      assert(matches(actual,predict(kind,a,b)),name+' '+actual+' vs '+predict(kind,a,b))
      assert(!matches(actual,predict(kind,b,a)))
    }else assert(row.slice(3).every(e=>e===''))
    rows.push(row.join(','))
  }
}
assert.equal(saved.length,0)
if(work)console.log(rows.join('\n'))
