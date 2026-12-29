"""Actual Cam f85 two young original structural roots, root2 exact source
qualified aperture/active underground front retained, root3 independent
real elliptical parent material aperture and true already-grown path.
Preserve both roots' original clock, true source radius field and original
soil grade, no changed other roots or mature crown. Original future ring
IDs retained physically within actual current source frontier, no collapse.
"""
import json,hashlib,numpy as np
from pathlib import Path
from plant_graph import graph,length_fraction,depth_fraction,smooth
from vascular_skin_final import Skin,basis,TAU
from floral_ap3_camellia_root2_active_frontier_dec29 import source as root2
from floral_ap3_camellia_root3_developmental_material_v2_dec29 import source as root3_material
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent

def source(f=85):
 assert f==85;W2,H2,V2,m2=root2(f);p2=json.load(open(D/'floral-ap3-camellia-root2-active-frontier-f85-dec29-proof.json'));assert p2['pass_local']and phash(V2)==p2['new_world_sha256']and fhash(H2)==p2['actual_same_faces_sha256'];W,F,Z3,H3,m3=root3_material(f);cfg,axes,_=graph('camellia-japonica');s=Skin(cfg,axes,'camellia-japonica');a=axes[3];path=s.paths[3];us=s.plans[3]['us'];n=s.plans[3]['n'];ids={(k,c):j for j,(axis,k,c)in enumerate(s.descriptors)if axis==3};assert n==16;ring0=np.asarray([ids[0,c]for c in range(n)]);assert list(ring0)==m3['actual_original_root_first_ring_ids'];center=Z3[ring0].mean(0);front=length_fraction(a,f);depth=depth_fraction(a,f);u0=m3['actual_live_first_ring_effective_station'];assert u0<front and front==m3['actual_root_front'];offset=center-np.asarray(path.at(u0)[0]);V3=Z3.copy();rows=[];last=u0
 def taper(u):
  w=max(.008,min(.10,3*a.radii[0]/path.length));return .09+.91*smooth((front-u)/w)
 for k,nominal in enumerate(us):
  if k==0:continue
  u=u0+(front-u0)*(nominal-us[0])/(1-us[0]);assert last<u<=front+1e-12;last=u;Q,t,r=path.at(u);Q=np.asarray(Q)+offset;x,y,_=basis(t,s.ref[3]);r*=depth*taper(u);rr=np.asarray([Q+np.asarray(s.radial(3,u,TAU*j/n,x,y,r))for j in range(n)]);old_rr=rr.copy();oldh=max(z-s.root_grade.low(x,y)for x,y,z in rr);dz=max(0.,oldh+.002);rr[:,2]-=dz;after=[z-s.root_grade.low(x,y)for x,y,z in rr];assert max(after)<=-.002+1e-12 and np.max(np.abs((rr-rr.mean(0))-(old_rr-old_rr.mean(0))))<1e-12;row=[ids[k,c]for c in range(n)];V3[row]=rr;rows.append(dict(original_ring=k,original_nominal_station=nominal,actual_current_source_station=u,actual_grade_translation_m=dz,actual_grade_range_m=[float(min(after)),float(max(after))],actual_source_radius_m=r))
 assert np.array_equal(V3[ring0],Z3[ring0])and abs(last-front)<1e-12
 # Exact composition: original raw prefix retained, root2/3 changes on
 # disjoint original source-axis points, root2 appended material/face IDs
 # unchanged, root3 appended independent material remap. Neither source
 # aperture may remove any face already altered by the other root.
 base=len(W);changed2=set(np.flatnonzero(np.any(V2[:base]!=W,axis=1)));changed3=set(np.flatnonzero(np.any(V3[:base]!=W,axis=1)));assert not changed2&changed3 and all(s.descriptors[j][0]==3 for j in changed3)and all(s.descriptors[j][0]==2 for j in changed2)
 S2=set(H2);S3=set(H3);original=set(F);remove2=original-S2;remove3=original-S3;assert not remove2&remove3 and remove3<=S2;added3=[x for x in H3 if x not in original];V=np.concatenate((V2,V3[base:]));V[list(changed3)]=V3[list(changed3)];shift=len(V2)-base;H=[x for x in H2 if x not in remove3]+[tuple(i if i<base else i+shift for i in x)for x in added3];assert np.array_equal(V[:base][list(changed2)],V2[list(changed2)])and np.array_equal(V[base:len(V2)],V2[base:]);assert all(x in set(H)for x in H2 if x not in remove3)
 m3.update(actual_root3_original_ring_clock=[a.birth,a.end],actual_root3_physical_active_path_span_m=(front-u0)*path.length,actual_root3_active_ring_rows=rows,actual_root2_qualified_world_sha256=phash(V2),actual_root2_qualified_faces_sha256=fhash(H2),actual_original_root3_changed_vertices=len(changed3),actual_original_root2_changed_vertices=len(changed2),actual_original_material_removal_disjoint=True)
 return V2,H2,V,H,m2,m3
