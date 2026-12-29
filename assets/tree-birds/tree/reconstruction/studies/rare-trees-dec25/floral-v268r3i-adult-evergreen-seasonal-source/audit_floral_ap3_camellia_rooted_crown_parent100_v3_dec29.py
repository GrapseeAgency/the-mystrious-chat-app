"""Cross composition only: carry old exact independent root/crown and
parent100 qualifications, check every changed face and old/new donor peer."""
import ast,json,sys,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_conservative_spatial_hierarchy_v2_dec29 import make_contact
contact=make_contact(conservative_survivors,tri_contact)
from floral_ap3_camellia_rooted_crown_parent100_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
from floral_ap3_camellia_immutable_graph_replay_dec29 import install
cache,patched=install();from floral_ap3_camellia_immutable_crown_context_dec29 import install as install_crown
crown_cache,crown_modules=install_crown();from floral_ap3_camellia_immutable_skin_replay_dec29 import install as install_skin
skin_cache=install_skin();V,H,R,C,G,A,B,removed,m=source();m['actual_graph_replay_cache']=cache.cache_info()._asdict();m['actual_graph_alias_modules']=patched;m['actual_crown_context_replay_cache']=crown_cache.cache_info()._asdict();m['actual_crown_context_alias_modules']=crown_modules;m['actual_exact_skin_constructor_cache']=skin_cache;used=sorted({i for x in H for i in x});remap={i:j for j,i in enumerate(used)};T=topology(Candidate(list(V[used]),[tuple(remap[i]for i in x)for x in H],(),{},(),{}));print('actual combined broader rooted source',T,len(G),len(A),len(B),flush=True);checks=[]
for d in(0,1):
 old=R+C;r=indexed(V,old,d);c=indexed(V,G,d);h,t=contact(c,r);bad=[(k,j,vs)for k,j,vs in h if not set(vs)&set(old[j])];gone=indexed(V,removed,d);AA={n:indexed(x['points'],x['faces'],d)for n,x in A.items()};BB={n:indexed(x['points'],x['faces'],d)for n,x in B.items()};rows={}
 for n,x in AA.items():
  h,t0=contact(x,c);hh,t1=contact(x,gone);rows[n]=dict(new_patch_hits=len(h),removed_material_hits=len(hh),actual_tests=t0+t1)
 newer={}
 for n,x in BB.items():
  h,t0=contact(x,r);peers={};tests=t0
  for oldname,y in AA.items():
   hh,t1=contact(x,y);tests+=t1
   if hh:peers[oldname]=len(hh)
  newer[n]=dict(prior_changed_wood_hits=len(h),actual_tests=tests,actual_prior_peer_contacts=peers)
 ok=not bad and all(not x['new_patch_hits']and not x['removed_material_hits']for x in rows.values())and all(not x['prior_changed_wood_hits']and not x['actual_prior_peer_contacts']for x in newer.values());checks.append(dict(diagonal=d,actual_cross_wood_hits=len(bad),actual_cross_wood_sample=bad[:10],actual_cross_wood_tests=t,actual_old_actor_rows=rows,actual_new_actor_rows=newer,pass_local=bool(ok)));print(d,ok,len(bad),[(n,x)for n,x in rows.items()if x['new_patch_hits']or x['removed_material_hits']],[(n,x)for n,x in newer.items()if x['prior_changed_wood_hits']or x['actual_prior_peer_contacts']],flush=True)
p=dict(scope='Actual same Camellia f188 rooted crown: roots2/3 + original 18 branch patches + 80 real leaf donor identities. Prior exact independent qualification and cross checks, remaining 229 leaf donors/legacy/lifecycle/native held.',world_sha256=phash(V),faces_sha256=fhash(H),actual_topology=T,actual_actors=[dict(name=n,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']))for n,x in {**A,**B}.items()],actual_source=m,checks=checks,actual_predicates=COUNTERS,pass_local=all(x['pass_local']for x in checks),native_acceptance=False);o=D/'floral-ap3-camellia-rooted-crown-parent100-v3-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
