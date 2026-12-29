"""True combined Cam f85 root3 remaining four physical bridge contacts.
Measure actual previously witnessed unchanged outside facet (both quad
fans), place entire original root3 first elliptical section along its true
original active underground source curve to genuine material clearance.
Preserve legitimate parent aperture, root3 cross-section/clock, original
active distal rings, true terrain grade and exact qualified root2 geometry.
No shrink or removing original material or actor, no native."""
import json,collections,numpy as np
from pathlib import Path
from plant_graph import graph
from vascular_skin_final import Skin
from floral_ap3_camellia_root23_combined_active_frontier_v3_dec29 import source as previous
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent

def unit(x):return np.asarray(x)/np.linalg.norm(x)
def source(f=85):
 W,F,V,H,m2,m3=previous(f);p=json.load(open(D/'floral-ap3-camellia-root23-combined-active-frontier-v3-f85-dec29-proof.json'));assert phash(V)==p['new_world']and fhash(H)==p['new_faces'];assert all(q['actual_new_outside_count']==4 and q['actual_new_internal_pairs']==0 for q in p['checks'])
 # Exact unchanged outside face index under prior coordinate-face split.
 key=lambda P,f:tuple(tuple(P[j])for j in f);A=collections.Counter(key(W,x)for x in F);B=collections.Counter(key(V,x)for x in H);common=A&B;seen=collections.Counter();O=[];newpatch=[]
 for x in H:
  k=key(V,x);seen[k]+=1
  if seen[k]<=common[k]:O.append(x)
  else:newpatch.append(x)
 assert len(O)==sum(common.values());outside_ids={j for q in p['checks']for k,j,vs in q['actual_new_outside_sample']};assert len(outside_ids)==1;oid=next(iter(outside_ids));face=O[oid];points=V[list(face)];cfg,axes,_=graph('camellia-japonica');s=Skin(cfg,axes,'camellia-japonica');assert len(s.descriptors)<=len(V);a=axes[3];path=s.paths[3];ids={(k,c):j for j,(axis,k,c)in enumerate(s.descriptors)if axis==3};ringids=np.asarray([ids[0,c]for c in range(16)]);nextids=np.asarray([ids[1,c]for c in range(16)]);assert list(ringids)==m3['actual_original_root_first_ring_ids'];ring=V[ringids];next_ring=V[nextids];u=m3['actual_live_first_ring_effective_station'];u1=m3['actual_root3_active_ring_rows'][0]['actual_current_source_station'];p0=np.asarray(path.at(u)[0]);planes=[]
 # Use actual outside facet triangles in both possible diagonals. Orient
 # physical clearance side toward actual distal living root3 next section,
 # not arbitrary hiding or a guessed direction.
 tri=((0,1,2),(0,2,3),(0,1,3),(1,2,3))if len(face)==4 else ((0,1,2),)
 for k in tri:
  a,b,c=points[list(k)];normal=unit(np.cross(b-a,c-a));d=(next_ring-a)@normal
  if max(d)<0:normal=-normal;d=-d
  assert min(d)>0,('actual next root3 section straddles outside material facet',d.tolist());planes.append((a,normal))
 margin=.000025
 def grade(P):return max(z-s.root_grade.low(x,y)for x,y,z in P)
 def physical(t):
  d=np.asarray(path.at(t)[0])-p0;Q=ring+d;lower=max(0.,grade(Q)+.002);Q=Q-np.array((0.,0.,lower));return Q,d,lower
 def measure(t):
  Q,_,_=physical(t);return min(float(min((Q-a)@n))for a,n in planes)
 # Actual root material rim positions remain exact; all original source
 # radius and next physical frontier ring remain exact. No crossing next.
 hi=u+.90*(u1-u);old=float(measure(u));next_clear=min(float(min((next_ring-a0)@n))for a0,n in planes);assert next_clear>=margin and measure(hi)>=margin,('actual root3 section cannot solve witnessed material clearance without altering next source ring',old,next_clear,measure(hi),margin)
 if old<margin:
  lo=u
  for _ in range(60):
   mid=(lo+hi)/2
   if measure(mid)<margin:lo=mid
   else:hi=mid
 else:hi=u
 Q,d,lower=physical(hi);Z=V.copy();Z[ringids]=Q;assert np.max(np.abs(np.linalg.norm(Q-Q.mean(0),axis=1)-np.linalg.norm(ring-ring.mean(0),axis=1)))<1e-12 and grade(Q)<=-.002+1e-12;changed=set(np.flatnonzero(np.any(V!=Z,axis=1)));assert changed<=set(ringids)and all(s.descriptors[j][0]==3 for j in changed)
 # Identify actual physical unchanged material role from original source
 # descriptors, including any preceding root2 source additions.
 labels=[s.descriptors[j]if j<len(s.descriptors)else ('prior_material_extension',j)for j in face]
 detail=dict(actual_witnessed_outside_face_index=oid,actual_outside_face_source_descriptors=labels,actual_outside_face_vertices=points.tolist(),original_root3_first_station=u,measured_clearance_station=hi,exact_next_original_active_station=u1,old_min_clearance_m=old,new_min_clearance_m=measure(hi),next_min_clearance_m=next_clear,actual_required_clearance_m=margin,actual_true_source_path_translation_m=d.tolist(),actual_whole_section_grade_translation_m=lower,actual_new_max_grade_m=grade(Q),actual_cross_section_exact=True,actual_other_original_vertices_exact=True,actual_parent_aperture_exact=True)
 return W,F,Z,H,m2,m3,detail
