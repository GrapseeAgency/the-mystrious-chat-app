"""Actual combined Cam f85 root2+3 coherent young underground roots.
Root2 exact qualified source retained; root3 material/active source
geometry and combined peer/core both fans checked against unchanged
actual prior root2 wood. Other roots and temporal/native remain held."""
import ast,collections,sys,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_camellia_root23_basal_meridian_sleeve_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
W,F,V,H,m2,m3,detail=source();used=sorted({i for x in H for i in x});remap={i:j for j,i in enumerate(used)};T=topology(Candidate(list(V[used]),[tuple(remap[i]for i in x)for x in H],(),{},(),{}));print('combined root2/3 complete source topology',T,'root3 growth span',m3['actual_root3_physical_active_path_span_m'],flush=True)
key=lambda P,f:tuple(tuple(P[j])for j in f);Af=collections.Counter(key(W,f)for f in F);Bf=collections.Counter(key(V,f)for f in H);common=Af&Bf
def split(P,F):
 seen=collections.Counter();patch=[];outside=[]
 for f in F:
  k=key(P,f);seen[k]+=1
  if seen[k]<=common[k]:outside.append(f)
  else:patch.append(f)
 return patch,outside
A,AO=split(W,F);B,BO=split(V,H);assert len(AO)==len(BO)==sum(common.values());checks=[]
for d in(0,1):
 def test(P,G,O):
  a=indexed(P,G,d);b=indexed(P,O,d);h,t=contact(a,b);bad=[(k,j,vs)for k,j,vs in h if not(set(vs)&set(O[j]))];h2,t2=contact(a,a);peer=[(k,j,vs)for k,j,vs in h2 if not(set(vs)&set(G[j]))];area=np.linalg.norm(np.cross(a[1][:,1]-a[1][:,0],a[1][:,2]-a[1][:,0]),axis=1);return bad,peer,t+t2,float(min(area))
 ao,ab,at,aa=test(W,A,AO);bo,bb,bt,ba=test(V,B,BO);ok=not bo and not bb and ba>1e-13;checks.append(dict(diagonal=d,actual_old_outside_count=len(ao),actual_new_outside_count=len(bo),actual_new_internal_pairs=len(bb),actual_old_internal_pairs=len(ab),actual_new_outside_sample=bo[:10],actual_new_internal_sample=bb[:10],actual_min_area_m2=ba,actual_pair_tests=at+bt,pass_local=bool(ok)));print(d,'pass',ok,'outside',len(ao),len(bo),'self',len(ab),len(bb),flush=True)
p=dict(scope='Actual combined Cam f85 original roots2+3, root2 exact prior source, root3 real current elliptical aperture and physical active underground path, original true grade/clock/radii. Other roots, longitudinal temporal aperture qualification and adult crown/native remain separate.',root2=m2,root3=m3,actual_root3_external_clearance=detail,previous_world=phash(W),previous_faces=fhash(F),new_world=phash(V),new_faces=fhash(H),actual_topology=T,actual_predicate_counts=COUNTERS,checks=checks,pass_local=all(x['pass_local']for x in checks),native_acceptance=False);o=D/'floral-ap3-camellia-root23-basal-meridian-sleeve-f85-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
