"""Actual root3 four finite outside-contact pairs. Retain exact genuine
material neck/physical rim and original full live root ring; develop a
real proximal sleeve at measured finite outside facet axial support,
then widen to unchanged full section. All original root2, distal root3,
grade, clocks and other vertices unchanged. Distinct from impossible
infinite-plane full-section clearance. No native/whole life claim."""
import json,collections,numpy as np
from pathlib import Path
from plant_graph import graph
from vascular_skin_final import Skin
from floral_ap3_camellia_root23_combined_active_frontier_v3_dec29 import source as previous
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent

def unit(x):return np.asarray(x)/np.linalg.norm(x)
def source(f=85):
 W,F,V,H,m2,m3=previous(f);p=json.load(open(D/'floral-ap3-camellia-root23-combined-active-frontier-v3-f85-dec29-proof.json'));assert phash(V)==p['new_world']and fhash(H)==p['new_faces'];assert all(q['actual_new_outside_count']==4 and q['actual_new_internal_pairs']==0 for q in p['checks']);key=lambda P,f:tuple(tuple(P[j])for j in f);A=collections.Counter(key(W,x)for x in F);B=collections.Counter(key(V,x)for x in H);common=A&B;seen=collections.Counter();O=[]
 for x in H:
  k=key(V,x);seen[k]+=1
  if seen[k]<=common[k]:O.append(x)
 outside_ids={j for q in p['checks']for k,j,vs in q['actual_new_outside_sample']};assert len(outside_ids)==1;oid=next(iter(outside_ids));face=O[oid];points=V[list(face)];cfg,axes,_=graph('camellia-japonica');s=Skin(cfg,axes,'camellia-japonica');path=s.paths[3];u=m3['actual_live_first_ring_effective_station'];T=unit(path.at(u)[1]);rid=m3['actual_original_root_first_ring_ids'];inner=list(range(len(V)-16,len(V)));R=V[rid];I=V[inner];assert H[-16:]==[(inner[j],inner[(j+1)%16],rid[(j+1)%16],rid[j])for j in range(16)];affected=sorted({j-inner[0]for q in p['checks']for k,oid,vs in q['actual_new_outside_sample']for j in vs if j in inner});assert affected
 # Physically measured finite facet support along real root direction.
 # The sleeve keeps the exact current material-neck transverse shape until
 # every actual contacting sector is beyond the extent of that finite
 # outside face; the widening begins only afterward. No arbitrary angle.
 axial=max(float(max((points-I[j])@T))for j in affected);available=float((R.mean(0)-I.mean(0))@T);margin=.000025;length=max(axial+margin,margin);assert 0<length<available-margin,('actual finite material support leaves no physical sleeve interval',axial,available,affected)
 S=I+T*length;grade=lambda X:max(z-s.root_grade.low(x,y)for x,y,z in X);oldg=grade(S);lower=max(0.,oldg-max(-.002,grade(I)));S[:,2]-=lower;assert np.max(np.abs((S-S.mean(0))-(I-I.mean(0))))<1e-12;mid=list(range(len(V),len(V)+16));Z=np.concatenate((V,S));G=[]
 for a,b in ((inner,mid),(mid,rid)):
  for j in range(16):k=(j+1)%16;G.append((a[j],a[k],b[k],b[j]))
 J=H[:-16]+G;assert np.array_equal(V,Z[:len(V)])and J[:-32]==H[:-16]
 detail=dict(actual_witnessed_outside_face=oid,actual_outside_source_descriptors=[s.descriptors[j]if j<len(s.descriptors)else ('prior_material_extension',j)for j in face],actual_affected_material_sectors=affected,actual_finite_facet_axial_support_m=axial,actual_available_root_neck_interval_m=available,actual_measured_sleeve_length_m=length,actual_grade_shift_m=lower,actual_sleeve_max_grade_m=grade(S),actual_root_material_rim_exact=True,actual_original_full_root_ring_exact=True,actual_all_original_vertices_exact=True,actual_added_ring_vertices=16)
 return W,F,Z,J,m2,m3,detail
