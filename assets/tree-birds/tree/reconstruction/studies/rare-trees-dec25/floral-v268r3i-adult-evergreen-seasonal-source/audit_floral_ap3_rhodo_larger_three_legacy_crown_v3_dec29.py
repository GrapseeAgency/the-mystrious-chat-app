"""Actual new three original third-level legacy shoots on previously
qualified parent13. Two-fan core/peer/self and existing ten real local
actors. No narrowing of the actual patch or contact tolerance, other
original crown legacy axes/actors and native/temporal remain held."""
import ast,sys,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';assert hashlib.sha256(a.read_bytes()).hexdigest()=='1c4929b0b0fd93416989253c27b618e6144a08422e5fdeab3c3fb368442b338d';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_rhodo_larger_three_legacy_crown_v3_dec29 import source
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
C,H,Z,G,R,A,meta=source();F=[x for j,x in enumerate(H)if j not in R]+G;used=sorted({i for x in F for i in x});res={i:j for j,i in enumerate(used)};top=topology(Candidate(list(Z[used]),[tuple(res[i]for i in x)for x in F],(),{},(),{}));print('larger crown topology',top,'actual material faces',len(R),'original axes',[x['original_axis']for x in meta],flush=True)
rows=[]
for d in(0,1):
 new=indexed(Z,G,d);oldF=[x for j,x in enumerate(H)if j not in R];old=indexed(C,oldF,d);removed=indexed(C,[H[i]for i in sorted(R)],d);hits,t=contact(new,old);outside=[(k,f,vs)for k,f,vs in hits if not set(vs)&set(oldF[f])];hits2,t2=contact(new,new);peer=[(k,f,vs)for k,f,vs in hits2 if not set(vs)&set(G[f])];area=np.linalg.norm(np.cross(new[1][:,1]-new[1][:,0],new[1][:,2]-new[1][:,0]),axis=1);actors={}
 for n,z in A.items():
  X=indexed(z['points'],z['faces'],d);h,t3=contact(X,new);h0,t0=contact(X,removed);actors[n]=dict(new_patch_hits=len(h),removed_parent_hits=len(h0),tests=t3+t0)
 ok=not outside and not peer and min(area)>1e-13 and all(not x['new_patch_hits']and not x['removed_parent_hits']for x in actors.values());rows.append(dict(diagonal=d,actual_outside_pairs=len(outside),actual_patch_self_or_peer_pairs=len(peer),actual_min_area=float(min(area)),existing_ten_actor_checks=actors,actual_pair_tests=t+t2,pass_local=bool(ok)));print(d,'pass',ok,'outside',len(outside),'self/peer',len(peer),'actor hits',[(n,x)for n,x in actors.items()if x['new_patch_hits']or x['removed_parent_hits']],flush=True)
p=dict(scope='Actual original parent13 three additional real legacy shoots16/14/17, same qualified original prior structure + ten actor donors unchanged. Current leaf clocks no visible actors on new child shoots; remaining crown/native/full life held',actual_added_axes=meta,previous_wood_sha256=phash(C),previous_faces_sha256=fhash(H),new_wood_sha256=phash(Z),new_faces_sha256=fhash(F),actual_topology=top,actual_predicate_counts=COUNTERS,checks=rows,pass_local=all(x['pass_local']for x in rows),native_acceptance=False);o=D/'floral-ap3-rhodo-larger-three-legacy-crown-v3-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
