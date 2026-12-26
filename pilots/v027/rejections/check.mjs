import assert from 'node:assert/strict'
import {verify} from '../verify-refusals.mjs'
verify('pilots/v027/rejections/', ['invalid-acts','invalid-constructions','invalid-points'],41,({a,feature,family},msg)=>{
  if(feature){
    const [w,d,h]=a.size
    if(family==='invalid-points'){
      assert.deepEqual(feature.points,[[w/2,d/2,h]])
      assert.deepEqual(JSON.parse(msg.split('no edge at ')[1]),feature.points[0])
    }else if(feature.act==='shell'){
      assert(feature.size>Math.min(w/2,d/2,h))
    }else{
      assert(feature.size>Math.min(w,d))
    }
  }else{
    const [p,q,r,s]=a.profile[0].map(seg=>seg.line[0])
    if(a.kind==='screw') assert(2*Math.PI*a.rise<r[1]-p[1] && a.angle===4*Math.PI)
    else if(a.kind==='revolve') assert(p[0]<0 && q[0]>0)
    else{
      assert.deepEqual([p,q,r,s],[[0,0],[a.height,0],[0,a.height],[a.height,a.height]])
      const hit=JSON.parse('['+msg.split('near (')[1].slice(0,-1)+']')
      assert.deepEqual(hit,[Number((a.height/2).toFixed(6)),Number((a.height/2).toFixed(6))])
    }
  }
})
