"""Actual parent193 original five legacy branch surfaces and 15 donor source:
local full wood, both fans, actual leaf seats and peer contact."""
import ast,sys,json,hashlib,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_conservative_spatial_hierarchy_v2_dec29 import make_contact
contact=make_contact(conservative_survivors,tri_contact)
from floral_ap3_nonincident_hierarchy_dec29 import make_nonincident
nonincident=make_nonincident(conservative_survivors,tri_contact)
from floral_ap3_camellia_parent72_tertiary_living_v3_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
from floral_ap3_camellia_immutable_graph_replay_dec29 import install
cache,mods=install()
C,H,W,V,F,G,R,host,old,new,mounts,meta,prior,notes=source();used=sorted({i for x in F for i in x});remap={i:j for j,i in enumerate(used)};T=topology(Candidate(list(V[used]),[tuple(remap[i]for i in x)for x in F],(),{},(),{}));print('parent72 corrected actual five tertiary branch source',T,len(new),flush=True);checks=[]
for d in(0,1):
 patch=indexed(V,G,d);oldF=[x for j,x in enumerate(H)if j not in R];outside,t,n0=nonincident(patch,indexed(C,oldF,d),oldF);internal,t2,n1=nonincident(patch,patch,G);area=np.linalg.norm(np.cross(patch[1][:,1]-patch[1][:,0],patch[1][:,2]-patch[1][:,0]),axis=1);wood=indexed(V,F,d);AA={n:indexed(x['points'],x['faces'],d)for n,x in new.items()};rows={}
 for n,x in new.items():
  h,t3=contact(AA[n],wood);allowed=set(x['neck_roles']);axis=mounts[n]['original_axis'];good=[];bad=[]
  for k,fi,vs in h:
   if host[fi]=={axis} and set(vs)<=allowed:good.append((k,fi,vs))
   else:bad.append(dict(wood_axis=sorted(host[fi]),actor_vertices=vs,wood_face=fi))
  rows[n]=dict(intended_contacts=len(good),forbidden_wood_count=len(bad),forbidden_wood_sample=bad[:10],actual_tests=t3,peer_contacts={})
 for a,b in itertools.combinations(AA,2):
  h,t=contact(AA[a],AA[b]);
  if h:rows[a]['peer_contacts'][b]=len(h);rows[b]['peer_contacts'][a]=len(h)
 prior_hits={};prior_leaf_hits={};special={}
 for n,x in prior.items():
  t0=indexed(x['points'],x['faces'],d);hh,_=contact(t0,patch)
  if n=='leaf-2235':
   hh0,_=contact(t0,wood);good=[z for z in hh0 if host[z[1]]=={72} and set(z[2])<=set(range(18))];bad=[z for z in hh0 if not(host[z[1]]=={72} and set(z[2])<=set(range(18)))];peers={}
   for k,y in prior.items():
    if k==n:continue
    zz,_=contact(t0,indexed(y['points'],y['faces'],d))
    if zz:peers[k]=len(zz)
   special=dict(actual_intended_root=len(good),actual_forbidden_wood=len(bad),actual_forbidden_sample=bad[:8],actual_prior_peers=peers,pass_local=bool(good and not bad and not peers and 'hold' not in notes['leaf2235']))
  elif hh:prior_hits[n]=dict(count=len(hh),sample=hh[:8])
  for k,y in AA.items():
   hh,_=contact(t0,y)
   if hh:rows[k]['peer_contacts'][n]=len(hh)
 for n,x in rows.items():x['pass_local']=bool(x['intended_contacts']>0 and not x['forbidden_wood_count'] and not x['peer_contacts'])
 wp=not outside and not internal and not prior_hits and special.get("pass_local",False) and min(area)>1e-13;ok=wp and all(x['pass_local']for x in rows.values());checks.append(dict(diagonal=d,actual_wood_outside_count=len(outside),actual_wood_outside_sample=outside[:10],actual_wood_internal_count=len(internal),actual_wood_internal_sample=internal[:10],actual_min_area=float(min(area)),actual_actor_rows=rows,actual_prior_foliage_patch_hits=prior_hits,actual_leaf2235_true_remount=special,pass_local=bool(ok)));print(d,'wood',wp,'internal',len(internal),'outside',len(outside),'2235',special,'prior hits',list(prior_hits),'new pass',sum(x['pass_local']for x in rows.values()),'held',[(n,x['forbidden_wood_count'],x['peer_contacts'])for n,x in rows.items()if not x['pass_local']],flush=True)
p=dict(scope='Actual parent72 current living sleeve clearance75, contact deflection73 and real material remount2235; full exact root234 wood and all old/new donor contacts, prior source held and unchanged. No native/full canopy/lifecycle acceptance.',previous_world=phash(C),previous_faces=fhash(H),new_world=phash(V),new_faces=fhash(F),actual_topology=T,actual_prior_held_world=phash(W),actual_living_corrections=notes,actual_new_axes=meta,actual_new_mounts=mounts,actual_actors=[dict(name=n,original_world=phash(old[n]['points']),world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']))for n,x in new.items()],checks=checks,actual_predicates=COUNTERS,pass_local=all(x['pass_local']for x in checks),native_acceptance=False);o=D/'floral-ap3-camellia-parent72-tertiary-living-v3-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
