"""Actual AP3 f115 source grade transition proof, source only, no Blender.
Strict local raw wood intersection on both quad diagonals; original host
ring and all wood prefix exact; grade exposure sampled, not native optics.
"""
import sys,math,collections,hashlib,struct,json
from pathlib import Path
import numpy as np
A=Path(__file__).parent;E=A/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
from plant_graph import graph,depth_fraction
from vascular_skin_final import Skin
from camellia_juvenile_root_grade_transition_candidate_v2 import plan_root_transition,AXES
from juvenile_collar_inset_candidate import topology_proof
from audit_ap3_collar_inset_juvenile_dates import contacts,triangle_ids
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def f32(p):return hashlib.sha256(b''.join(struct.pack('<fff',*q)for q in p)).hexdigest()
def exposure(T,grade):
 # Uniform barycentric subtriangle centroids, each actual source grade query.
 n=8;W=[]
 for i in range(n):
  for j in range(n-i):
   W.append(((i+1/3)/n,(j+1/3)/n))
   if i+j<n-1:W.append(((i+2/3)/n,(j+2/3)/n))
 assert len(W)==n*n
 lower_area=upper_area=0.;max_radius=0.;count=0
 for q in T:
  a,b,c=q;area=float(np.linalg.norm(np.cross(b-a,c-a))*.5);size=area/(n*n)
  for u,v in W:
   x,y,z=a+(b-a)*u+(c-a)*v;lo,hi=grade.pair(x,y);count+=1
   if z>lo:lower_area+=size;max_radius=max(max_radius,float(math.hypot(x,y)))
   if z>hi:upper_area+=size
 return dict(sampled_possible_exposed_area_m2=lower_area,sampled_certain_exposed_area_m2=upper_area,sampled_max_exposed_radius_m=max_radius,grade_queries=count)
cfg,axes,sites=graph('camellia-japonica');skin=Skin(cfg,axes,'camellia-japonica');old=skin.positions(115);origsha=f32(old);actual=json.loads((A/'ap3-rooted-f115-camellia-native-author-v1/artist-specimen-receipt.json').read_text());assert origsha==actual['actual_raw_wood_sha256']
plan=plan_root_transition(skin,old,cfg['base_radius']*depth_fraction(axes[0],115),115)
N=len(old);assert f32(plan['points'][:N])==origsha
top=topology_proof({'faces':plan['faces'],'old_vertex_count':N,'recipes':plan['point_recipes']})
raw=np.asarray(old);new=np.asarray(plan['points']);origfaces=skin.faces;owner=np.asarray(skin.face_axis);removed={j for q in plan['replacements'].values()for j in q['old_indices']}
oldcontact=[];holds=[];metrics=[]
for i,v in plan['replacements'].items():
 # Entire original mixed collar and host ring, and unrelated root rings exact.
 assert all(plan['points'][j]==old[j]for j in v['protected_first_ring'])
 for f,a in zip(skin.faces,skin.face_axis):
  if a==i and len({skin.descriptors[j][0]for j in f})>1:assert f in plan['faces']
for d in (0,1):
 tri,fi=triangle_ids(origfaces,d);T=raw[tri];patches={}
 for i,v in plan['replacements'].items():
  mask=np.isin(fi,v['old_indices']);before=T[mask];elsewood=T[~mask];other_axis=owner[fi[~mask]];after=new[triangle_ids(v['new_faces'],d)[0]]
  patches[i]=(before,after)
  bc=contacts(before,elsewood,other_axis);ac=contacts(after,elsewood,other_axis);bs=sum(contacts(before,before,self_test=True).values());ats=sum(contacts(after,after,self_test=True).values())
  b=exposure(before,skin.root_grade);a=exposure(after,skin.root_grade)
  if any(q>bc.get(k,0)for k,q in ac.items())or ats>bs:holds.append(dict(diagonal=d,axis=i,issue='new strict raw wood contacts'))
  if a['sampled_possible_exposed_area_m2']>=b['sampled_possible_exposed_area_m2']:holds.append(dict(diagonal=d,axis=i,issue='no sampled grade exposure decrease'))
  metrics.append(dict(axis=i,diagonal=d,old_contacts=bc,new_contacts=ac,old_self=bs,new_self=ats,original_grade_exposure=b,candidate_grade_exposure=a))
 oldc=sum(contacts(patches[4][0],patches[6][0]).values());newc=sum(contacts(patches[4][1],patches[6][1]).values())
 if newc>oldc:holds.append(dict(diagonal=d,issue='cross-patch strict contacts increase',old=oldc,new=newc))
report=dict(scope='Actual AP3 Cam root raw f115 candidate, sampled grade exposure, both raw triangulation strict local contacts. All old wood points and mixed root-host zipper faces exact. No native, subdivision, all-date shape, foliage, or art acceptance.',actual_source_raw_sha256=origsha,exact_old_prefix_sha256=f32(plan['points'][:N]),candidate_raw_sha256=f32(plan['points']),source_sha256={n:sha(E/n)for n in ('vascular_skin_final.py','plant_graph.py','root_refinement.py','surface_floor.py','animation_plan.py')},candidate_module_sha256=sha(A/'camellia_juvenile_root_grade_transition_candidate_v2.py'),topology=top,original_root_host_and_original_clocks_retained=True,witnesses=plan['witnesses'],metrics=metrics,holds=holds)
print(json.dumps(report,sort_keys=True,indent=2))
