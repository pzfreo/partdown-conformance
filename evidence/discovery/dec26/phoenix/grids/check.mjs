// Read only the pinned public source and AP214 exports. No CAD operations.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {basename,join} from 'node:path'
import {createHash} from 'node:crypto'

const manifest=fs.readFileSync(new URL('files.tsv',import.meta.url),'utf8')
const files=new Map()
for(const line of manifest.trim().split('\n')){
  const [path,hash,size]=line.split('\t')
  const f=basename(path)
  const bytes=fs.readFileSync(join(process.argv[2],f))
  assert.equal(createHash('sha1').update('blob '+size+'\0').update(bytes).digest('hex'),hash)
  assert(!files.has(f))
  files.set(f,bytes.toString())
}
const sources=[...files].filter(([f])=>f.endsWith('.part.txt'))
assert.equal(sources.length,210)
const text=sources.map(([,s])=>{
  assert(s.startsWith('partdown 2\n'))
  return s.replace(/\/\/[^\n]*/g,'')
}).join('\n')
for(const [key,re] of Object.entries({
  offset:/\boffset\s*\(/g, knot_or_control:/\b(?:knots?|periodic|controls?|weights?|bspline|nurbs)\s*[:(]/ig,
  spline:/\bspline\s*\(/g, sew:/\bsew\s*\(/g, cut_sew:/\bcut\s*\(\s*sew\s*:/g
})) console.log(key,[...text.matchAll(re)].length)

const diff=(a,b)=>a.map((x,i)=>x-b[i])
const scale=(a,k)=>a.map(x=>k*x)
const norm=a=>Math.hypot(...a)
const transpose=grid=>grid[0].map((_,i)=>grid.map(row=>row[i]))
const maxError=(a,b)=>Math.max(...diff(a,b).map(Math.abs))
// Sum chord powers across all parallel lines before normalizing.
function parameters(lines,alpha){
  const t=[0]
  for(let j=1;j<lines[0].length;j++){
    const step=lines.reduce((s,line)=>s+norm(diff(line[j],line[j-1]))**alpha,0)
    t.push(t.at(-1)+step)
  }
  return t.map(x=>x/t.at(-1))
}

// Cubic Cox-de Boor basis at the distinct knots, clamped on both ends.
function basis(knots,t){
  const k=[0,0,0,...knots,1,1,1]
  if(t===1) return Array.from({length:k.length-4},(_,i)=>+(i===k.length-5))
  let b=k.slice(1).map((v,i)=>+(k[i]<=t && t<v))
  for(let d=1;d<=3;d++){
    const ratio=(x,y)=>y===0?0:x/y
    b=b.slice(1).map((v,i)=>b[i]*ratio(t-k[i],k[i+d]-k[i])+v*ratio(k[i+d+1]-t,k[i+d+1]-k[i+1]))
  }
  return b
}
function derivative(points,k,degree){
  return points.slice(1).map((p,i)=>scale(diff(p,points[i]),degree/(k[i+degree+1]-k[i+1])))
}
function seam(row,v){
  let k=[0,0,0,...v,1,1,1]
  const errors=[]
  for(let j=0;j<=2;j++){
    errors.push(norm(diff(row[0],row.at(-1))))
    row=derivative(row,k,3-j)
    k=k.slice(1,-1)
  }
  return errors
}

function check(src,code,entity,line){
  const call=files.get(src+'.part.txt').split('\n')[line-1]
  const grid=JSON.parse(call.split(/(?:sew\(|cut\(sew: )/)[1].slice(0,-1))[0]
  for(const row of grid)assert.deepEqual(row[0],row.at(-1))
  const step=files.get([...files.keys()].find(f=>f.startsWith('NV-HD-'+code+'_')))
  assert(step.includes('SI_UNIT(.MILLI.,.METRE.)'))
  const rows=new Map([...step.matchAll(/^#(\d+)=(.*);$/gm)].map(([,id,s])=>[+id,s]))
  const xyz=id=>rows.get(+id).match(/\(([-+0-9.,E]+)\)/)[1].split(',').map(Number)
  const match=rows.get(entity).match(/^B_SPLINE_SURFACE_WITH_KNOTS\('',3,3,\((.*)\),\.UNSPECIFIED\.,\.F\.,\.T\.,\.F\.,\((.*?)\),\((.*?)\),\((.*?)\),\((.*?)\),\.UNSPECIFIED\.\)$/)
  assert(match)
  const poles=[...match[1].matchAll(/\(([^)]+)\)/g)].map(m=>m[1].split(',').map(ref=>xyz(ref.slice(1))))
  const [mu,mv,u,v]=match.slice(2).map(s=>s.split(',').map(Number))
  for(const [knots,mult,n] of [[u,mu,grid.length],[v,mv,grid[0].length]]){
    assert.equal(knots.length,n)
    assert.deepEqual(mult,[4,...Array(n-2).fill(1),4])
  }
  assert.equal(poles.length,u.length+2)
  assert(poles.every(row=>row.length===v.length+2))
  const errors=[0,0.5,1].map(alpha=>Math.max(maxError(u,parameters(transpose(grid),alpha)),maxError(v,parameters(grid,alpha))))
  assert(errors[1]<1e-12 && errors[0]>1e-4 && errors[2]>1e-4)
  const bu=u.map(t=>basis(u,t)),bv=v.map(t=>basis(v,t))
  let max=0
  for(const [i,row] of grid.entries())for(const [j,p] of row.entries()){
    const q=[0,0,0]
    for(const [a,x] of bu[i].entries())if(x)for(const [b,y] of bv[j].entries())if(y)
      for(let z=0;z<3;z++)q[z]+=x*y*poles[a][b][z]
    max=Math.max(max,norm(diff(p,q)))
  }
  assert(max<1e-10)
  const seamErrors=transpose(poles.map(row=>seam(row,v))).map(a=>Math.max(...a))
  assert(seamErrors[0]<1e-11 && seamErrors[1]<1e-10 && seamErrors[2]<1e-8)
  // Third derivative is constant on each open cubic span.
  // Equality at the first and last interior breaks tests not-a-knot ends.
  const breaks=transpose(poles).map(column=>{
    let k=[0,0,0,...u,1,1,1],q=column
    for(let degree=3;degree>0;degree--){
      q=derivative(q,k,degree)
      k=k.slice(1,-1)
    }
    return q.slice(1).map((p,i)=>norm(diff(p,q[i])))
  })
  const jumps=transpose(breaks).map(a=>Math.max(...a))
  const ends=Math.max(jumps[0],jumps.at(-1))
  assert(ends<1e-7 && Math.max(...jumps.slice(1,-1))>1)
  const senses=[...rows.values()].filter(s=>s.startsWith('ADVANCED_FACE')&&s.includes(',#'+entity+',')).map(s=>s.slice(-4,-1))
  assert(senses.length)
  console.log(code,entity,src,line,u.length,v.length,senses.join(''),...[...errors,max,...seamErrors,ends].map(x=>x.toExponential(4)))
  if(entity===598){
    for(const [face,id,y,sense] of [[1296,603,49.5,'T'],[1301,607,32,'F']]){
      assert(rows.get(face).endsWith(',#'+id+',.'+sense+'.)'))
      const frame=rows.get(id).match(/^PLANE\('',#(\d+)\)/)[1]
      const [p,n]=[...rows.get(+frame).matchAll(/#(\d+)/g)].map(m=>xyz(m[1]))
      assert(Math.abs(p[1]-y)<1e-12 && norm(diff(n,[0,1,0]))<1e-12)
    }
  }
}
check('hd_01','01',1526,13)
check('hd_01_t1','01',1951,7)
check('hd_02','02',738,7)
check('hd_02','02',433,8)
check('hd_03','03',598,7)
check('hd_03','03',357,8)
