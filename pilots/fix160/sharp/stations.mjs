// A four-station segment is a polynomial in x when the centripetal
// interpolation intervals are proportional to the x increments.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
for(const name of ['bevel-new','pocket-new','boss-new','one']){
  const text=readFileSync(new URL(name+'.part',import.meta.url),'utf8')
  const spans=[...text.matchAll(/spline\((\[\[.*?\]\])\)/g)]
  assert.equal(spans.length,name==='one'?2:6)
  assert(text.includes('path([5,0],'))
  let start=[5,0]
  for(const [i,m] of spans.entries()){
    const points=[start,...JSON.parse(m[1])]
    const sign=i<3?1:-1
    for(const [x,y] of points){
      const extra=name==='one'?0:.0015625-.1*Math.max(0,Math.abs(x)-4.75)**3
      assert(Math.abs(y-sign*(2.5-x*x/10+extra))<1e-14)
    }
    const steps=points.slice(1).map(([x,y],j)=>{
      const [a,b]=points[j]
      assert(sign*(a-x)>0)
      return Math.sqrt(Math.hypot(x-a,y-b))/Math.abs(x-a)
    })
    assert(Math.max(...steps)-Math.min(...steps)<1e-12)
    start=points.at(-1)
    if(name!=='one')assert.equal(start[0],[4.75,-4.75,-5,-4.75,4.75,5][i])
  }
}
