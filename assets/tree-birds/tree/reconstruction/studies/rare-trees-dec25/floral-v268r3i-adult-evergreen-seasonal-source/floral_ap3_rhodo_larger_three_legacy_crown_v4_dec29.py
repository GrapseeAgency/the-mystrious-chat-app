"""Distinct actual axis17 first free collar section correction. Diagnostic
proves all internal V3 pairs are the same axis17 first strip vs its actual
parent annulus16/neck bridge. Preserve every original branch path, radius,
clock, distal ring, all other source vertices and all ten donor actors.
Move only the complete first free circular section along its own exact
original path to measured offending material-plane support clearance.
No shrinking or removing branch/leaf/material vertices."""
import json,hashlib,numpy as np
from pathlib import Path
from plant_graph import graph,ArcPath
from floral_ap3_rhodo_larger_three_legacy_crown_v3_dec29 import source as previous
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
D=Path(__file__).resolve().parent

def unit(x):return np.asarray(x)/np.linalg.norm(x)
def source(f=188):
 C,H,Z,G,R,A,meta=previous(f);p=json.load(open(D/'floral-ap3-rhodo-larger-three-legacy-crown-v3-f188-dec29-proof.json'));assert phash(Z)==p['new_wood_sha256']and fhash([x for j,x in enumerate(H)if j not in R]+G)==p['new_faces_sha256'];diag=D/'floral-ap3-rhodo-larger-crown-contact-roles-dec29-proof.json';assert hashlib.sha256(diag.read_bytes()).hexdigest()=='e816bd3ea8c572094cacb50b1c1e696e4e72fd90d6d98ca0767c676e33526bad';q=json.load(open(diag));assert all(x['role_a'][0]==x['role_b'][0]==17 for d in q['checks']for x in d['actual_internal_pairs']) and all(x['actual_role'][0]==14 and x['actual_role'][1]=='parent_annulus'and x['original_petiole_role']==0 for d in q['checks']for x in d['leaf2320_actual_new_hits'])
 _,axes,_=graph('rhododendron-arboreum');fstart=0;vstart=len(C);tags=[];actual17=None
 for m in meta:
  a=axes[m['original_axis']];path=ArcPath(a.points,a.radii);distance=max(x[0]for x in m['actual_ray_exits_m']);_,_,r=path.at(distance/path.length);u=(distance+1.5*r*m['actual_depth'])/path.length;arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(a.points),axis=0),axis=1))];uu=[u]+[float(x/path.length)for x in arc if u<x/path.length<=1+1e-10];n=len(uu);ann=m['actual_exact_boundary_edges'];count=ann+16+16*(n-1)+16;tags.extend([(a.id,'parent_annulus',j)for j in range(ann)]+[(a.id,'neck_bridge',j)for j in range(16)]+[(a.id,'distal_side',j)for j in range(16*(n-1))]+[(a.id,'distal_cap',j)for j in range(16)])
  if a.id==17:actual17=(path,uu,fstart,vstart,m)
  fstart+=count;vstart+=16+16*n+1
 assert len(tags)==len(G) and vstart==len(Z)and actual17
 path,uu,fstart,vstart,m=actual17;u=uu[0];v1=uu[1];ring=np.array(Z[vstart+16:vstart+32]);next_ring=Z[vstart+32:vstart+48];center=ring.mean(0);p0=np.asarray(path.at(u)[0]);assert np.linalg.norm(center-p0)<1e-12
 # Actual witnessed parent triangle16, not arbitrary generic tangent.
 F=G[fstart+16];assert len(F)==3;A0,B0,D0=Z[list(F)];normal=unit(np.cross(B0-A0,D0-A0));T=unit(path.at(u)[1]);assert normal@T>0
 def distances(P):return (P-A0)@normal
 old=float(min(distances(ring)));next_min=float(min(distances(next_ring)));margin=min(.000035,m['actual_developmental_neck_radius_m']*.05)
 # Exact original next ring remains unchanged. Preserve a real 10% source
 # interval to it, rather than moving proximal collar beyond its source
 # successor. Solve the measured material-plane physical gap only.
 hi=u+.90*(v1-u)
 def shift(t):return np.asarray(path.at(t)[0])-p0
 def measure(t):return float(min(distances(ring+shift(t))))
 assert next_min>=margin and measure(hi)>=margin,('actual original next ring does not permit safe full section relocation',old,next_min,measure(hi),margin)
 if measure(u)<margin:
  lo=u
  for _ in range(60):
   mid=(lo+hi)/2
   if measure(mid)<margin:lo=mid
   else:hi=mid
 else:hi=u
 d=shift(hi);V=Z.copy();V[vstart+16:vstart+32]=ring+d;assert np.max(np.abs(np.linalg.norm(V[vstart+16:vstart+32]-V[vstart+16:vstart+32].mean(0),axis=1)-np.linalg.norm(ring-center,axis=1)))<1e-12;assert np.array_equal(V[:vstart+16],Z[:vstart+16])and np.array_equal(V[vstart+32:],Z[vstart+32:]);detail=dict(actual_axis=17,original_station_u=u,material_clearance_station_u=hi,exact_next_source_station=v1,actual_support_face=fstart+16,actual_old_min_signed_distance_m=old,actual_new_min_signed_distance_m=measure(hi),actual_next_ring_min_signed_distance_m=next_min,actual_material_clearance_m=margin,actual_full_ring_translation_m=d.tolist(),actual_original_cross_section_preserved=True,actual_other_vertices_exact=True)
 return C,H,V,G,R,A,meta,tags,detail
