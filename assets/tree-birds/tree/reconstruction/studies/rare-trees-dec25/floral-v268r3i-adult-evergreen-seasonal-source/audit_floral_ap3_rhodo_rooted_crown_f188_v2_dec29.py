"""Exact root/crown independent composition and cross-changed material,
plus actual root patch clearance versus 42 unchanged leaf actors."""
import ast,json,sys,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_rhodo_rooted_crown_f188_v2_dec29 import source
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
from floral_ap3_camellia_immutable_graph_replay_dec29 import install
cache,mods=install();from floral_ap3_camellia_immutable_skin_replay_dec29 import install as install_skin
skin=install_skin();from floral_ap3_rhodo_immutable_position_replay_dec29 import install as install_pos
pos=install_pos();V,H,R,C,A,m,original=source();m["exact_graph_cache"]=cache.cache_info()._asdict();m["exact_skin_cache"]=skin;m["exact_position_cache"]=pos;used=sorted({i for x in H for i in x});remap={i:j for j,i in enumerate(used)};T=topology(Candidate(list(V[used]),[tuple(remap[i]for i in x)for x in H],(),{},(),{}));print('actual combined source',T,len(R),len(C),len(A),flush=True);checks=[]
for d in (0,1):
 r=indexed(V,R,d);c=indexed(V,C,d);h,t=contact(r,c);bad=[(k,j,vs)for k,j,vs in h if not set(vs)&set(C[j])];rows={};removed=indexed(original,m['actual_original_root_removed_faces'],d)
 for n,x in A.items():
  actor=indexed(x['points'],x['faces'],d);h,t0=contact(actor,r);hh,t1=contact(actor,removed);rows[n]=dict(actual_hits=len(h)+len(hh),actual_tests=t0+t1)
 ok=not bad and all(not x['actual_hits']for x in rows.values());checks.append(dict(diagonal=d,actual_root_crown_cross_contacts=len(bad),actual_cross_sample=bad[:10],actual_cross_tests=t,actual_donor_rows=rows,pass_local=bool(ok)));print(d,ok,len(bad),sum(q['actual_hits']for q in rows.values()),flush=True)
p=dict(scope='Actual f188 same rooted tree, original roots5/6 plus six crown branches and ten actual leaf donors. Both separately qualified source patches unchanged; explicit changed-source cross tests. Other original legacy/remaining canopy/growth/native held.',world_sha256=phash(V),faces_sha256=fhash(H),actual_topology=T,actual_root_patch_faces=len(R),actual_crown_patch_faces=len(C),actual_actors=[dict(name=n,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']))for n,x in A.items()],actual_source=m,checks=checks,actual_predicates=COUNTERS,pass_local=all(x['pass_local']for x in checks),native_acceptance=False);o=D/'floral-ap3-rhodo-rooted-crown-v2-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
