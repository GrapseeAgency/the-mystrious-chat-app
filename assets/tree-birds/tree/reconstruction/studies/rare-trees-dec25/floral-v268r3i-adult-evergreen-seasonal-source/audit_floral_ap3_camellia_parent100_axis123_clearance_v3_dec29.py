"""Exact differential source audit for genuine axis123 proximal ring.
Carry prior 18 donor pass only after exact actor and unchanged wood
hash/vertex check and explicit old/new changed material contact. Both
wood fans remain complete. No changed native/limits/tolerances."""
import ast,json,sys,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_conservative_spatial_hierarchy_v2_dec29 import make_contact
contact=make_contact(conservative_survivors,tri_contact)
from floral_ap3_camellia_parent100_axis123_clearance_v2_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
from floral_ap3_camellia_immutable_graph_replay_dec29 import install
cache,mods=install();C,H,W,V,F,G,R,host,old,new,mounts,meta,detail=source()
prior=json.load(open(D/'floral-ap3-camellia-parent100-crown-v2-f188-dec29-proof.json'));assert phash(W)==prior['new_world']and fhash(F)==prior['new_faces'];by={x['name']:x for x in prior['actual_actors']};assert len(new)==len(by)==18 and all(phash(old[n]['points'])==by[n]['original_world']and phash(x['points'])==by[n]['world_sha256']and fhash(x['faces'])==by[n]['faces_sha256']for n,x in new.items());assert all(all(x['pass_local']for x in q['actual_actor_rows'].values())for q in prior['checks'])
changed=set(detail['actual_changed_patch_faces']);changed_g=[G[i]for i in sorted(changed)];remaining=[x for j,x in enumerate(H)if j not in R]
assert all(np.array_equal(W[list(x)],V[list(x)])for j,x in enumerate(G)if j not in changed)and all(np.array_equal(W[list(x)],V[list(x)])for x in remaining)
used=sorted({i for x in F for i in x});remap={i:j for j,i in enumerate(used)};T=topology(Candidate(list(V[used]),[tuple(remap[i]for i in x)for x in F],(),{},(),{}));print('actual complete corrected source',T,'exact donors',len(new),flush=True);checks=[]
for d in(0,1):
 patch=indexed(V,G,d);h,t=contact(patch,indexed(C,remaining,d));outside=[(k,j,vs)for k,j,vs in h if not set(vs)&set(remaining[j])];h,t2=contact(patch,patch);internal=[(k,j,vs)for k,j,vs in h if not set(vs)&set(G[j])];area=np.linalg.norm(np.cross(patch[1][:,1]-patch[1][:,0],patch[1][:,2]-patch[1][:,0]),axis=1);O=indexed(W,changed_g,d);N=indexed(V,changed_g,d);actors={}
 for n,x in new.items():
  a=indexed(x['points'],x['faces'],d);h,t3=contact(a,O);hh,t4=contact(a,N);actors[n]=dict(old_changed_face_hits=len(h),new_changed_face_hits=len(hh),actual_tests=t3+t4)
 ok=not outside and not internal and min(area)>1e-13 and all(not x['old_changed_face_hits']and not x['new_changed_face_hits']for x in actors.values());checks.append(dict(diagonal=d,actual_wood_outside_count=len(outside),actual_wood_internal_count=len(internal),actual_wood_internal_sample=internal[:10],actual_min_area=float(min(area)),actual_actor_rows=actors,actual_wood_pair_tests=t+t2,pass_local=bool(ok)));print(d,ok,len(outside),len(internal),[(n,x)for n,x in actors.items()if x['old_changed_face_hits']or x['new_changed_face_hits']],flush=True)
p=dict(scope='Actual Parent100 four original branches, 18 original donor identities and living axis123 89.6104% front. Exact previous donor mount and peer witness transfer; changed old/new proximal faces independently clear.',previous_world=phash(C),previous_faces=fhash(H),new_world=phash(V),new_faces=fhash(F),actual_topology=T,actual_new_axes=meta,actual_axis123_correction=detail,actual_prior_held_world=phash(W),actual_new_mounts=mounts,actual_actors=[dict(name=n,original_world=phash(old[n]['points']),world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']))for n,x in new.items()],checks=checks,actual_predicates=COUNTERS,actual_graph_cache=cache.cache_info()._asdict(),pass_local=all(x['pass_local']for x in checks),native_acceptance=False);o=D/'floral-ap3-camellia-parent100-crown-v5-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
