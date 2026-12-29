"""Identify actual donor member and material face contacted in independent
qualified parent71 and parent8 source, not repeat entire held composition."""
import ast,json,sys,hashlib,bisect
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_conservative_spatial_hierarchy_v2_dec29 import make_contact
from floral_ap3_rhodo_parent71_axis2779_only_source_dec29 import source as P71
from floral_ap3_rhodo_parent8_living_crown_v10_dec29 import source as P8
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_camellia_immutable_graph_replay_dec29 import install
cache,_=install()
from floral_ap3_camellia_immutable_skin_replay_dec29 import install as install_skin
install_skin()
from floral_ap3_rhodo_immutable_position_replay_dec29 import install as install_pos
install_pos()
from floral_ap3_nonincident_hierarchy_dec29 import make_nonincident
nonincident=make_nonincident(conservative_survivors,tri_contact)
C,H,V,F,G,R,host,old,new,mounts,meta,changed,detail=P71();p=json.load(open(D/'floral-ap3-rhodo-parent71-crown-v1-f188-dec29-proof.json'));assert fhash(F)==p['new_faces']
C0,H0,V0,F0,G0,R0,host0,old0,new0,mounts0,meta0=P8();q=json.load(open(D/'floral-ap3-rhodo-parent8-crown-v10-f188-dec29-proof.json'));assert phash(V0)==q['new_world'] and fhash(F0)==q['new_faces'];assert np.array_equal(C,C0)and H==H0
# Distinct local change-only check (prior local qualified geometry
# exact except changed axis2779 and leaf2356). No full rooted rerun.
changed_faces=[x for x in F if changed.intersection(x)];unchanged_faces=[x for x in F if not changed.intersection(x)];assert changed_faces
contact=make_contact(conservative_survivors,tri_contact);rows=[]
for d in (0,1):
 x=indexed(V,changed_faces,d);h,t,n=nonincident(x,indexed(V,unchanged_faces,d),unchanged_faces);hh,t2,n2=nonincident(x,x,changed_faces)
 a=indexed(V,G,d);b=indexed(V0,G0,d)
 # Independent source vertices appended after raw base must be
 # remapped so unrelated patch indices cannot look topologically shared.
 shift=len(V)-len(C);G0r=[tuple(i if i<len(C)else i+shift for i in f)for f in G0];W=np.concatenate((V,V0[len(C):]));br=indexed(W,G0r,d);cross,t3=contact(a,br);cross=[(k,j,vs)for k,j,vs in cross if not set(vs)&set(G0r[j])]
 wood=indexed(V,F,d);AA={n:indexed(y['points'],y['faces'],d)for n,y in new.items()};BB={n:indexed(y['points'],y['faces'],d)for n,y in new0.items()};target=AA['leaf-2356'];hits,t4=contact(target,wood);allowed=set(new['leaf-2356']['neck_roles']);intended=[v for v in hits if host[v[1]]==71 and set(v[2])<=allowed];bad=[v for v in hits if not(host[v[1]]==71 and set(v[2])<=allowed)];prior_wood,t5=contact(target,br);peers={}
 for n,y in {**AA,**BB}.items():
  if n=='leaf-2356':continue
  z,_=contact(target,y)
  if z:peers[n]=len(z)
 other_wood={}
 for n,y in {**AA,**BB}.items():
  if n=='leaf-2356':continue
  z,_=contact(y,x)
  if z:other_wood[n]=len(z)
 # all other new actors unchanged from local/cross pass; changed
 # branch vs earlier donor and old/new local donors separately checked.
 woodok=not h and not hh and not cross and not other_wood;ok=woodok and bool(intended)and not bad and not prior_wood and not peers
 rows.append(dict(diagonal=d,changed_wood_internal=len(hh),changed_wood_external=len(h),changed_wood_external_sample=h[:8],actual_cross_wood_hits=len(cross),actual_cross_wood_sample=cross[:8],leaf2356_intended=len(intended),leaf2356_forbidden_local=len(bad),leaf2356_forbidden_local_sample=bad[:8],leaf2356_prior_wood=len(prior_wood),leaf2356_prior_wood_sample=prior_wood[:8],leaf2356_peers=peers,actual_changed_wood_other_leaf_hits=other_wood,pass_axis2779_wood_only=bool(woodok),pass_local=bool(ok)))
 print(rows[-1],flush=True)
p=dict(scope='Actual contact-deflected parent71 axis2779 against prior immutable parent8 axis10 and actual leaf2356 member2, local two-group source differential only; full rooted cross and native held.',new_world=phash(V),new_faces=fhash(F),actual_source=detail,pass_axis2779_wood_only=all(r["pass_axis2779_wood_only"]for r in rows),actual_actors=[dict(name=n,world_sha256=phash(y['points']),faces_sha256=fhash(y['faces']))for n,y in new.items()],actual_changed_vertices=len(changed),checks=rows,pass_local=all(r['pass_local']for r in rows));o=D/'floral-ap3-rhodo-parent71-axis2779-only-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
