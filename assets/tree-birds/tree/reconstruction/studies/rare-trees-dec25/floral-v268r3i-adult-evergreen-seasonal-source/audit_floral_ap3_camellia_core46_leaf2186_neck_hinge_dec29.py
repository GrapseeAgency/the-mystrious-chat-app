"""Distinct actual leaf2186 parent-only true current ray seat with
biologically oriented intact neck: previous −.35 bearing ray exited
original parent7 face5970 but retained3 mixed-collar contacts. Hold
source original station, true actual ray inset and complete donor,
rotate finite living petiole around that real root center towards
measured parent surface normal. Same original strict contact predicates.
Full all other original185 actors retained including held2397."""
import ast,json,sys,hashlib,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_conservative_spatial_hierarchy_v2_dec29 import make_contact
contact=make_contact(conservative_survivors,tri_contact)
from floral_ap3_camellia_core46_leaf2397_exact_dec29 import source
from floral_ap3_camellia_live_owner_mount_table_dec28 import unit
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load
V,F,groups,first,second,p1,p2,ctx,base=source();cfg,axes,sites,skin,M,org,rotation=ctx;B=len(skin.descriptors)
prior={n:x for g in groups.values()for n,x in g['actors'].items()};prior.update(second);prior.update({n:x for n,x in first.items()if n!='leaf-2186'});assert len(prior)==185
owner=[set(skin.descriptors[i][0]for i in f)if all(i<B for i in f)else set()for f in F];W={d:indexed(V,F,d)for d in(0,1)}
ray=load('floral-ap3-camellia-core23-leaf2186-actual-material-ray-dec29-proof.json','340f7dadeefc19b6ceeaa3dd190a53e4e7f5228ac2bb520dfece1ef88678c7c7');old=load('floral-ap3-camellia-typed-core-pioneer-group1-compact-dec29-proof.json','f99d507c05405932b8ac5ec9192f98857d050e70eaa390feb1ee7696a0d7d9f1')
assert ray['world_sha256']==phash(V)and ray['faces_sha256']==fhash(F)
n='leaf-2186';P=first[n]['points'];lf=first[n]['faces'];root=P[:6].mean(0);m=old['actual_new_mounts'][n]['actual_material_mount'];center=np.asarray(m['actual_center']);rad=np.asarray(m['radial']);b=np.asarray(ray['actual_correction']['true_current_tangent']);r0=next(x for x in ray['actual_current_material_ray_trajectory']if abs(x['angle_rad']+.35)<1e-12);bearing=r0['angle_rad'];hits=r0['actual_ray_exits'];assert all(owner[x['face']]=={7} and x['actual_original_axes']==[7] for x in hits)
def rot(axis,a):
 K=np.array(((0.,-axis[2],axis[1]),(axis[2],0.,-axis[0]),(-axis[1],axis[0],0.)));return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
U=rot(b,bearing);direction=unit(U@rad);r=min(x['distance_m']for x in hits);target=center+direction*(r-m['inset_m']);P0=(P-root)@U.T+target;assert np.max(np.abs(np.linalg.norm(P0-target,axis=1)-np.linalg.norm(P-root,axis=1)))<1e-12
normal=unit(np.mean([unit(np.cross(V[x['triangle'][1]]-V[x['triangle'][0]],V[x['triangle'][2]]-V[x['triangle'][0]]))for x in hits],axis=0))
if normal@direction<0:normal=-normal
tip=P0[12:18].mean(0);axis=unit(np.cross(unit(tip-target),normal));trace=[];selected=None
for k in range(1,15):
 for sign in (1,-1):
  angle=.05*k*sign;Q=(P0-target)@rot(axis,angle).T+target;assert np.max(np.abs(np.linalg.norm(Q-target,axis=1)-np.linalg.norm(P-root,axis=1)))<1e-12 and np.linalg.norm(Q[:6].mean(0)-target)<1e-12
  rr=[]
  for d in(0,1):
   h,_=contact(indexed(Q,lf,d),W[d]);good=[z for z in h if owner[z[1]]=={7}and set(z[2])<=set(range(18))];bad=[z for z in h if not(owner[z[1]]=={7}and set(z[2])<=set(range(18)))];rr.append((len(good),len(bad)))
  trace.append(dict(angle_rad=angle,actual_intended=[x[0]for x in rr],actual_forbidden=[x[1]for x in rr]))
  if all(g and not z for g,z in rr):selected=(angle,Q);break
 if selected:break
print('2186 actual neck anatomical finite hinge',trace[-1],flush=True)
meta=dict(original_axis=7,original_station=old['actual_new_mounts'][n]['original_station'],original_birth=old['actual_new_mounts'][n]['original_birth'],original_scale=old['actual_new_mounts'][n]['original_scale'],original_root_center=root.tolist(),actual_parent_only_ray_root_center=target.tolist(),actual_parent_only_ray_bearing_rad=bearing,actual_source_tangent=b.tolist(),actual_surface_normal=normal.tolist(),actual_hinge_axis=axis.tolist(),trajectory=trace)
if selected:
 angle,Q=selected;first[n]['points']=Q;meta['selected_hinge_rad']=angle;meta['max_delta_m']=float(np.linalg.norm(Q-P,axis=1).max())
else:meta['hold']='No finite anatomically oriented intact petiole at actual parent-only seat cleared previous strict mixed-collar predicate; original source preserved'
checks=[]
for d in(0,1):
 x=indexed(first[n]['points'],lf,d);h,_=contact(x,W[d]);good=[z for z in h if owner[z[1]]=={7}and set(z[2])<=set(range(18))];bad=[z for z in h if not(owner[z[1]]=={7}and set(z[2])<=set(range(18)))];peers={}
 for k,y in prior.items():
  z,_=contact(x,indexed(y['points'],y['faces'],d))
  if z:peers[k]=len(z)
 r=dict(diagonal=d,actual_intended_root=len(good),actual_forbidden_wood=len(bad),actual_forbidden_sample=bad[:8],actual_peer_contacts=peers,pass_local=bool(good and not bad and not peers));checks.append(r);print(r,flush=True)
out=dict(scope='True current pure parent7 material seat then finite biological whole neck hinge, actual original full prior185 peers both diagonals, source shape intact and clocks unchanged. No native/life or art claim.',world_sha256=phash(V),faces_sha256=fhash(F),actual_correction=meta,actual_actor=dict(name=n,old_world=phash(P),world_sha256=phash(first[n]['points']),faces_sha256=fhash(lf)),checks=checks,pass_local=all(x['pass_local']for x in checks))
o=D/'floral-ap3-camellia-core46-leaf2186-neck-hinge-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),out['pass_local'],flush=True)
