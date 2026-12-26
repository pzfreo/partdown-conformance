// Measurements from Youngermaster's two CC BY 4.0 designs. See README for
// sources and changes. These projected coordinates are in millimetres.
export function wing(H){
 const half=[[66,6],[56,13],[47,23],[39.5,36]]
 if(H===220)half.push([33.5,56],[30,80])
 return [...half,[H===120?32:28,H/2],...half.reverse().map(([r,z])=>[r,H-z])]
}
