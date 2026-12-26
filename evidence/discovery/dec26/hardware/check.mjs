import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const rows=readFileSync(new URL('files.csv',import.meta.url),'utf8').trim().split('\n').slice(1)
const paths=new Set(), blobs=new Set()
const count={}
const words=s=>s.split(' ').filter(Boolean)
for (const row of rows) {
  const [url,blob,v,spline,offset,plot,keys,slab,shell,other,where,region,brush]=row.split(',')
  assert.match(blob,/^[a-f0-9]{40}$/)
  assert(!paths.has(url))
  paths.add(url)
  blobs.add(blob)
  assert.equal(plot+keys+other,'')
  const add=k=>count[k]=(count[k]??0)+1
  add(v)
  for (const [lines,context,kind] of [[spline,where,'spline'],[offset,region,'offset'],[slab,brush,'slab']]) {
    assert.equal(words(lines).length,words(context).length,url)
    for(const arg of words(context)) add([v,kind,arg].join('/'))
  }
  if(shell){
    assert(url.endsWith('/speaker_body.part'))
    assert.equal(shell,'25')
    add(v+'/shell')
  }
}
assert.equal(paths.size,201)
assert.equal(blobs.size,197)
assert.deepEqual(count,{
  2:169,3:32,'2/spline/along:':12,'2/spline/path':6,'3/spline/path':2,
  '2/offset/polygon':4,'3/shell':1,'2/slab/rect':77,'2/slab/polygon':17,
  '2/slab/path':4,'2/slab/circle':4,'2/slab/ellipse':4
})
