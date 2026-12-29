"""Actual coherent third-level legacy shoot and terminal actor on prior
qualified two-branch crown. Existing nine qualified foliage checked vs
changed material patch only. Full wood/peer checks for the new leaf and
new branch, both true face diagonals. Other whole crown remains held."""
import ast,sys,json,hashlib,collections
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';assert hashlib.sha256(a.read_bytes()).hexdigest()=='1c4929b0b0fd93416989253c27b618e6144a08422e5fdeab3c3fb368442b338d';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_rhodo_legacy2768_third_level_crown_dec29 import source
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
C,H,Z,G,R,actors,terminal,meta=source();F=[x for j,x in enumerate(H)if j not in R]+G;used=sorted({i for x in F for i in x});res={i:j for j,i in enumerate(used)};top=topology(Candidate(list(Z[used]),[tuple(res[i]for i in x)for x in F],(),{},(),{}));print('third-level topology',top,'actual material faces',len(R),flush=True)
rows=[]
for d in(0,1):
 # Check patch triangles self/peer and outside. Shared material vertices
 # only excluded from actual adjacent triangle pair intersections.
 new=indexed(Z,G,d);old=indexed(C,[x for j,x in enumerate(H)if j not in R],d);hits,tests=contact(new,old);oldii=old[0];outside=[]
 # contact returns exact other face; exclude only shared original vertex
 # from its original face, same directed adjacency as earlier source.
 oldF=[x for j,x in enumerate(H)if j not in R]
 for k,f,vs in hits:
  if set(vs)&set(oldF[f]):continue
  outside.append((k,f,vs))
 # Same new patch triangles, remove identical/incident pairs, and use
 # conservative method on all candidate boxes under unchanged tolerance.
 h1,t1=contact(new,new);pairs=[]
 for k,f,vs in h1:
  if set(vs)&set(G[f]):continue
  pairs.append((k,f,vs))
 area=np.linalg.norm(np.cross(new[1][:,1]-new[1][:,0],new[1][:,2]-new[1][:,0]),axis=1)
 leaves={};removed=indexed(C,[H[i]for i in sorted(R)],d)
 for n,x in actors.items():
  A=indexed(x['points'],x['faces'],d);h,t=contact(A,new);h0,t0=contact(A,removed);leaves[n]=dict(new_patch_hits=len(h),removed_parent_hits=len(h0),tests=t+t0)
 # True new terminal donor neck on actual integrated child host, no other
 # old donor contact, exact physical actor shape otherwise unchanged.
 T=indexed(terminal['points'],terminal['faces'],d);wood=indexed(Z,F,d);h,t=contact(T,wood);host0=len(F)-len(G);intended=[];bad=[]
 for k,fi,vs in h:
  if fi>=host0 and max(vs)<32:intended.append((k,fi,vs))
  else:bad.append((k,fi,vs))
 peers={}
 for n,x in actors.items():
  hp,tp=contact(T,indexed(x['points'],x['faces'],d))
  if hp:peers[n]=len(hp)
 ok=not outside and not pairs and min(area)>1e-13 and not bad and not peers and len(intended)>0 and all(not x['new_patch_hits']and not x['removed_parent_hits']for x in leaves.values());rows.append(dict(diagonal=d,actual_outside_pairs=len(outside),actual_self_pairs=len(pairs),actual_min_area=float(min(area)),existing_nine_actor_checks=leaves,new_terminal_intended_contacts=len(intended),new_terminal_forbidden_contacts=len(bad),new_terminal_peer_contacts=peers,actual_pair_tests=tests+t1+t,pass_local=bool(ok)));print(d,'pass',ok,'outside',len(outside),'self',len(pairs),'leaf bad',len(bad),'peer',peers,'old hits',[(n,x)for n,x in leaves.items()if x['new_patch_hits']or x['removed_parent_hits']],flush=True)
p=dict(scope='Original real axis2768 on qualified original parent13 and actual terminal actor3940, original other nine donor actors exact, new local patch and terminal source only; other whole crown/legacy/native/life remain held',meta=meta,previous_wood_sha256=phash(C),previous_faces_sha256=fhash(H),new_wood_sha256=phash(Z),new_faces_sha256=fhash(F),actual_topology=top,actual_predicate_counts=COUNTERS,checks=rows,pass_local=all(x['pass_local']for x in rows),native_acceptance=False);o=D/'floral-ap3-rhodo-legacy2768-third-level-crown-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
