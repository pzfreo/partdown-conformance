// Read the pinned public archive in memory. Emit metadata and line numbers only.
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'

const pin='1680499a74a0f3d9a84accbea276dfbf6c3bb1aa'
const base='https://github.com/mkim1/maker-hardware-mounts/blob/'+pin+'/'
const previous=new Map(readFileSync(new URL('../mounts.csv',import.meta.url),'utf8')
  .trim().split('\n').slice(1).map(row=>row.split(',')).map(r=>[r[0],r[3]]))
const listing=readFileSync(3,"utf8").trimEnd().split('\n')
assert(!listing.some(l=>/\.(step|stp)$/i.test(l)))
const entries=listing.filter(l=>l.endsWith('.txt'))
assert.equal(entries.length,374)
const data=readFileSync(0)
let position=0
const counts={}, callers=new Set(), seen=new Set()
console.log('source,git_blob,previous_sample,v3_headers,polygon_offsets,extrusion_drafts,depth_cuts,loft_cuts')
for(const entry of entries){
  const [mode,,size,,,name]=entry.split(/\s+/)
  assert(mode.startsWith('-'))
  assert(name.endsWith('.txt')&&name.includes('/parts/'))
  const url=base+name.slice(name.indexOf('/')+1)
  const bytes=data.subarray(position,position+=Number(size))
  assert.equal(bytes.length,Number(size))
  const hash=createHash('sha1').update('blob '+size+'\0').update(bytes).digest('hex')
  if(previous.has(url)) assert.equal(hash,previous.get(url))
  const sample=previous.delete(url)?1:0
  assert(!seen.has(url))
  seen.add(url)
  const hits={v3:[],offset:[],draft:[],depth:[],loft:[]}
  let code=false
  const lines=bytes.toString().split('\n')
  for(const [i,raw] of lines.entries()){
    if(raw.startsWith('=== ')){
      code=raw.endsWith('.part.txt ===')
      if(code) assert.equal(lines[i+1],'partdown 3')
      continue
    }
    if(!code)continue
    const line=raw.replace(/"(?:[^"\\]|\\.)*"/g,'').replace(/\/\/.*/,'')
    if(/^partdown\b/.test(line)){
      assert.equal(line,'partdown 3')
      hits.v3.push(i+1)
    }
    for(const [,fn] of line.matchAll(/\b([A-Za-z_]\w*)\s*\(/g)){
      callers.add(fn)
      if(fn==='offset'){
        assert(/\boffset\(polygon\(/.test(line))
        hits.offset.push(i+1)
      }
      if(fn==='cut'){
        if(/\bcut\(loft: \[rib_foot, rib_top\]\)/.test(line)) hits.loft.push(i+1)
        else{
          assert(/\bcut\(\w+, depth: [\d.]+ mm\)/.test(line))
          hits.depth.push(i+1)
        }
      }
    }
    if(/\bdraft\s*:/.test(line)){
      assert(/\bextrude\(.*draft:/.test(line))
      hits.draft.push(i+1)
    }
  }
  assert(hits.v3.length>0,url)
  for(const [type,rows] of Object.entries(hits)) counts[type]=(counts[type]||0)+rows.length
  console.log([url,hash,sample,hits.v3.length,...Object.values(hits).slice(1).map(v=>v.join(' '))].join(','))
}
assert.equal(position,data.length)
assert.equal(previous.size,0)
assert.deepEqual(counts,{v3:1226,offset:196,draft:118,depth:703,loft:59})
console.error([...callers].sort())
