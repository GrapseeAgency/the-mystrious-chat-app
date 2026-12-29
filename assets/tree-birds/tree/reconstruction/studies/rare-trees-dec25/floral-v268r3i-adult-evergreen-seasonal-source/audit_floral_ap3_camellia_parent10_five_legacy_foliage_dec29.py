"""Actual five original Cam branch group with the exact 21 original local
foliage donors. Both actual fan checks on full coherent stock wood, and
all unordered 210 local donor peer pairs per diagonal; unchanged original
contact predicates and bounded conservative reject-only acceleration.
Other original foliage/legacy/native/temporal remain held."""
import ast,sys,json,hashlib,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';assert hashlib.sha256(a.read_bytes()).hexdigest()=='1c4929b0b0fd93416989253c27b618e6144a08422e5fdeab3c3fb368442b338d';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_camellia_parent10_five_legacy_foliage_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
V,F,host,old,new,mounts=source();assert len(old)==len(new)==21;print('actual 21 original donor receipts exact and coherent wood',phash(V),flush=True);checks=[]
for d in(0,1):
 wood=indexed(V,F,d);A={n:indexed(x['points'],x['faces'],d)for n,x in new.items()};rows={}
 for n,x in new.items():
  h,t=contact(A[n],wood);allowed=set(x['neck_roles']);axis=mounts[n]['original_axis'];intended=[];bad=[]
  for k,f,vs in h:
   if host[f]==axis and set(vs)<=allowed:intended.append((k,f,vs))
   else:bad.append(dict(actor_triangle=k,wood_face=f,wood_axis=host[f],actor_vertices=vs))
  rows[n]=dict(actual_wood_tests=t,intended_contacts=len(intended),forbidden_wood_count=len(bad),forbidden_wood_sample=bad[:10],peer_contacts={});print(d,n,'intended',len(intended),'bad',len(bad),flush=True)
 # Physical pair contact is symmetric. Evaluate unordered actual pair once
 # using unchanged broadphase and conservative filter+scalar SAT; same
 # collision reported to both observed actor records, no pair skipped.
 for a,b in itertools.combinations(A,2):
  h,t=contact(A[a],A[b]);
  if h:rows[a]['peer_contacts'][b]=len(h);rows[b]['peer_contacts'][a]=len(h)
 for n,x in rows.items():x['pass_local']=bool(x['intended_contacts']>0 and not x['forbidden_wood_count']and not x['peer_contacts'])
 checks.append(dict(diagonal=d,actual_peer_pairs=210,actors=rows,pass_local=all(x['pass_local']for x in rows.values())));print('diag',d,'pass',checks[-1]['pass_local'],'held',[(n,x['forbidden_wood_count'],x['peer_contacts'])for n,x in rows.items()if not x['pass_local']],flush=True)
p=dict(scope='Actual original Cam f188 parent10 five legacy branches and all 21 original local donor actors (20 pioneers + terminal woody donor). Original actor identities/shapes and birth/scale unchanged except physical perimeter/neck seat. Complete coherent current wood and all local peer pairs, remaining 288 original actors/legacy/native/whole life held.',wood_sha256=phash(V),faces_sha256=fhash(F),actual_mounts=mounts,actual_actor_rows=[dict(name=n,original=phash(old[n]['points']),new=phash(x['points']),faces=fhash(x['faces']))for n,x in new.items()],actual_predicate_counts=COUNTERS,checks=checks,pass_local=all(x['pass_local']for x in checks),native_acceptance=False);o=D/'floral-ap3-camellia-parent10-five-legacy-foliage-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
