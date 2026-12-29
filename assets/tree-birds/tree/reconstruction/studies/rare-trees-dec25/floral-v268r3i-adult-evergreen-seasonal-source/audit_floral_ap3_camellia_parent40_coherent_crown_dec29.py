"""Actual larger Camellia f188 two original branch groups, 42 original
local donors. New five physical patches versus complete prior qualified
wood and each other, prior21 against removed/new wood, new21 all wood and
each other + all21 prior peers. Both true fans, original scalar SAT plus
conservative reject-only method; other original crown/native/life held."""
import ast,sys,json,hashlib,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';assert hashlib.sha256(a.read_bytes()).hexdigest()=='1c4929b0b0fd93416989253c27b618e6144a08422e5fdeab3c3fb368442b338d';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_camellia_parent40_coherent_crown_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
C,H,V,F,G,R,host,A,old,new,mounts,meta=source();used=sorted({i for x in F for i in x});remap={i:j for j,i in enumerate(used)};T=topology(Candidate(list(V[used]),[tuple(remap[i]for i in x)for x in F],(),{},(),{}));print('actual Cam combined ten original branches and 42 donor actors',T,'new material cells',len(R),flush=True);checks=[]
for d in(0,1):
 patch=indexed(V,G,d);oldF=[x for j,x in enumerate(H)if j not in R];oldW=indexed(C,oldF,d);h,t=contact(patch,oldW);outside=[(k,f,vs)for k,f,vs in h if not set(vs)&set(oldF[f])];h,t2=contact(patch,patch);selfpeer=[(k,f,vs)for k,f,vs in h if not set(vs)&set(G[f])];area=np.linalg.norm(np.cross(patch[1][:,1]-patch[1][:,0],patch[1][:,2]-patch[1][:,0]),axis=1);old_removed=indexed(C,[H[i]for i in sorted(R)],d);wood=indexed(V,F,d);AA={n:indexed(x['points'],x['faces'],d)for n,x in {**A,**new}.items()};old_rows={};rows={}
 for n in A:
  h,t3=contact(AA[n],patch);h0,t0=contact(AA[n],old_removed);old_rows[n]=dict(new_patch_hits=len(h),removed_parent_hits=len(h0),actual_tests=t3+t0)
 for n,x in new.items():
  h,t3=contact(AA[n],wood);allowed=set(x['neck_roles']);axis=mounts[n]['original_axis'];good=[];bad=[]
  for k,fi,vs in h:
   if host[fi]==axis and set(vs)<=allowed:good.append((k,fi,vs))
   else:bad.append(dict(wood_axis=host[fi],actor_vertices=vs,wood_face=fi))
  rows[n]=dict(intended_contacts=len(good),forbidden_wood_count=len(bad),forbidden_wood_sample=bad[:10],actual_tests=t3,peer_contacts={})
 for a,b in itertools.combinations(AA,2):
  if a in A and b in A:continue
  h,t=contact(AA[a],AA[b]);
  if h:
   if a in new:rows[a]['peer_contacts'][b]=len(h)
   if b in new:rows[b]['peer_contacts'][a]=len(h)
 for n,x in rows.items():x['pass_local']=bool(x['intended_contacts']>0 and not x['forbidden_wood_count']and not x['peer_contacts'])
 wp=not outside and not selfpeer and min(area)>1e-13;op=all(not x['new_patch_hits']and not x['removed_parent_hits']for x in old_rows.values());ok=wp and op and all(x['pass_local']for x in rows.values());checks.append(dict(diagonal=d,wood_patch_pass=bool(wp),actual_wood_outside_count=len(outside),actual_wood_internal_count=len(selfpeer),actual_min_area=float(min(area)),prior21_preserved=op,prior21_actor_checks=old_rows,new21_actor_rows=rows,pass_local=bool(ok)));print(d,'wood',wp,'prior21',op,'new pass',sum(x['pass_local']for x in rows.values()),'held',[(n,x['forbidden_wood_count'],x['peer_contacts'])for n,x in rows.items()if not x['pass_local']],flush=True)
p=dict(scope='Actual Cam f188 two original groups parent10+40, ten legacy child source geometries and 42 original local actors. Previous parent10 21 donors unchanged exact verified, new parent40 source branch clocks/radii and 21 original donor identities. Remaining 267 original actors/legacy and native/whole life held',actual_new_axes=meta,previous_wood=phash(C),previous_faces=fhash(H),new_wood=phash(V),new_faces=fhash(F),actual_new_mounts=mounts,actual_actors=[dict(name=n,original=phash(old[n]['points'])if n in old else None,current=phash(x['points']),faces=fhash(x['faces']))for n,x in {**A,**new}.items()],actual_topology=T,actual_predicate_counts=COUNTERS,checks=checks,pass_local=all(x['pass_local']for x in checks),native_acceptance=False);o=D/'floral-ap3-camellia-parent40-coherent-crown-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
