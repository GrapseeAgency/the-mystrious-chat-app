"""Actual Cam f85 new root2 elliptical current material aperture source.
Exact source topology and previous/new changed-contact comparison against
unchanged original outside material, both true fans. Other root holds and
full lifecycle/native remain untouched."""
import ast,collections,sys,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_camellia_root2_developmental_material_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
W,F,Z,H,meta=source();used=sorted({i for f in H for i in f});remap={i:j for j,i in enumerate(used)};T=topology(Candidate(list(Z[used]),[tuple(remap[i]for i in f)for f in H],(),{},(),{}));print('true root2 material topology',T,'actual footprint cells',len(meta['actual_root_material_keys']),flush=True)
key=lambda P,f:tuple(tuple(P[j])for j in f);Af=collections.Counter(key(W,f)for f in F);Bf=collections.Counter(key(Z,f)for f in H);common=Af&Bf
def split(P,F):
 seen=collections.Counter();patch=[];outside=[]
 for f in F:
  k=key(P,f);seen[k]+=1
  if seen[k]<=common[k]:outside.append(f)
  else:patch.append(f)
 return patch,outside
A,AO=split(W,F);B,BO=split(Z,H);assert len(AO)==len(BO)==sum(common.values());checks=[]
for d in(0,1):
 def test(P,G,O):
  a=indexed(P,G,d);b=indexed(P,O,d);h,t=contact(a,b);bad={key(P,O[j])for k,j,vs in h if not(set(vs)&set(O[j]))};h2,t2=contact(a,a);peer=[(k,j,vs)for k,j,vs in h2 if not(set(vs)&set(G[j]))];return bad,len(peer),t+t2
 ao,ab,at=test(W,A,AO);bo,bb,bt=test(Z,B,BO);ok=not(bo-ao)and bb<=ab;checks.append(dict(diagonal=d,actual_old_outside_count=len(ao),actual_new_outside_count=len(bo),actual_new_outside=len(bo-ao),actual_old_patch_internal_pairs=ab,actual_new_patch_internal_pairs=bb,actual_pair_tests=at+bt,pass_local=bool(ok)));print(d,'pass',ok,'new outside',len(bo-ao),'self',ab,bb,flush=True)
p=dict(scope='Actual original f85 Cam root2 current elliptical structural neck with restored exact parent material. Original other source geometry exact, root3/4/6 and prior combined holds unchanged, no native/continuous acceptance.',meta=meta,old_world=phash(W),old_faces=fhash(F),new_world=phash(Z),new_faces=fhash(H),actual_topology=T,actual_predicate_counts=COUNTERS,checks=checks,pass_local=all(x['pass_local']for x in checks),native_acceptance=False);o=D/'floral-ap3-camellia-root2-developmental-material-f85-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
