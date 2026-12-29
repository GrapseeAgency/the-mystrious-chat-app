"""Actual Rhodo f115 root5 finite basal-cap contact. Preserve root6,
root5 rim/live original ellipse and all clocks/true grade. Follow actual
outward basal material meridian before descending into existing root5
physical section. No cap remesh or radius reduction."""
import json,collections,math,numpy as np
from pathlib import Path
from plant_graph import graph
from vascular_skin_final import Skin
from floral_ap3_rhodo_root56_combined_active_frontier_v3_dec29 import source as previous
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent
def unit(x):return np.asarray(x)/np.linalg.norm(x)
def source(f=115):
 W,F,V,H,m=previous(f);p=json.load(open(D/'floral-ap3-rhodo-root56-combined-active-frontier-v3-f115-dec29-proof.json'));assert phash(V)==p['actual_world']and fhash(H)==p['actual_faces'];assert all(q['actual_new_outside_count']==2 and q['actual_new_internal_pairs']==0 for q in p['checks'])
 key=lambda P,f:tuple(tuple(P[j])for j in f);common=collections.Counter(key(W,f)for f in F)&collections.Counter(key(V,f)for f in H);seen=collections.Counter();O=[]
 for x in H:
  k=key(V,x);seen[k]+=1
  if seen[k]<=common[k]:O.append(x)
 outside_ids={j for q in p['checks']for k,j,vs in q['actual_new_outside_sample']};assert len(outside_ids)==1;oid=next(iter(outside_ids));face=O[oid];points=V[list(face)]
 cfg,axes,_=graph('rhododendron-arboreum');s=Skin(cfg,axes,'rhododendron-arboreum');assert len(face)==48 and all(s.descriptors[j][0:2]==(0,0)for j in face)
 m5=m['root5'];path=s.paths[5];u=m5['actual_live_first_ring_effective_station'];T=unit(path.at(u)[1]);rid=m5['actual_original_root_first_ring_ids'];inner=list(range(len(V)-16,len(V)));R=V[rid];I=V[inner];assert H[-16:]==[(inner[j],inner[(j+1)%16],rid[(j+1)%16],rid[j])for j in range(16)]
 C=points.mean(0);N=unit(np.cross(points[1]-points[0],points[2]-points[1]));assert np.max(np.abs((points-C)@N))<1e-10
 # Straight tangent cannot preserve original grade. Develop a genuine
 # rigid sleeve cross-section tilt about the actual lowest cap-facing
 # material sectors rather than moving individual vertices or lowering
 # the original living ring. All points stay on original bole side of
 # cap plane and entire section remains beyond finite cap support.
 radial=I.mean(0)-C;M=unit(radial-N*(radial@N));assert M@T>0
 axial=max(float(max((points-I[j])@M))for j in range(16));available=float((R.mean(0)-I.mean(0))@M);margin=.000025;minimum=max(axial+margin,margin);assert 0<minimum<available-margin
 grade=lambda X:max(z-s.root_grade.low(x,y)for x,y,z in X);grade_limit=max(-.002,grade(I));signed=(I-C)@N;protected=np.flatnonzero(signed>=max(signed)-.00005)
 options=[];held=[]
 for l in np.linspace(minimum,available-margin,17):
  raw=I+M*l;anchor=raw[protected].mean(0);j=int(np.argmax([z-s.root_grade.low(x,y)for x,y,z in raw]));v=raw[j]-anchor;axis=unit(np.cross(v,np.array((0.,0.,-1.))))
  K=np.array(((0.,-axis[2],axis[1]),(axis[2],0.,-axis[0]),(-axis[1],axis[0],0.)))
  for k in range(1,121):
   theta=math.radians(k*.25);Q=np.eye(3)+math.sin(theta)*K+(1-math.cos(theta))*(K@K);S=(raw-anchor)@Q.T+anchor;g=grade(S);cap=float(max((S-C)@N));margin0=float(min((S-C)@M)-max((points-C)@M));held.append((float(l),k*.25,g,cap,margin0))
   if g<=grade_limit+1e-12 and cap<0 and margin0>=margin-1e-12:options.append((k*.25,l,S,g,axis,anchor,margin0));break
  if options:break
 assert options,('no actual rigid material sleeve tilt with intact grade and cap clearance',grade_limit,min(held,key=lambda x:x[2]))
 angle,length,S,g,axis,anchor,margin0=options[0]
 assert np.max(abs(np.linalg.norm(S[:,None]-S[None,:],axis=2)-np.linalg.norm(I[:,None]-I[None,:],axis=2)))<1e-12
 assert max((S-C)@N)<0 and max((I-C)@N)<0
 assert min((S-C)@M)>max((points-C)@M)
 mid=list(range(len(V),len(V)+16));Z=np.concatenate((V,S));G=[]
 for a,b in ((inner,mid),(mid,rid)):
  for j in range(16):k=(j+1)%16;G.append((a[j],a[k],b[k],b[j]))
 J=H[:-16]+G;assert np.array_equal(V,Z[:len(V)])and J[:-32]==H[:-16]
 m['actual_basal_meridian_sleeve']=dict(actual_witnessed_outside_face=oid,actual_cap_plane_normal=N.tolist(),actual_material_outward_meridian=M.tolist(),actual_cap_plane_preserved=True,actual_finite_cap_clearance_m=float(min((S-C)@M)-max((points-C)@M)),actual_sleeve_length_m=length,actual_available_root_interval_m=available,actual_sleeve_grade_max_m=grade(S),actual_original_grade_limit_m=grade_limit,actual_rigid_grade_following_tilt_deg=angle,actual_tilt_axis=axis.tolist(),actual_tilt_pivot_m=anchor.tolist(),actual_rigid_section_shape_exact=True,actual_grade_rejected_poses=len(held)-1,actual_root_material_rim_exact=True,actual_original_full_root_ring_exact=True,actual_all_previous_vertices_exact=True)
 return W,F,Z,J,m
