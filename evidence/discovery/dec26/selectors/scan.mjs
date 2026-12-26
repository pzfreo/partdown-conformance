// Retain identifiers, line numbers and syntax categories only.
import {execFile,execFileSync} from 'node:child_process'
import {promisify} from 'node:util'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const run=promisify(execFile)
import {readFileSync} from 'node:fs'
const extra=process.argv[2]==='--additional'
const roots=extra?readFileSync(new URL('additional.csv',import.meta.url),'utf8')
  .trim().split('\n').slice(1).map(row=>{
    const [repo,sha,,,parts,steps]=row.split(',')
    return [repo,sha,Number(parts),Number(steps)]
  }):[
 ['ostapyrih/Arclet-Hardware','6dbb575d8764189f21dd10626367af93492a816a',28],
 ['burakcakirer/ee423-rgb-laser-display','62929fa0b9323711b62b86e0cf7d7a4430862823',30],
 ['eightlines/HapticDisplay','f75510c2f2f20fc60403fc02eaa201b293e2d5f9',14],
 ['prasodium/balance-bot','07758a8b51ad9aeb67e3a0fd5fd200282f1a15c5',25],
 ['rjbarbour/aprilia-450','49d116f6f936ff28f05a27ac6d7e150a6590200d',216]
]
function inspect(s){
  const stack=[], observations=[]
  const tokens=s.matchAll(/\/\/[^\n]*|"(?:[^"\\]|\\.)*"|[a-zA-Z_]\w*|[^\s]/g)
  let previous='', line=1, last=0
  for(const {0:token,index} of tokens){
    if(token.startsWith('//'))continue
    line+=s.slice(last,index).split('\n').length-1
    last=index
    const caller=stack.at(-1)||'outer'
    if(token==='('){
      if(['draft','near','faces','shell','offset_faces','move_faces','delete_faces','thicken','offset'].includes(previous))
        observations.push(line+':'+caller+'/'+previous)
      stack.push(/^\w+$/.test(previous)?previous:'expr')
    }else if(token===')')stack.pop()
    else if(token===':' && (['draft','near'].includes(previous)||previous==='along'&&caller==='chamfer'))
      observations.push(line+':'+caller+'/'+previous+'-arg')
    previous=token
  }
  return observations.join(' ')
}
console.log('source,blob,version,observations')
for(const [repo,sha,count,steps] of roots){
  const {tree,truncated}=JSON.parse(execFileSync('gh',['api','repos/'+repo+'/git/trees/'+sha+'?recursive=1'],{maxBuffer:16e6}))
  assert(!truncated)
  const found=tree.filter(t=>/\.st(ep|p)$/i.test(t.path)).length
  if(extra)assert.equal(found,steps,repo)
  else console.error(repo,found)
  const parts=tree.filter(t=>t.type==='blob'&&/\.part(\.txt)?$/i.test(t.path))
  assert.equal(parts.length,count)
  for(let start=0;start<count;start+=6){
    const rows=await Promise.all(parts.slice(start,start+6).map(async t=>{
      const ref=repo+'/'+sha+'/'+t.path.split('/').map(encodeURIComponent).join('/')
      const {stdout}=await run('curl',['--retry','3','-fsSL','https://raw.githubusercontent.com/'+ref],{encoding:'buffer',maxBuffer:8e6})
      assert.equal(createHash('sha1').update('blob '+stdout.length+'\0').update(stdout).digest('hex'),t.sha)
      const s=stdout.toString()
      assert(!/all rights reserved|noncommercial|non-commercial|no redistribution/i.test(s),t.path)
      const version=s.match(/^\s*partdown\s+([23])\b/m)?.[1]??'unknown'
      return ['https://github.com/'+ref.replace('/'+sha+'/','/blob/'+sha+'/'),t.sha,version,inspect(s)].join(',')
    }))
    console.log(rows.join('\n'))
  }
}
