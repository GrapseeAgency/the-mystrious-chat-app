"""Actual f145 qualified source + additional axillary geometry, both quad
triangulations. Complete same-date existing actors tested for new surfaces;
no native launch, no full-life claim. Only intended local new petiole root
contacts are excluded; all new leaf-lamina / parent wood / peer contacts held."""
import ast,json,hashlib,sys,collections
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in {'triangles','tri_contact','patch_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
from floral_ap3_camellia_axillary_lateral_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
W,F,A,V,G,fid,N,meta=source();allF=[f for j,f in enumerate(F)if j!=fid]+G;assert np.array_equal(W,V[:len(W)])
T=topology(Candidate(list(V),allF,(),{},(),{}));print('complete source actor identities',len(A),'topology',T,flush=True)
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def arrays(P,F,d):
 ii=np.array([t for f in F for t in triangles(f,d)],dtype=np.int32);return ii,np.asarray(P)[ii]
def contacts(P,F,Q,H,d,own=False):
 ii,x=arrays(P,F,d);jj,y=arrays(Q,H,d);lo=y.min(1);hi=y.max(1);ct=[];tests=0
 for k,t in enumerate(x):
  possibles=np.flatnonzero(np.all(hi>=t.min(0)-1e-10,axis=1)&np.all(lo<=t.max(0)+1e-10,axis=1));
  for z in possibles:
   tests+=1
   if tri_contact(t,y[z]):ct.append((k,int(z),bool(max(ii[k])<18)))
 return dict(tests=tests,pairs=len(ct),actual_root_petiole_hits=sum(x[2]for x in ct),nonroot_hits=sum(not x[2]for x in ct),sample=ct[:12])
checks=[]
for d in (0,1):
 w=patch_contact(V,G,[(j,f)for j,f in enumerate(F)if j!=fid],d);newwood=V;actorhits={}
 # Use exact small branch-only local point remap to avoid false root-petiole labels.
 for name,z in A.items():
  a=contacts(z['points'],z['faces'],V,G,d)
  if a['pairs']:actorhits[name]=a
 newrows={}
 for name,z in N.items():
  a=contacts(z['points'],z['faces'],W,[f for j,f in enumerate(F)if j!=fid],d);b=contacts(z['points'],z['faces'],V,G,d);peers={}
  for nm,q in {**A,**{n:x for n,x in N.items()if n!=name}}.items():
   h=contacts(z['points'],z['faces'],q['points'],q['faces'],d)
   if h['pairs']:peers[nm]=h
  newrows[name]=dict(original_wood=a,new_shoot_wood=b,peers=peers,pass_local=bool(not a['pairs']and b['actual_root_petiole_hits']>0 and not b['nonroot_hits']and not peers))
 check=bool(not w['outside_face_contact_ids']and not w['self_contacts']and not actorhits and all(x['pass_local']for x in newrows.values()));checks.append(dict(diagonal=d,branch_contact=w,original_actor_hits=actorhits,new_leaf_checks=newrows,pass_local=check));print('diagonal',d,'pass',check,'wood',w,'actors',list(actorhits),'leaves',[(n,x['pass_local'])for n,x in newrows.items()],flush=True)
receipt=dict(scope='Actual source f145 new axillary lateral attached to existing real leaf station; original actors and points exact. New development clocks not historical claims. No native or continuous growth acceptance.',meta=meta,original_actor_count=len(A),original_world_sha256=phash(W),original_faces_sha256=fhash(F),new_world_sha256=phash(V),new_faces_sha256=fhash(allF),new_actor_hashes={n:dict(points=phash(z['points']),faces=fhash(z['faces']))for n,z in N.items()},actual_topology=T,checks=checks,pass_local=all(x['pass_local']for x in checks),native_acceptance=False,source_sha256=hashfile(D/'floral_ap3_camellia_axillary_lateral_dec29.py'))
o=D/'floral-ap3-camellia-axillary-lateral-f145-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(hashfile(o),receipt['pass_local'],flush=True)
