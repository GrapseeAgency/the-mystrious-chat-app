"""Actual Cam f85 root2 living underground frontier. Residual diagnosis
proves all five original outside faces are its own compressed future
rings16/17 and cap, not the true parent material aperture. Keep exact
qualified aperture, live root first section and all original vertex/face
identities, original path/radii/clock, true original grade. Map existing
future-ring IDs monotonically along already-grown physical underground
source path from actual neck to original biological growth front. No fake
extension beyond true growth date, no deletion or duplicate cap."""
import json,hashlib,math,numpy as np
from pathlib import Path
from plant_graph import graph,length_fraction,depth_fraction,smooth
from vascular_skin_final import Skin,basis,TAU
from floral_ap3_camellia_root2_developmental_material_dec29 import source as previous
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent

def source(f=85):
 assert f==85;W,F,Z,H,meta=previous(f);p=json.load(open(D/'floral-ap3-camellia-root2-developmental-material-f85-dec29-proof.json'));assert phash(Z)==p['new_world']and fhash(H)==p['new_faces'];diag=D/'floral-ap3-camellia-root2-residual-roles-f85-dec29-proof.json';assert hashlib.sha256(diag.read_bytes()).hexdigest()=='10d5da26e9008098ab536fb63fb90346b26dbc041482d8c5d41232de4a0341a3';q=json.load(open(diag));assert all(x['actual_outside_axis']==2 and all(y[0]==2 and y[1]in(16,17)for y in x['outside_descriptors'])for d in q['checks']for x in d['actual_contact_pairs'])
 cfg,axes,_=graph('camellia-japonica');s=Skin(cfg,axes,'camellia-japonica');a=axes[2];path=s.paths[2];us=s.plans[2]['us'];n=s.plans[2]['n'];assert n==16 and len(us)==18;ids={(k,c):j for j,(axis,k,c)in enumerate(s.descriptors)if axis==2};ring0=np.asarray([ids[0,c]for c in range(n)]);assert list(ring0)==meta['actual_original_root_first_ring_ids'];center=Z[ring0].mean(0);front=length_fraction(a,f);depth=depth_fraction(a,f);u0=meta['actual_live_first_ring_effective_station'];assert u0<front and front==meta['actual_root_front'];offset=center-np.asarray(path.at(u0)[0]);V=Z.copy();rows=[];last=u0;original=rads=np.linalg.norm(Z[ring0]-center,axis=1)
 # Preserve current first true material section and grow physical underground
 # root along original source arc only through its already reached front.
 # Native original dormant IDs otherwise pile at the same artificial tip.
 # Each original ring retains its identity; actual source curve radii and
 # standard source active-tip taper evaluated at its mapped material date.
 def taper(u):
  w=max(.008,min(.10,3*a.radii[0]/path.length));return .09+.91*smooth((front-u)/w)
 for k,nominal in enumerate(us):
  if k==0:continue
  u=u0+(front-u0)*(nominal-us[0])/(1-us[0]);assert last<u<=front+1e-12;last=u;Q,t,r=path.at(u);Q=np.asarray(Q)+offset;x,y,_=basis(t,s.ref[2]);r*=depth*taper(u);rr=np.asarray([Q+np.asarray(s.radial(2,u,TAU*j/n,x,y,r))for j in range(n)]);old_rr=rr.copy();oldh=max(z-s.root_grade.low(x,y)for x,y,z in rr);dz=max(0.,oldh+.002);rr[:,2]-=dz;after=[z-s.root_grade.low(x,y)for x,y,z in rr];assert max(after)<=-.002+1e-12 and np.max(np.abs((rr-rr.mean(0))-(old_rr-old_rr.mean(0))))<1e-12;row=[ids[k,c]for c in range(n)];V[row]=rr;rows.append(dict(original_ring=k,original_nominal_station=nominal,actual_current_source_station=u,actual_center_before_grade_m=Q.tolist(),actual_full_section_grade_translation_m=dz,actual_grade_range_m=[float(min(after)),float(max(after))],actual_source_radius_m=r,actual_ring_radius_range_m=[float(min(np.linalg.norm(rr-rr.mean(0),axis=1))),float(max(np.linalg.norm(rr-rr.mean(0),axis=1)))]))
 moved=set(ids[k,c]for k in range(1,len(us))for c in range(n));assert np.array_equal(V[ring0],Z[ring0])and all(np.array_equal(V[j],Z[j])for j in range(len(V))if j not in moved);assert abs(last-front)<1e-12
 detail=dict(original_root_axis=2,original_root_clock=[a.birth,a.end],original_first_material_section_u=u0,actual_original_growth_front=front,actual_original_axis_path_length_m=path.length,actual_physical_path_span_m=(front-u0)*path.length,original_parent_material_geometry_exact=True,original_first_root_section_exact=True,original_all_vertex_and_face_identities_exact=True,actual_original_distal_ring_rows=rows)
 return Z,H,V,detail
