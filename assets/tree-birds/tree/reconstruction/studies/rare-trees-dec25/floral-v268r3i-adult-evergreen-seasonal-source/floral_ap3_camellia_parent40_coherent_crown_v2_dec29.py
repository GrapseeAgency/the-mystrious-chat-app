"""Actual Cam parent40 held branch41 proximal section correction, measured
true original material annulus face3. All other original branch and donor
source geometry, clocks, radii, distal rings and face indices unchanged.
Move only entire first free circular section along its own original path
by measured material-plane clearance. No shrink, removal, or native."""
import json,hashlib,numpy as np
from pathlib import Path
from plant_graph import graph,ArcPath
from floral_ap3_camellia_parent40_coherent_crown_dec29 import source as previous
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent

def unit(x):return np.asarray(x)/np.linalg.norm(x)
def source():
 C,H,V,F,G,R,host,A,old,new,mounts,meta=previous();p=json.load(open(D/'floral-ap3-camellia-parent40-coherent-crown-f188-dec29-proof.json'));assert phash(V)==p['new_wood']and fhash(F)==p['new_faces'];diag=D/'floral-ap3-camellia-parent40-contact-roles-dec29-proof.json';assert hashlib.sha256(diag.read_bytes()).hexdigest()=='7a0d87916f3c76909679d9b4afdc890ab3af764e29bfac8618fc0eca4e8500aa';q=json.load(open(diag));assert all(x['role_a'][0]==x['role_b'][0]==41 for d in q['checks']for x in d['actual_internal_pairs'])
 _,axes,_=graph('camellia-japonica');fstart=0;vstart=len(C);target=None
 for m in meta:
  a=axes[m['original_axis']];path=ArcPath(a.points,a.radii);distance=max(x[0]for x in m['actual_ray_exits_m']);_,_,r=path.at(distance/path.length);u=(distance+1.5*r*m['actual_depth'])/path.length;arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(a.points),axis=0),axis=1))];uu=[u]+[float(x/path.length)for x in arc if u<x/path.length<=1+1e-10];n=len(uu);ann=m['actual_exact_boundary_edges'];count=ann+16+16*(n-1)+16
  if a.id==41:target=(path,uu,fstart,vstart,m)
  fstart+=count;vstart+=16+16*n+1
 assert fstart==len(G)and vstart==len(V)and target;path,uu,fg,vg,m=target;u=uu[0];v1=uu[1];ring=V[vg+16:vg+32];next_ring=V[vg+32:vg+48];center=ring.mean(0);p0=np.asarray(path.at(u)[0]);assert np.linalg.norm(center-p0)<1e-12
 support=G[fg+3];assert len(support)==3;A0,B0,C0=V[list(support)];normal=unit(np.cross(B0-A0,C0-A0));T=unit(path.at(u)[1]);assert normal@T>0
 def distance(P):return (P-A0)@normal
 old_min=float(min(distance(ring)));next_min=float(min(distance(next_ring)));margin=min(.000035,m['actual_developmental_neck_radius_m']*.05);hi=u+.90*(v1-u)
 def shift(s):return np.asarray(path.at(s)[0])-p0
 def measure(s):return float(min(distance(ring+shift(s))))
 assert next_min>=margin and measure(hi)>=margin,('actual original next ring cannot preserve measured collar clearance',old_min,next_min,measure(hi),margin)
 if measure(u)<margin:
  lo=u
  for _ in range(60):
   mid=(lo+hi)/2
   if measure(mid)<margin:lo=mid
   else:hi=mid
 else:hi=u
 d=shift(hi);Z=V.copy();Z[vg+16:vg+32]=ring+d;assert np.max(np.abs(np.linalg.norm(Z[vg+16:vg+32]-Z[vg+16:vg+32].mean(0),axis=1)-np.linalg.norm(ring-center,axis=1)))<1e-12 and np.array_equal(Z[:vg+16],V[:vg+16])and np.array_equal(Z[vg+32:],V[vg+32:]);moved=set(range(vg+16,vg+32));changed=[j for j,x in enumerate(G)if moved&set(x)];detail=dict(actual_original_axis=41,original_first_free_station_u=u,clearance_first_free_station_u=hi,exact_next_source_station=v1,actual_material_support_face=fg+3,old_min_signed_distance_m=old_min,new_min_signed_distance_m=measure(hi),next_ring_min_signed_distance_m=next_min,actual_clearance_m=margin,actual_full_ring_translation_m=d.tolist(),actual_cross_section_exact=True,actual_other_vertices_exact=True,actual_changed_patch_faces=changed)
 return C,H,V,Z,F,G,R,host,A,old,new,mounts,meta,detail
