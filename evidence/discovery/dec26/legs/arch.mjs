import {wing} from "./sites.mjs"
// Solve for the station second derivatives and integrate the cubic exactly
// in polynomial form. Include the vertical lead-in and horizontal return to x=0.
import assert from 'node:assert/strict'
const arch=[[24,3],[22,6],[17,7],[14,9],[11,10],[8,8],[5,7],[1,6],[0,4]]
function volume(sites,power,natural){
 const n=sites.length
 const h=sites.slice(1).map(([x,y],i)=>Math.hypot(x-sites[i][0],y-sites[i][1])**power)
 const matrix=sites.map((p,i)=>{
  const row=Array(n+2).fill(0)
  if(i===0||i===n-1){
   if(natural)row[i]=1
   else {
    const j=i===0?0:n-3
    row.splice(j,3,h[j+1],-h[j]-h[j+1],h[j])
   }
  }else{
   const a=h[i-1],b=h[i]
   row.splice(i-1,3,a,2*(a+b),b)
   for(let k=0;k<2;k++)row[n+k]=6*((sites[i+1][k]-p[k])/b-(p[k]-sites[i-1][k])/a)
  }
  return row
 })
 for(let i=0;i<n;i++){
  const pivot=matrix[i][i]
  assert(Math.abs(pivot)>1e-8)
  matrix[i]=matrix[i].map(v=>v/pivot)
  for(let j=0;j<n;j++)if(j!==i){
   const f=matrix[j][i]
   matrix[j]=matrix[j].map((v,k)=>v-f*matrix[i][k])
  }
 }
 let integral=sites[0][0]*sites[0][1]
 for(const [i,d] of h.entries()){
  const [x,y]=[0,1].map(k=>{
   const a=matrix[i][n+k],b=matrix[i+1][n+k],p=sites[i][k]
   return [p,sites[i+1][k]-p-d*d*(2*a+b)/6,d*d*a/2,d*d*(b-a)/6]
  })
  for(let m=0;m<4;m++)for(let j=1;j<4;j++)
   integral+=(x[m]*y[j]-y[m]*x[j])*j/(m+j)
 }
 return integral // area = integral/2, height = 2
}
for(const sites of [arch,wing(120),wing(220)]){
 const [x,y]=sites.at(-1)
 for(const end of [false,true])for(const power of [0,0.5,1])
   console.log(sites[0][0]===24?'arch':y+6,end?'natural':'not-a-knot',power,volume(sites,power,end)+x*y)
}
