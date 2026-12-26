import assert from 'node:assert/strict'
const pi=Math.PI
// Simpson integration of the rational quadratic and its derivative.
function conic({a,apex,b,w},turned,n){
  let sum=0,side=0
  for(let i=0;i<=n;i++){
    const t=i/n,u=1-t,D=u*u+2*w*u*t+t*t,dD=2*(t-u)*(1-w)
    function axis(j){
      const x=(u*u*a[j]+2*w*u*t*apex[j]+t*t*b[j])/D
      const dx=(2*(-u*a[j]+w*(u-t)*apex[j]+t*b[j])-x*dD)/D
      return [x,dx]
    }
    const [x,dx]=axis(0),[y,dy]=axis(1)
    const factor=(i===0||i===n?1:i%2?4:2)/(3*n)
    sum+=factor*(turned?pi*x*x*dy:(x*dy-y*dx)/2)
    side+=factor*Math.hypot(dx,dy)*(turned?2*pi*x:1)
  }
  return [sum,side]
}

export function mass(a){
  const {radius:r,height:h,major:R,minor:t}=a
  switch(a.kind){
    case 'box':{
      const [x,y,z]=a.size
      return [x*y*z,2*(x*y+x*z+y*z)]
    }
    case 'cone':{
      const {bottom:b,top:c}=a
      return [pi*h*(b*b+b*c+c*c)/3,pi*(b*b+c*c+(b+c)*Math.hypot(h,b-c))]
    }
    case 'sphere':return [4*pi*r**3/3,4*pi*r*r]
    case 'torus':return [2*pi*pi*R*t*t,4*pi*pi*R*t]
    case 'cylinder':return [pi*r*r*h,2*pi*r*(r+h)]
    case 'extrude':
    case 'revolve':break
    default:assert.fail(a.kind)
  }
  let sum=0,side=0
  const turned=a.kind==='revolve'
  if(turned)assert.equal(a.angle,2*pi)
  for(const seg of a.profile.flat()){
    if(seg.conic){
      const [v,s]=conic(seg.conic,turned,4096)
      const [v0,s0]=conic(seg.conic,turned,2048)
      assert(Math.abs(v-v0)<1e-9 && Math.abs(s-s0)<1e-9)
      sum+=v
      side+=turned?s:s*h
      continue
    }
    if(seg.arc){
      const {center:[c,d],radius:r,start:u,sweep:q}=seg.arc
      const v=u+q, ds=Math.sin(v)-Math.sin(u)
      if(turned){
        // Integrate x² dy on a circular meridian and x ds for its area.
        const c2=q/2+(Math.sin(2*v)-Math.sin(2*u))/4
        const c3=ds-(Math.sin(v)**3-Math.sin(u)**3)/3
        sum+=pi*r*(c*c*ds+2*c*r*c2+r*r*c3)
        side+=2*pi*r*Math.abs(c*q+r*ds)
      }else{
        sum+=r*(r*q+c*ds+d*(Math.cos(u)-Math.cos(v)))/2
        side+=r*Math.abs(q)*h
      }
      continue
    }
    const [[x,y],[u,v]]=seg.line
    const length=Math.hypot(u-x,v-y)
    if(turned){
      assert(x>=0 && u>=0)
      sum+=pi*(v-y)*(x*x+x*u+u*u)/3
      side+=pi*(x+u)*length
    }else{
      sum+=(x*v-u*y)/2
      side+=h*length
    }
  }
  assert(sum>0)
  return turned?[sum,side]:[sum*h,side+2*sum]
}
