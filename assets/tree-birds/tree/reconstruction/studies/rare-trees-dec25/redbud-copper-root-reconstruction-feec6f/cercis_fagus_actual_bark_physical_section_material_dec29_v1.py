"""Species-specific protective bark detail conditioned on measured actual wood
cross-section, not a world-space noise material of equal amplitude on fine
twigs and the trunk. Existing original shape, age clocks, bark color and
actor positions remain immutable; this is an optional material-only layer.
A Redbud fine twig must not receive large mature trunk plates simply because
its time clock matured. Smooth Beech keeps age color but much lower relief.

Distance here is Blender Bump shader distance, not literal displacement.
The numerical limits are artistic source controls, not measured histology.
The consumer must provide actual current-frame section radii from original
physical wood geometry and append seam values from measured parent charts.
No missing-field fallback, no native call here.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
D=Path(__file__).resolve().parent
PINS={'rising-sun-redbud':('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','a09ff08034c62ccfa022ec45d1b985fe483f9eb2aa96afecfd78054c418f2334'),
'copper-beech':('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','94585e800745fd2baf2a07361d44dc8b1a7d68a6e8eef0475aad3045642c032f')}
RADIUS_ATTR='Actual bark physical minimum ring radius in m'
PARAM={'rising-sun-redbud':{'ratio':.035,'max_bump':.0012,'plate_lower':.012,'plate_upper':.042},'copper-beech':{'ratio':.018,'max_bump':.00035}}
def ring_radius(X):
 X=np.asarray(X,float);C=X.mean(1);r=np.linalg.norm(X-C[:,None],axis=2)
 need(np.isfinite(r).all() and np.min(r)>0,'measured actual finite nonzero section')
 return r.min(1),r.mean(1)
def fields(species,r):
 p=PARAM[species];r=np.asarray(r,float);need(np.isfinite(r).all() and (r>0).all(),'actual section material radius present')
 cap=np.minimum(p['ratio']*r,p['max_bump'])
 if species=='rising-sun-redbud':
  t=np.clip((r-p['plate_lower'])/(p['plate_upper']-p['plate_lower']),0,1);plate=t*t*(3-2*t)
 else:plate=np.ones_like(r)
 return cap,plate
def whole_radius_field(X,layout):
 """Use in full original compact layout BEFORE appending seam values.
 Existing welded transitions use the smaller actual adjacent section
 support and smooth interpolation over the original two transition rings.
 No unassigned source vertex, no invented radius."""
 X=np.asarray(X);Y=np.full(len(X),np.nan)
 for owner,(b,n,t) in layout.items():
  ids=np.arange(b,b+n*len(t)).reshape(len(t),n);rt,_=ring_radius(X[ids]);Y[ids]=rt[:,None]
 for owner,s in layout.sockets.items():
  b,n,t=layout[owner];P=np.asarray(s['boundary'],int);m=len(P);u=np.arange(m)*n/m;i=np.floor(u).astype(int);z=u-i;child=(1-z)*Y[b+i]+z*Y[b+(i+1)%n]
  parent=Y[P];need(np.isfinite(parent).all(),'actual shared parent section field')
  # Parent and first ring remain unchanged; exact measured source station
  # scalar interpolation over original material transition columns.
  for w,row in zip((1/3,2/3),s['transitionRings']):Y[np.asarray(row,int)]=(1-w)*parent+w*child
 need(np.isfinite(Y).all() and np.min(Y)>0,'complete measured original section roster')
 return Y.astype('<f4')
def apply_material(material,species,verified_mesh):
 """Native consumer only, after full source geometry/material gate.
 Add physical radius inputs to an existing fresh exact age-aware bark
 material. Never alter original material source or original mesh geometry.
 Reject missing field/zero; caller retains original material unchanged."""
 import bpy
 p=PARAM[species];a=verified_mesh.attributes.get(RADIUS_ATTR)
 need(a is not None and a.domain=='POINT' and a.data_type=='FLOAT' and len(a.data)==len(verified_mesh.vertices),'verified physical radius attribute on actual source')
 vals=np.empty(len(a.data),np.float32);a.data.foreach_get('value',vals);need(np.isfinite(vals).all() and (vals>0).all(),'verified actual per-point material radius')
 m=material.copy();t=m.node_tree
 need(t is not material.node_tree and m.get('physical bark section control') is None,'new distinct material only')
 bumps=[n for n in t.nodes if n.bl_idname=='ShaderNodeBump'];need(bumps and all(not n.inputs['Distance'].is_linked for n in bumps),'literal original bark bump distances unmodified')
 def math(op,a,b,label):
  n=t.nodes.new('ShaderNodeMath');n.operation=op;n.label=label
  for i,v in enumerate((a,b)):
   if isinstance(v,bpy.types.NodeSocket):t.links.new(v,n.inputs[i])
   else:n.inputs[i].default_value=float(v)
  return n.outputs[0]
 att=t.nodes.new('ShaderNodeAttribute');att.attribute_type='GEOMETRY';att.attribute_name=RADIUS_ATTR
 rad=att.outputs['Fac'];cap=math('MINIMUM',math('MULTIPLY',rad,p['ratio'],'Section-relative shallow protective bark'),p['max_bump'],'Species relief ceiling')
 for n in bumps:
  prior=n.inputs['Distance'].default_value;t.links.new(math('MINIMUM',cap,prior,'Preserve authored bark, limit to actual section'),n.inputs['Distance'])
 if species=='rising-sun-redbud':
  old=[n for n in t.nodes if n.label=='Smooth age-conditioned old bark weight'];need(len(old)==1,'exact original age material output')
  src=old[0].outputs[0];outgoing=list(src.links);need(outgoing and all(l.from_socket==src for l in outgoing),'original old bark material factor')
  t0=math('DIVIDE',math('SUBTRACT',rad,p['plate_lower'],'Fine twig cannot form thick trunk plate'),p['plate_upper']-p['plate_lower'],'Physical bark plate transition')
  u=math('MINIMUM',1.,math('MAXIMUM',0.,t0,'Bound section transition'),'Bound section transition')
  w=math('MULTIPLY',math('MULTIPLY',u,u,'Section smooth weight'),math('SUBTRACT',3.,math('MULTIPLY',2.,u,'Section smooth weight'),'Section smooth weight'),'Smooth section plate weight')
  w=math('MULTIPLY',src,w,'Original age times actual support size')
  for link in outgoing:
   dest=link.to_socket;t.links.remove(link);t.links.new(w,dest)
 m['physical bark section control']='Actual minimum cross-section radius, source artwork scale ceilings only; original age clock, material and geometry unchanged'
 return m
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS)
 for x in ('atlas','bundle','young','anatomy','out'):p.add_argument(x,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.atlas,a.bundle,a.young,a.anatomy))==PINS[a.species],'exact actual atlas and original shader source')
 q=json.loads(a.atlas.read_text());y=json.loads(a.young.read_text());records={r['owner']:r for r in y['originalBranchesAndMaterialApertureRows']}
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'literal original geometry arrays')
 ids=d['original_ids'];rows=[]
 for f in (193,282,506):
  fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];P=d[f'raw_{f}'];lookup={int(v):i for i,v in enumerate(fi)}
  for r in q['actualAgeRows'][str(f)]['actualBranchStationGeometry']:
   owner=r['owner'];sch=q['actualOriginalJunctionSchemaByAxis'][owner];cap=sch['actualOriginalBaseCapFaceID'];nR=len(r['actualMaterialStationCenters'])
   if cap is None:
    n=len(records[owner]['originalFirstShaftIDs']);b=records[owner]['originalFirstShaftIDs'][0]
   else:
    if cap not in lookup:continue
    i=lookup[cap];b=min(flat[off[i]:off[i+1]]);n=6;need(len(flat[off[i]:off[i+1]])==n,'actual original six-sided daughter cap')
   J=np.arange(b,b+n*nR).reshape(nR,n);L=np.searchsorted(ids,J);need(np.array_equal(ids[L],J),'literal source ring IDs')
   X=P[L];R,M=ring_radius(X);need(np.max(np.abs(M-np.array(r['actualMaterialStationRadii'])))<1e-9,'actual measured original ring mean radius exact')
   C,W=fields(a.species,R);need((C<=R*PARAM[a.species]['ratio']+1e-15).all() and (C<=PARAM[a.species]['max_bump']).all(),'actual physical section bump distance cap')
   rows.append({'actualFrame':f,'actualOwner':owner,'actualOriginalRingIDs':J.tolist(),'actualOriginalRingXYZSHA256':F(X,'<f4'),'actualOriginalAxisBirth':sch['actualOriginalAxisBirth'],'actualMinimumSourceSectionRadiusM':R.tolist(),'actualOriginalMeanRadiusM':M.tolist(),'actualMaximumShaderBumpDistanceM':C.tolist(),'actualMaturePlateSectionWeight':W.tolist(),'actualGeometryAndActorsUnmodified':True})
 for r in rows:
  if r['actualFrame']!=282:continue
  s=next(x for x in rows if x['actualFrame']==506 and x['actualOwner']==r['actualOwner']);need(all(r[k]==s[k] for k in ('actualOriginalRingIDs','actualOriginalRingXYZSHA256','actualMinimumSourceSectionRadiusM','actualMaximumShaderBumpDistanceM','actualMaturePlateSectionWeight')),'actual mature source seasonal physical bark material scale unchanged')
 out={'kind':'Actual physical section radius-aware bark shader controls on original material branch stations. Distinct natural Redbud twig vs scaly trunk, smooth Copper Beech, no geometry edits. Native material modifier only after full source attribute verified. Not physical displacement/histological measurement or native optics.','species':a.species,'pins':PINS[a.species],'artisticSourceControl':PARAM[a.species],'actualRows':rows,'actualOriginalBirthAndActorClocksUnchanged':True,'priorPhysicalHoldsUnchanged':True,'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),len(rows),sum(len(x['actualOriginalRingIDs']) for x in rows))
if __name__=='__main__':main()
