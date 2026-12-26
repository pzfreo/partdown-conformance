// Check the independent controls encode exactly the stated parabola to roundoff.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
for (const family of ['rim','corner','bevel']) {
  for(const variant of ['whole','split','deep']){
    const name=family+'-'+variant
    const src=readFileSync(new URL(name+'.part',import.meta.url),'utf8')
    const h=variant==='deep'?1:0.125
    const spans=[...src.matchAll(/spline\((\[\[.*?\]\])\)/g)]
    assert(src.includes('path([8,-4],'))
    assert.equal(spans.length,variant==='whole'?1:2)
    let start=[8,-4]
    for(const [i,[,points]] of spans.entries()){
      const path=[start,...JSON.parse(points)]
      assert.equal(path.length,4)
      for(const [x,y] of path) assert(Math.abs(x-10+y*y/8)<2e-15)
      const steps=path.slice(1).map(([x,y],j)=>{
        const [u,v]=path[j]
        assert(y>v)
        return Math.sqrt(Math.hypot(x-u,y-v))/(y-v)
      })
      assert(Math.max(...steps)-Math.min(...steps)<1e-13)
      start=path.at(-1)
      assert.equal(start[1],i===spans.length-1?h:0)
    }
    const [r]=start
    const witness=family==='corner'?[r,h,3]:[r,0,h]
    assert(src.includes('edges(near: '+JSON.stringify(witness)+'), 0.5)'))
    console.log(name,spans.length,h)
  }
}
