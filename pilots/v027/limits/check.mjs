import assert from 'node:assert/strict'
import {verify} from '../verify-refusals.mjs'
verify('pilots/v027/limits/', [
  'chamfer-elliptic-rim-past-the-curvature',
  'fillet-every-edge-past-the-widest',
  'fillet-rim-past-the-radius'
],9,({a,feature,family})=>{
  const r=feature.size
  if(family.startsWith('chamfer')){
    const [major,minor]=a.profile[0][0].conic.apex
    assert(major>minor && minor>0 && r>minor**2/major)
  }else if(a.kind==='cylinder'){
    assert(r>a.radius)
  }else{
    const [left,right]=a.profile[0]
    if(left.line) assert(2*r>right.arc.radius)
    else{
      assert.equal(left.arc.radius,right.arc.radius)
      const distance=Math.hypot(...left.arc.center.map((x,i)=>x-right.arc.center[i]))
      assert(2*r>2*left.arc.radius-distance)
    }
  }
})
