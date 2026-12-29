"""Actual original main living leader pioneer foliage: exact physically
mounted current donor changes checked against full typed rooted wood
and previous114 actors plus every new peer. No removal/retirement."""
import ast,json,sys,hashlib,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_conservative_spatial_hierarchy_v2_dec29 import make_contact
contact=make_contact(conservative_survivors,tri_contact)
from floral_ap3_camellia_crown_remaining_juvenile18_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
V,F,groups,old,new,detail,skin=source();prior={n:x for g in groups.values()for n,x in g['actors'].items()};assert len(prior)==226 and set(prior).isdisjoint(new);checks=[];B=len(skin.descriptors)
# Original axis0 host is legitimate only on all-original axis0 material
# faces, not newly appended wood or a different child collar.
owner=[set(skin.descriptors[i][0]for i in f)if all(i<B for i in f)else set()for f in F]
print('actual remaining juvenile 18 original foliage source',len(new),flush=True)
for d in (0,1):
 wood=indexed(V,F,d);A={n:indexed(x['points'],x['faces'],d)for n,x in new.items()};P={n:indexed(x['points'],x['faces'],d)for n,x in prior.items()};rows={}
 for n,x in A.items():
  h,t=contact(x,wood);root=set(new[n]['neck_roles']);good=[z for z in h if owner[z[1]]=={detail[n]["original_axis"]}and set(z[2])<=root];bad=[z for z in h if not(owner[z[1]]=={detail[n]["original_axis"]}and set(z[2])<=root)];peers={}
  for m,y in P.items():
   q,_=contact(x,y)
   if q:peers[m]=len(q)
  rows[n]=dict(actual_intended_root=len(good),actual_forbidden_wood=len(bad),actual_forbidden_sample=bad[:8],actual_prior_peer_contacts=peers,actual_new_peer_contacts={})
 for n,m in itertools.combinations(A,2):
  h,_=contact(A[n],A[m])
  if h:rows[n]['actual_new_peer_contacts'][m]=len(h);rows[m]['actual_new_peer_contacts'][n]=len(h)
 for n,x in rows.items():x['pass_local']=bool(x['actual_intended_root']and not x['actual_forbidden_wood']and not x['actual_prior_peer_contacts']and not x['actual_new_peer_contacts'])
 checks.append(dict(diagonal=d,actual_actor_rows=rows,pass_local=all(x['pass_local']for x in rows.values())));print(d,'pass',sum(x['pass_local']for x in rows.values()),'held',[(n,x['actual_forbidden_wood'],x['actual_prior_peer_contacts'],x['actual_new_peer_contacts'])for n,x in rows.items()if not x['pass_local']],flush=True)
p=dict(scope='Actual remaining original actual pioneer and woody evergreen sprigs on original existing stem and juvenile branches at same source stations and physical material rings, intact donors, full prior rooted225 plus original held2186 wood/peer and new peers; any holds retained, not whole stage/native claim.',world_sha256=phash(V),faces_sha256=fhash(F),actual_new_mounts=detail,actual_actors=[dict(name=n,original_world=phash(old[n]['points']),world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']))for n,x in new.items()],checks=checks,pass_local=len(new)==len(old) and all(x['pass_local']for x in checks));o=D/'floral-ap3-camellia-crown-remaining-juvenile18-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
