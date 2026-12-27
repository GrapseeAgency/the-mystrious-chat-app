#!/usr/bin/env python3
"""Independent official bundled NumPy source recovery audit for the new
physical bark relief (not a native Blender invocation). Recompute all
35 exact shape key hashes and measured mature material coordinates."""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','wood-csv','proof','out','grass-cache','grass-out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--proof-sha',required=True);a=p.parse_args()
 need(not a.out.exists() and not a.grass_out.exists() and H(a.proof)==a.proof_sha and np.__version__=='1.24.3','actual exact passed source and official bundled NumPy')
 q=json.loads(a.proof.read_text());need(q['actualGeometryAllAffectedRestWindAndGradeClear'] and q['actualAllOriginalActorSeatCheckClear'] and q['maturePhysicalReliefStartsAtSourceFrame']==250 and q['actualCollarFairnessStartsAtSourceFrame']==210 and q['earlyJuvenileSkinPreserved'] and not q['held'] and not q['nativeStarted'],'actual complete new physical source proof')
 from build_root_clear_near_groundcover_source_v3 import model,occupancy
 from redbud_physical_bark_relief_source_v10_collar_candidate import PhysicalRelief,interp
 old,faces,terrain,grade,source,cell,radius,maxh,wind=model(types.SimpleNamespace(root=a.root,species='rising-sun-redbud',raw=a.raw,wood_csv=a.wood_csv))
 need(H(source)==q['actualSourceParentProofSHA256'],'actual proven V3 parent geometry')
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1'))
 import cambial_wood as cw
 from bark_axis_texture import bark_axis_coordinates
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);shape=PhysicalRelief(tree,L,org,old,cw);exp={v['frame']:v for v in q['newShapeKeyHashes']}
 allchanged=set();records=[];mature=None;new={}
 for f,x in old.items():
  y,_=shape.apply(x,f);r=exp[f];ii=np.flatnonzero(np.any(x!=y,axis=1));allchanged.update(map(int,ii));need(F(x)==r['old'] and F(y)==r['new'] and len(ii)==r['actualChangedRows'],'actual original/new geometry exact under bundled NumPy f'+str(f))
  records.append({'frame':f,'old':F(x),'new':F(y),'actualChangedRows':len(ii)})
  new[f]=y
  if f==282:mature=y
 need(len(allchanged)==q['actualUniqueChangedVertices'],'complete changed wood scope exact')
 attr,w=bark_axis_coordinates(tree,L,mature);need(attr.shape==mature.shape and np.isfinite(attr).all() and len(w)==len(L.sockets),'actual complete mature measured material coordinates')
 # Relative shape interpolation begins at the preceding original key,
 # before the first nonzero authored relief key. Supplement the main
 # half-date actor audit at those boundary dates and exact fractional
 # birth/release events of every real affected owner.
 from primary_attachment_material import material_seat
 actor=[(g,i,r) for g,rows in org.items() for i,r in enumerate(rows) if r['owner'] in shape.axes and min(r['drop'],r['end'])>=152.]
 witnesses=[];max_delta=0.;max_rot=0.;min_margin=float('inf')
 for g,i,r in actor:
  last=min(float(r['drop']),float(r['end']));times={f for f in (152.,152.5,153.,153.5,154.,205.,205.5,209.5,210.,210.5,215.5,216.,248.,248.5,249.,249.5,250.) if r['birth']<=f<=last}
  for f in (float(r['birth']),last):
   if 152.<=f<=282.:times.add(f)
  for f in sorted(times):
   x=interp(old,f);y=interp(new,f);o,v,R,info=material_seat(x,y,tree,L,r,f);delta=float(np.linalg.norm(v-o));rot=float(np.max(np.abs(R-np.eye(3))));margin=info.get('actualPhysicalNewRingInsideRadialMarginM')
   need(delta<=2e-7 and rot<=1e-5 and (margin is None or margin>0.),'actual original fractional/boundary actor material seat '+str((g,i,f,delta,rot,margin)))
   max_delta=max(max_delta,delta);max_rot=max(max_rot,rot)
   if margin is not None:min_margin=min(min_margin,margin)
   witnesses.append({'group':g,'row':i,'frame':f,'seatDeltaM':delta,'rotationComponentDelta':rot,'insideMarginM':margin})
 # Re-measure physical projected outward excess at every actual source
 # collar using identical shared boundary and original child shaft.
 measured={};oldm=old[282]
 for (k,j),(ids,pat,rad) in shape.transition.items():
  sock=L.sockets[k];boundary=oldm[np.asarray(sock['boundary'],int)].astype(float);ch,nc,_=L[k];shaft=oldm[ch:ch+nc].astype(float);u=np.arange(len(boundary))*nc/len(boundary);ii=np.floor(u).astype(int);w=(u-ii)[:,None];end=shaft[ii]*(1-w)+shaft[(ii+1)%nc]*w;frac=(j+1)/3.;chord=(1-frac)*boundary+frac*end
  def stats(v):
   d=v-v.mean(0);normal=d/np.maximum(np.linalg.norm(d,axis=1)[:,None],1e-15);r=np.sum((v-chord)*normal,axis=1);return {'positiveResidualMeanM':float(np.mean(np.maximum(r,0.))),'positiveResidualMaxM':float(np.max(r))}
  measured[str((k,j))]={'old':stats(oldm[ids].astype(float)),'new':stats(mature[ids].astype(float))}
  need(np.array_equal(oldm[np.asarray(sock['boundary'],int)],mature[np.asarray(sock['boundary'],int)]) and np.array_equal(oldm[ch:ch+nc],mature[ch:ch+nc]),'original actual shared branch aperture and shaft exact')
 need(measured["('arm/02', 1)"]['new']['positiveResidualMaxM'] < measured["('arm/02', 1)"]['old']['positiveResidualMaxM'],'actual specific measured excessive outward arm02 shoulder correction')
 out={'kind':'Independent official bundled NumPy physical bark source parity and mature axial field, no native Blender execution','actualPhysicalReliefSourceProofSHA256':H(a.proof),'actualParentSourceProofSHA256':H(source),'actualAllOriginal35KeyHashesExact':True,'actualSourceKeyRecords':records,'actualUniqueChangedVertices':len(allchanged),'actualMatureGeometrySHA256':F(mature),'actualMatureAxialFieldSHA256':F(attr),'actualCollarMeasuredOutwardShoulderCorrection':measured,'actualFirstNonzeroCollarSourceKeyFrame':216,'actualOriginalLinearInterpolationStartBoundFrame':205,'actualAdditionalBoundaryAndFractionalOriginalActorWitnesses':len(witnesses),'actualAdditionalMaximumSeatErrorM':max_delta,'actualAdditionalMaximumRotationComponentError':max_rot,'actualAdditionalMinimumMaterialInsideMarginM':min_margin if witnesses and np.isfinite(min_margin) else None,'actualAdditionalWitnesses':witnesses,'actualWoodPoints':len(attr),'actualSharedSocketCoordinateWitnesses':len(w),'numpy':np.__version__,'nativeStarted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_PHYSICAL_RELIEF_OFFICIAL_NUMPY_FIELD',H(a.out),flush=True)
 grass=a.grass_cache/'ROOT-CLEAR-GROUNDCOVER-SOURCE.json';need(H(grass)=='bb60d7dcfd7e3d33dd7c016447f1652e7d4a63e5ef8f9f79e732ad5351e35fa1','exact earlier independent root-clear Redbud grass proof')
 g=json.loads(grass.read_text());need(g['actual_all_blade_footprints_clear'] and g['actual_real_blades']==5200 and F(old[282])==g['actual_source_mature_wood_sha256'] and F(terrain)==g['actual_terrain_sha256'],'actual earlier same root/grade/grass source')
 for name,row in g['cache_files'].items():
  pp=a.grass_cache/name;need(pp.is_file() and not pp.is_symlink() and H(pp)==row['sha256'] and pp.stat().st_size==row['bytes'],'actual original numeric grass cache')
 blocked,extent,intervals,highest=occupancy(new,faces,terrain,cell,radius,maxh,wind);v=np.load(a.grass_cache/'blade-vertices.npy',allow_pickle=False);need(v.shape==(5200,7,3),'actual original grass blade roster');fail=[]
 for i,x in enumerate(v):
  lo=np.floor((x[:,:2].min(0)+extent)/cell).astype(int);hi=np.floor((x[:,:2].max(0)+extent)/cell).astype(int)
  if not(np.all(lo>=0) and np.all(hi<blocked.shape[0]) and not blocked[lo[0]:hi[0]+1,lo[1]:hi[1]+1].any()):fail.append(i)
 g0={'kind':'Actual source V10 Redbud measured specific shoulder reduction and retained bark grass compatibility independent official numeric replay; no native/optics','physical_relief_source_proof_sha256':H(a.proof),'original_grass_source_proof_sha256':H(grass),'actual_new_mature_wood_sha256':F(new[282]),'actual_old_terrain_sha256':F(terrain),'original_grass_blade_rows':len(v),'actual_original_grass_mesh_source_sha256':g['cache_files']['blade-vertices.npy']['sha256'],'actual_new_source_interval_witnesses':intervals,'actual_candidate_grass_blade_clearance_all_exact':not fail,'actual_new_intersecting_conservative_footprint_rows':fail,'nativeStarted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.grass_out.write_text(json.dumps(g0,sort_keys=True,indent=2)+'\n');print('REDBUD_V10_GRASS_COMPAT',H(a.grass_out),not fail,flush=True)
if __name__=='__main__':main()
