"""Qualified f85 exact topology, fixed material identity evaluation f92.
Held if finite material support or true geometry fails; not native."""
import ast,collections,json,sys,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_camellia_root23_temporal_material_v2_dec29 import source,context
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
ctx=context();f=92;W,F,V,H,m=source(f,ctx);later=json.load(open(D/'floral-ap3-camellia-root23-temporal-material-v2-f100-dec29-proof.json'));assert later['pass_local'] and later['actual_faces']==fhash(H);after=later['actual_developmental_material']['actual_root_clocks'];assert all(q['actual_f85_reference_max_radius_m']<=q['actual_current_max_radius_m']<=old['actual_current_max_radius_m'] and q['actual_root_front']<=old['actual_root_front'] and q['clock']==old['clock']for q,old in zip(m['actual_root_clocks'],after));m['actual_later_f100_checkpoint_sha256']=hashlib.sha256((D/'floral-ap3-camellia-root23-temporal-material-v2-f100-dec29-proof.json').read_bytes()).hexdigest();print('actual temporal roots',f,m,flush=True)
key=lambda P,f:tuple(tuple(P[j])for j in f);common=collections.Counter(key(W,f)for f in F)&collections.Counter(key(V,f)for f in H)
def split(P,F):
 seen=collections.Counter();patch=[];outside=[]
 for f in F:
  k=key(P,f);seen[k]+=1
  if seen[k]<=common[k]:outside.append(f)
  else:patch.append(f)
 return patch,outside
B,O=split(V,H);checks=[]
for d in(0,1):
 a=indexed(V,B,d);b=indexed(V,O,d);h,t=contact(a,b);bad=[(k,j,vs)for k,j,vs in h if not(set(vs)&set(O[j]))];h2,t2=contact(a,a);peer=[(k,j,vs)for k,j,vs in h2 if not(set(vs)&set(B[j]))];area=np.linalg.norm(np.cross(a[1][:,1]-a[1][:,0],a[1][:,2]-a[1][:,0]),axis=1);ok=not bad and not peer and min(area)>1e-13;checks.append(dict(diagonal=d,actual_new_outside_count=len(bad),actual_new_internal_pairs=len(peer),actual_new_outside_sample=bad[:10],actual_new_internal_sample=peer[:10],actual_min_area_m2=float(min(area)),actual_pair_tests=t+t2,pass_local=bool(ok)));print(d,ok,len(bad),len(peer),flush=True)
p=dict(frame=f,exact_f85_qualified_world=phash(ctx[0]),exact_f85_qualified_faces=fhash(ctx[1]),actual_world=phash(V),actual_faces=fhash(H),actual_developmental_material=m,checks=checks,actual_predicates=COUNTERS,pass_local=all(x['pass_local']for x in checks),native_acceptance=False);o=D/'floral-ap3-camellia-root23-temporal-material-v2-f92-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
