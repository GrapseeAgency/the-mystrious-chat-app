"""Exact Cam f188 axis123, still 89.6104% grown. Correct genuine proximal
free-ring section from full actual parent material annulus axial support,
preserve original path, ring radii, all distal geometry and 18 donor
identities. No change to actual current tip or original clocks."""
import json,hashlib,numpy as np
from pathlib import Path
from plant_graph import graph,ArcPath
from floral_ap3_camellia_parent100_crown_source_v2_dec29 import source as previous
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent
def unit(x):return np.asarray(x)/np.linalg.norm(x)
def source():
 C,H,V,F,G,R,host,old,new,mounts,meta=previous();p=json.load(open(D/'floral-ap3-camellia-parent100-crown-v2-f188-dec29-proof.json'));assert phash(V)==p['new_world']and fhash(F)==p['new_faces'];diag=D/'floral-ap3-camellia-parent100-contact-roles-dec29-proof.json';assert hashlib.sha256(diag.read_bytes()).hexdigest()=='9094f6c0f74eef4e30362fbba86df5996a33e25c4b8d01efd5c26b6b1734bb55';q=json.load(open(diag));assert all(x['second_face_role'][0]==123 for d in q['checks']for x in d['actual_proof_sample_roles'])
 cfg,axes,_=graph('camellia-japonica');vs=len(C);fs=0;target=None
 for m in meta:
  aid=m['original_axis'];a=axes[aid];path=ArcPath(a.points,a.radii);distance=max(x[0]for x in m['actual_ray_exits_m']);_,_,r=path.at(distance/path.length);u0=(distance+1.5*r*m['actual_depth'])/path.length;front=m['actual_current_growth_front'];arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(a.points),axis=0),axis=1))];uu=[u0]+[float(x/path.length)for x in arc if u0<x/path.length<front-1e-10]+[front];n=len(uu);ann=m['actual_exact_boundary_edges']
  if aid==123:target=(path,uu,vs,fs,ann,m)
  fs+=ann+16+16*(n-1)+16;vs+=16+16*n+1
 assert fs==len(G)and vs==len(V)and target
 path,uu,vs,fs,ann,m=target;assert uu[-1]==.8961040000000001;P0=np.asarray(path.at(uu[0])[0]);T=unit(path.at(uu[0])[1]);rings=V[vs+16:vs+16+16*len(uu)].reshape((-1,16,3));assert np.linalg.norm(rings[0].mean(0)-P0)<1e-12
 # Native material annulus finite support. A real branch begins outward
 # of the actual cambial surface, not a synthetic epsilon collar.
 annids=sorted({i for f in G[fs:fs+ann]for i in f});boundary=V[annids];plane=float(max((boundary-P0)@T));margin=min(.000035,m['actual_developmental_neck_radius_m']*.05)
 old_planes=[float(min((r-P0)@T))for r in rings];print('axial support',plane,'old free rings',old_planes[:5], 'stations',uu[:5],flush=True)
 # Independent measured required translation along original source arc.
 # Use original ring cross-sections fixed; keep earliest already-clear
 # downstream ring immutable, and redistribute only preceding axis span
 # monotonically. No shrink, moved donor or synthetic terminal.
 anchor=next(k for k,x in enumerate(old_planes[1:],1)if x>=plane+margin)
 assert anchor>0 and anchor<len(uu)-1
 def minproj(k,s):return float(min((rings[k]+np.asarray(path.at(s)[0])-np.asarray(path.at(uu[k])[0])-P0)@T))
 target_s=[];last=uu[0]
 for k in range(anchor):
  lo=uu[k];hi=uu[anchor]-(anchor-k)*1e-7;assert minproj(k,hi)>=plane+margin,('no physically supported proximal arc interval',k,plane,margin,minproj(k,hi))
  for _ in range(60):
   u=(lo+hi)/2
   if minproj(k,u)<plane+margin:lo=u
   else:hi=u
  target_s.append(hi)
 # Monotone physical sections, preserve original relative spacing on the
 # interval whenever later sections need the same support.
 first=max(target_s[0],uu[0]);newu=[first+(uu[anchor]-first)*(uu[k]-uu[0])/(uu[anchor]-uu[0])for k in range(anchor)]
 assert all(newu[k]>=target_s[k]-1e-12 for k in range(anchor)),('actual required collar shape exceeds monotone arc',target_s,newu)
 Z=V.copy();changed=set();rows=[]
 for k,u in enumerate(newu):
  ids=list(range(vs+16+k*16,vs+16+(k+1)*16));delta=np.asarray(path.at(u)[0])-np.asarray(path.at(uu[k])[0]);Z[ids]=V[ids]+delta;changed.update(ids);assert np.max(np.abs(np.linalg.norm(Z[ids]-Z[ids].mean(0),axis=1)-np.linalg.norm(V[ids]-V[ids].mean(0),axis=1)))<1e-12;rows.append(dict(original_ring=k,original_station=uu[k],physical_clearance_station=u,actual_translation_m=delta.tolist(),new_plane_min_m=minproj(k,u)))
 assert all(np.array_equal(Z[i],V[i])for i in range(len(V))if i not in changed)
 detail=dict(actual_axis=123,actual_clock=m['original_clock'],actual_current_growth_front=uu[-1],actual_material_rim_exact=True,actual_annulus_exact=True,actual_first_unchanged_ring=anchor,actual_original_tip_exact=True,actual_original_cross_section_exact=True,actual_support_plane_m=plane,actual_required_margin_m=margin,actual_rows=rows,actual_changed_patch_faces=[i for i,f in enumerate(G)if changed.intersection(f)])
 return C,H,V,Z,F,G,R,host,old,new,mounts,meta,detail
