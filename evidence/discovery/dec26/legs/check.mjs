import {wing} from "./sites.mjs"
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const sub=(a,b)=>a.map((x,i)=>x-b[i])
const norm=p=>Math.hypot(...p)
const [short,tall]=process.argv.slice(2)
for(const [path,H,ids,hash] of [
 [short,120,[554,569],'0464ab84ad19a542f6007f2758f3319f23fd3e0788e28a7536f3c10b393beb71'],
 [tall,220,[602,617],'d1b67e8f9c7a7bcb4fd4edb47c7648077cb4c86ff9e5faa88ae61cac0ddce379']
]){
 const data=readFileSync(path)
 assert.equal(createHash('sha256').update(data).digest('hex'),hash)
 const rows=new Map([...data.toString().matchAll(/^#(\d+)=(.*);/gm)].map(m=>[+m[1],m[2]]))
 const sites=wing(H)
 for(const id of ids){
  const [,refs,mults,params]=rows.get(id).match(/^B_SPLINE_CURVE_WITH_KNOTS\('',3,\((.*?)\),.UNSPECIFIED.,.F.,.F.,\((.*?)\),\((.*?)\),/)
  const poles=refs.split(',').map(ref=>rows.get(+ref.slice(1)).match(/^CARTESIAN_POINT\('',\((.*?)\)\)$/)[1].split(',').map(Number))
  let knots=params.split(',').map(Number)
  if(poles[0][2]>H/2){
   poles.reverse()
   const end=knots.at(-1)
   knots=knots.reverse().map(t=>end-t)
  }
  assert.equal(knots.length,sites.length)
  assert.deepEqual(mults.split(',').map(Number),knots.map((_,i)=>i===0||i===knots.length-1?4:3))
  assert.equal(poles.length,3*sites.length-2)
  const spans=[]
  let integral=66*H
  for(const [i,[r,z]] of sites.entries()){
   const p=poles[3*i]
   assert(norm(sub(p,id===ids[0]?[r,0,z]:[0,r,z]))<1e-10,JSON.stringify(p))
   if(!i)continue
   const h=knots[i]-knots[i-1]
   const step=Math.sqrt(norm(sub(sites[i],sites[i-1]))/norm(sub(sites[1],sites[0])))
   assert(Math.abs(h-step)<1e-11)
   let values=poles.slice(3*i-3,3*i+1)
   const xy=values.map(p=>[p[0]+p[1],p[2]])
   const coeff=[[1,0,0,0],[-3,3,0,0],[3,-6,3,0],[-1,3,-3,1]].map(row=>
     [0,1].map(d=>row.reduce((s,w,j)=>s+w*xy[j][d],0)))
   for(const [k,[x,y]] of coeff.entries())for(const [j,[u,v]] of coeff.entries())
    if(j)integral+=(x*v-y*u)*j/(k+j)
   const derivatives=[]
   for(let k=3;k>0;k--){
    values=values.slice(1).map((p,j)=>sub(p,values[j]).map(v=>k*v/h))
    derivatives.push([values[0],values.at(-1)])
   }
   spans.push(derivatives)
  }
  console.log(id,"published curve with diagnostic closures and depth",integral)
  for(let k=0;k<3;k++){
   const jumps=spans.slice(1).map((v,i)=>norm(sub(v[k][0],spans[i][k][1])))
   assert(jumps.every((x,j)=>k<2||j===0||j===jumps.length-1?x<4e-13:x>2.7))
   console.log(id,k+1,jumps.map(x=>x.toExponential(2)).join(' '))
  }
 }
}
