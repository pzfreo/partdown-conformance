// Public design sources only. Pin and verify each Git blob before counting.
import {execFile,execFileSync} from 'node:child_process'
import {promisify} from 'node:util'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const run=promisify(execFile)
const roots=[
  ['SaieshwarTech/eeg-speech-headband','3b051702e88e1613014937df90c16f68327d72cc','hardware/',32],
  ['mikebarkmin/rheinwatt','62d09c9bff75b998d3843e5ee1f7ffa221ddf716','art/',169]
]
console.log('url,blob,version,spline,offset,plot,control_or_knot,slab,shell,other_edits,spline_context,offset_input,slab_input')
for(const [repo,sha,dir,count] of roots){
  const {tree,truncated}=JSON.parse(execFileSync('gh',['api','repos/'+repo+'/git/trees/'+sha+'?recursive=1'],{maxBuffer:16e6}))
  assert(!truncated)
  const parts=tree.filter(t=>t.type==='blob'&&t.path.startsWith(dir)&&/\.part(\.txt)?$/i.test(t.path))
  assert.equal(parts.length,count,repo)
  const rows=[]
  for(let start=0;start<parts.length;start+=5){
    const group=parts.slice(start,start+5)
    rows.push(...await Promise.all(group.map(async t=>{
      const ref=repo+'/'+sha+'/'+t.path.split('/').map(encodeURIComponent).join('/')
      const {stdout}=await run('curl',['--retry','3','-fsSL','https://raw.githubusercontent.com/'+ref],{encoding:'buffer',maxBuffer:8e6})
      assert.equal(createHash('sha1').update('blob '+stdout.length+'\0').update(stdout).digest('hex'),t.sha)
      const s=stdout.toString().replace(/"(?:[^"\\]|\\.)*"|\/\/[^\n]*/g,'')
      const version=s.match(/\bpartdown\s+([23])\b/)?.[1]
      assert(version,t.path)
      const args=re=>[...s.matchAll(re)].map(m=>m[1]).join(" ")
      const hits=re=>[...s.matchAll(re)].map(m=>s.slice(0,m.index).split('\n').length).join(' ')
      return ['https://github.com/'+ref.replace('/'+sha+'/','/blob/'+sha+'/'),t.sha,version,
        hits(/\bspline\s*\(/g),hits(/\boffset\s*\(/g),hits(/\bplot\s*\(/g),
        hits(/\b(?:knots?|degree|ctrl|controls?|weights?|periodic|closed)\s*:/g),
        hits(/\bslab\s*\(/g),hits(/\bshell\s*\(/g),
        hits(/\b(?:draft|delete_faces|move_faces|offset_faces|thicken|sew|affine|difference_all)\s*\(/g),
        args(/\b(along:|line|arc|path)\s*[^\n]*?\bspline\s*\(/g),
        args(/\boffset\s*\(\s*(\w+)/g),args(/\bslab\s*\(\s*(\w+)/g)].join(',')
    })))
  }
  console.log(rows.join('\n'))
}
