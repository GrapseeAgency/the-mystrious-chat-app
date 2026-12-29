"""True measured developmental first-ring seat on old V3 crown. Test
same actual three-branch patch/core and 10 donors, both fans. Existing
leaf2320 root0 contact with restored parent13 annulus14 is classified by
its exact physical tissue role, not relabeled as a different branch.
All other actor contacts remain held; physical petiole seat required on
both actual parent annulus and original remaining wood combined."""
import ast,sys,json,hashlib,collections
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_rhodo_larger_three_legacy_crown_v4_dec29 import source
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
C,H,Z,G,R,A,meta,tags,detail=source();F=[x for j,x in enumerate(H)if j not in R]+G;used=sorted({i for x in F for i in x});res={i:j for j,i in enumerate(used)};top=topology(Candidate(list(Z[used]),[tuple(res[i]for i in x)for x in F],(),{},(),{}));print('measured source section',detail,flush=True)
rows=[]
for d in(0,1):
 new=indexed(Z,G,d);oldF=[x for j,x in enumerate(H)if j not in R];old=indexed(C,oldF,d);removed=indexed(C,[H[i]for i in sorted(R)],d);hits,t=contact(new,old);outside=[(k,f,vs)for k,f,vs in hits if not set(vs)&set(oldF[f])];hits2,t2=contact(new,new);peer=[dict(face_a=int(new[2][k]),face_b=f,role_a=tags[int(new[2][k])],role_b=tags[f])for k,f,vs in hits2 if not set(vs)&set(G[f])];area=np.linalg.norm(np.cross(new[1][:,1]-new[1][:,0],new[1][:,2]-new[1][:,0]),axis=1);actors={}
 for name,z in A.items():
  X=indexed(z['points'],z['faces'],d);h,t3=contact(X,new);h0,t0=contact(X,removed);intended=[];oldintended=[];bad=[];oldbad=[]
  for k,f,vs in h:
   role=tags[f];root0=name=='leaf-2320'and set(vs)<=set(z['neck_roles'][0]);
   if root0 and role[0]==14 and role[1]=='parent_annulus':intended.append((k,f,vs))
   else:bad.append((k,f,vs))
  for k,f,vs in h0:
   if name=='leaf-2320'and set(vs)<=set(z['neck_roles'][0]):oldintended.append((k,f,vs))
   else:oldbad.append((k,f,vs))
  actors[name]=dict(actual_new_parent_annulus_root0_contacts=len(intended),actual_removed_original_parent_root0_contacts=len(oldintended),forbidden_new_patch_hits=len(bad),forbidden_removed_parent_hits=len(oldbad),tests=t3+t0)
  if name=='leaf-2320':assert len(oldintended)>0 and len(intended)>0
 ok=not outside and not peer and min(area)>1e-13 and all(not x['forbidden_new_patch_hits']and not x['forbidden_removed_parent_hits']for x in actors.values());rows.append(dict(diagonal=d,actual_outside_pairs=len(outside),actual_patch_internal_pairs=peer,actual_min_area=float(min(area)),existing_ten_actor_checks=actors,actual_pair_tests=t+t2,pass_local=bool(ok)));print(d,'pass',ok,'outside',len(outside),'internal',[(x['role_a'],x['role_b'])for x in peer],'leaf2320',actors['leaf-2320'],flush=True)
p=dict(scope='Actual existing three original Rhodo shoots16/14/17, physical source first ring measured clearance on axis17 only, original ten donors exact, restoration of same physical parent13 leaf2320 root0 seat verified. Full source crown/native/lifecycle held',actual_axes=meta,actual_axis17_clearance=detail,previous_wood_sha256=phash(C),previous_faces_sha256=fhash(H),new_wood_sha256=phash(Z),new_faces_sha256=fhash(F),actual_topology=top,actual_predicate_counts=COUNTERS,checks=rows,pass_local=all(x['pass_local']for x in rows),native_acceptance=False);o=D/'floral-ap3-rhodo-larger-three-legacy-crown-v4-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
