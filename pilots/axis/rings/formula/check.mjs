// Independent integrals of the periodic cubic basis. No CAD or STEP calls.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const read = path => readFileSync(new URL(path,import.meta.url),'utf8')
const errors = read('diagnostics.txt').trim().split('\n')
assert.equal(errors.length,15)
for (const n of [8,40]) {
  const angle=2*Math.PI/n, radius=2.5*(4+2*Math.cos(angle))/6
  const minX=2.4-radius
  // Three-point Gauss integration on one span. Products of a cubic
  // and a quadratic have degree <= 5. All n spans have the same integral
  // in coordinates relative to the centre by rotational symmetry.
  let area=0
  for(const [t,w] of [[-Math.sqrt(3/5),5/9],[0,8/9],[Math.sqrt(3/5),5/9]]) {
    const u=(1+t)/2
    const b=[(1-u)**3,4-6*u*u+3*u**3,1+3*u+3*u*u-3*u**3,u**3]
    const db=[-3*(1-u)**2,-12*u+9*u*u,3+6*u-9*u*u,3*u*u]
    // Cross product of controls i,j is R² sin((j-i) angle).
    for(let i=0;i<4;i++) for(let j=0;j<4;j++) {
      area+=n*w*2.5**2*b[i]*db[j]*Math.sin((j-i)*angle)/(4*36)
    }
  }
  assert.equal(minX>0,n===8)
  if(n===8) assert(Math.abs(area/2.5**2-2.55498075746545)<1e-13)
  console.log({n,radius,minX,area,quarterVolume:minX>0?area*2.4*Math.PI/2:null})
  for(const op of ['loft','section','turn']) {
    for(const mode of n===8?['formula','named']:['formula']) {
      const file=op+'-'+mode+n+'.part'
      const source=read(file)
      assert(source.includes(String(radius)))
      assert(source.includes('from: 0 deg, to: '+(360-360/n)+' deg, count: '+n))
      const diagnostics=errors.filter(s=>s.startsWith('error: pilots/axis/rings/formula/'+file+':'))
      const named=mode==='named'
      assert.equal(diagnostics.length,named?1:2)
      const [,line,col,message]=diagnostics[0].match(/\.part:(\d+):(\d+): (.*)$/)
      assert.equal(message,named?'expected Ratio':'expected ")"')
      const row=source.split('\n')[line-1]
      assert.equal(row.indexOf(named?'0 deg':'plot(')+(named?1:5),Number(col))
    }
  }
}
