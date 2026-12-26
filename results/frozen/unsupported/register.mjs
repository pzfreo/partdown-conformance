// Produce one current disposition per frozen unsupported ID. Never infer
// success from a source, a stock measurement or a reduced diagnostic.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'

const root = new URL('../../../',import.meta.url)
function rows(path){
  const lines=readFileSync(new URL(path,root),'utf8').trim().split('\n').slice(1)
  return new Map(lines.map(line=>line.split(',')).map(([id,...fields])=>[id,fields]))
}
const slabs=rows('evidence/discovery/dec26/slabs/sites.csv')
const profiles=rows('evidence/profile-audit/sections.csv')
const invalid=rows('evidence/discovery/dec26/arcs/inputs.csv')
const sweeps=rows('evidence/discovery/dec26/sweeps/paths.csv')
const drafts=rows('pilots/v3/draft-closure/inputs.csv')
const separated=new Set(readFileSync(new URL('pilots/fix167/selected.ids',root),'utf8').trim().split('\n'))

const needs={
  offset:'Whole-solid distance offset including edges and vertices',
  offset_faces:'Offset selected faces and retrim neighbours with supplied inputs',
  delete_faces:'Heal the gap after deleting selected faces',
  move_faces:'Apply the matrix to selected faces and retrim neighbours',
  thicken:'Return only the signed layer of selected faces',
  affine:'Apply the affine matrix to existing stock',
  transform:'Pass the original similarity-limit matrix including scale',
  sew:'Sew the supplied loose faces with the requested tolerance',
  chamfer_two:'Two unequal setbacks with the specified side assignment',
  chamfer_distances:'Simultaneous per-chain chamfer distances',
  fillet_radii:'Simultaneous per-chain fillet radii',
  fillet_variable:'Preserve the supplied radius law along the chain',
  fillet_conic:'Setback and shoulder fraction for the conic section',
  fillet_g2:'Curvature-continuous blend',
  fillet_faces:'Blend the selected faces across the intervening strip',
  fillet_setback:'Setbacks where three selected runs meet',
  fillet_setback_g2:'Curvature-continuous setback junction',
  full_round:'Full round across the middle face',
}
function missing(id,gap,original){
  const op=/^no direct (\w+) (?:constructor|mapping)$/.exec(gap)?.[1]
  if(original.matrix){
    const info=JSON.parse(readFileSync(new URL('suite/cases/'+id+'/index.json',root)))
    assert.deepEqual(info.requested_matrix,original.matrix,id)
    assert.deepEqual(Object.keys(info.programs_and_springcraft_alternatives),['base.part'],id)
    assert.equal(info.unsupported,gap,id)
  }
  if(Object.hasOwn(needs,op))return needs[op]
  if(['sphere','box','torus','cone'].includes(op))return 'Direct '+op+' constructor for the original parameters'
  if(op==='draft')return 'Draft existing side walls '+drafts.get(id)[1]+' by witness (v3 cap controls only)'
  if(op==='slab')return 'Independent floor and '+slabs.get(id)[4].replaceAll('_',' ')+' slab top from supplied knots and heights'
  if(op==='sweep_path')return 'Exact controlled cubic spine carrying '+sweeps.get(id)[2]+' with twist '+sweeps.get(id)[3]+' rad'
  switch(gap){
    case 'sweep needs separate bend radii': return 'Two different bend radii in one sweep'
    case 'STEP placement requires a proper rigid motion': {
      const [[a,b,c],[d,e,f],[g,h,i]]=original.matrix
      const determinant=a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
      if(determinant<0)return 'Reflect and place an existing solid'
      assert(Math.abs(determinant-1)>1e-12,id)
      return 'Scale and place an existing solid'
    }
    case 'rational conic': case 'Gn curve': return 'Preserve section parameters for '+profiles.get(id)[2]
    case 'periodic control spline': return 'Exact periodic quintic control spline'
    case 'arc sweep cannot be preserved': return 'Single arc advancing 450 degrees'
    case 'raw multi-loop constructor input': return 'Preserve raw loops for '+invalid.get(id)[2]
    default: assert.fail(id+' unclassified gap '+gap)
  }
}

// These are issue leads. A reduced reproducer does not prove a common cause.
function diagnostic(id, family, outcome){
  if(outcome==='fail'){
    assert.equal(family,'fillet-turned-spline-rim')
    return 'B15 Quiddity point disagreement (pilots/fix160/points)'
  }
  if(family==='spline-prisms'){
    if(separated.has(id))return 'PartUp #178 overlapping stock with separated walls'
    if(id.endsWith('5047af56fefb81d4'))return 'PartUp #169 rotated cut'
    assert(['a580ac270c1073a3','d990bfc36091e95a','e67cf3971d9561b8'].some(s=>id.endsWith(s)))
    return 'PartUp #174 crossing spline walls'
  }
  if(family==='fillet-spline-walls-at-a-sharp-corner')return 'PartUp #171 pocket tip'
  if(family==='chamfer-spline-walls-at-a-sharp-corner')return 'PartUp #173 boss tip'
  assert(/^(fillet|chamfer)-(turned-spline-rim|spline-against-spline)$/.test(family))
  return 'PartUp #170 smooth join'
}

const verified=new Set(['Projected side offset passes','Required refusal passes','Low-degree prism passes','Four-point follow-up pass',
  'Cubic required refusal passes','Periodic plots pass on 0.2.8'])
export function registerRows({inventory,status,held,drills,shells,frozen}){
  const originals=new Map(frozen.cases.filter(c=>c.outcome==='unsupported').map(c=>[c.id,c]))
  const output=['id,family,request,programs,disposition,follow_up,blocker_or_diagnostic']
  for(const [id,family,request,n,gap] of inventory.values()){
    if(!status.has(id))continue
    const original=originals.get(id)
    assert(originals.delete(id),id)
    const mark=status.get(id)
    let detail=''
    if(held.has(id))detail='Evidence hold'
    else if(drills.has(id))detail='Provisional only until Springcraft review'
    else if(shells.has(id))detail='Partdown 3 moved shell on hold'
    else if(gap)detail=missing(id,gap,original)
    else if(mark==='Corrected plots awaiting judge')detail='Previous pass on different source - no rerun'
    else if(mark==='PartUp #113')detail='Non-manifold contact on STEP export'
    else if(!verified.has(mark)){
      assert(mark.startsWith('Four-point follow-up '),mark)
      detail=diagnostic(id,family,mark.split(' ').at(-1))
    }
    assert.equal(!detail,verified.has(mark),id)
    const disposition=verified.has(mark)?'pass':held.has(id)||shells.has(id)?'hold':drills.has(id)?'provisional':
      gap?'pending evidence':mark==='Corrected plots awaiting judge'?'changed source':'miss'
    const fields=[id,family,request,n,disposition,mark,detail]
    assert(fields.every(s=>!/[,"\n]/.test(s)))
    output.push(fields.join(','))
  }
  assert.equal(originals.size,0)
  assert.equal(output.length,1396)
  return output.join('\n')+'\n'
}
