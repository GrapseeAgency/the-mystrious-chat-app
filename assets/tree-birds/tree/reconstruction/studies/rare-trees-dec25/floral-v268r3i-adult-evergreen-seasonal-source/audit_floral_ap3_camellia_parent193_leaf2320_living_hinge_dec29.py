"""Actual Camellia pioneer2320 contact with older bole223: same original
root center, complete intact leaf shape, physiological finite hinge in
actual outward material direction. Independent previous14 and wood exact."""
import ast,sys,json,hashlib,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_conservative_spatial_hierarchy_v2_dec29 import make_contact
contact=make_contact(conservative_survivors,tri_contact)
from floral_ap3_camellia_parent193_crown_source_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_camellia_live_owner_mount_table_dec28 import unit
C,H,V,F,G,R,host,old,new,mounts,meta=source();p=json.load(open(D/'floral-ap3-camellia-parent193-crown-v1-f188-dec29-proof.json'));assert phash(V)==p['new_world']and fhash(F)==p['new_faces'];by={x['name']:x for x in p['actual_actors']};assert all(phash(x['points'])==by[n]['world_sha256']and fhash(x['faces'])==by[n]['faces_sha256']for n,x in new.items());assert all(c['actual_wood_internal_count']==c['actual_wood_outside_count']==0 and sum(x['pass_local']for x in c['actual_actor_rows'].values())==14 for c in p['checks'])
n='leaf-2320';P=new[n]['points'];lf=new[n]['faces'];root=set(new[n]['neck_roles']);assert root==set(range(18));base=P[:6].mean(0);petiole=P[12:18].mean(0);samples=[x for c in p['checks']for x in c['actual_actor_rows'][n]['forbidden_wood_sample']];assert all(x['wood_axis']==223 and not set(x['actor_vertices'])<=root for x in samples)
faces=sorted({x['wood_face']for x in samples});normals=[];obstacle=[]
for j in faces:
 x=V[list(F[j])];normals.append(unit(np.cross(x[1]-x[0],x[2]-x[0])));obstacle.append(x.mean(0))
 N=unit(np.mean(normals,axis=0))
obs=np.mean(obstacle,axis=0);N=unit(np.mean(normals,axis=0))
# Choose true outward sign from fixed seat, not an arbitrary world axis.
if (base-obs)@N<0:N=-N
X=unit(petiole-base);axis=unit(np.cross(X,N));assert np.linalg.norm(axis)>0
def pose(angle):
 K=np.asarray(((0.,-axis[2],axis[1]),(axis[2],0.,-axis[0]),(-axis[1],axis[0],0.)));U=np.eye(3)+math.sin(angle)*K+(1-math.cos(angle))*K@K;Q=(P-base)@U.T+base;assert np.linalg.norm(Q[:6].mean(0)-base)<1e-12 and np.max(np.abs(np.linalg.norm(Q-base,axis=1)-np.linalg.norm(P-base,axis=1)))<1e-12;return Q
obst=[x for j,x in enumerate(F)if host[j]==223];W={d:indexed(V,obst,d)for d in(0,1)};trajectory=[];clear=[]
# Actual spatial axis223 full finite physical trajectory, not tested on
# sample alone. Natural whole leaf hinge cap ±0.70rad unchanged prior.
for step in range(1,15):
 a0=.05*step
 for sg in (1,-1):
  a0s=sg*a0;Z=pose(a0s);counts=[]
  for d in(0,1):h,t=contact(indexed(Z,lf,d),W[d]);counts.append(len(h))
  trajectory.append(dict(angle_rad=a0s,actual_whole_axis223_contacts=counts))
  if not any(counts):clear.append(a0s)
 if clear:break
print('actual bole223 trajectory',trajectory,flush=True);assert clear,'no qualifying finite whole-leaf hinge in established ±0.70 rad physiological range'
angle=min(clear,key=abs);Q=pose(angle);checks=[]
for d in(0,1):
 wood=indexed(V,F,d);T=indexed(Q,lf,d);h,t=contact(T,wood);good=[];bad=[]
 for k,j,vs in h:
  if host[j]==195 and set(vs)<=root:good.append((k,j,vs))
  else:bad.append(dict(axis=host[j],actor_vertices=vs,wood_face=j))
 peers={}
 for m,x in new.items():
  if m==n:continue
  h,t=contact(T,indexed(x['points'],x['faces'],d))
  if h:peers[m]=len(h)
 ok=bool(good and not bad and not peers);checks.append(dict(diagonal=d,actual_intended_root=len(good),actual_forbidden_wood=len(bad),actual_forbidden_sample=bad[:10],actual_peer_contacts=peers,pass_local=ok));print(checks[-1],flush=True)
new[n]['points']=Q;out=dict(scope='Actual original leaf2320 whole rooted geometry, prior Parent193 wood and 14 original donors byte exact. Both actual full wood and peer geometry checks; cross rooted/native/lifecycle held.',wood_sha256=phash(V),faces_sha256=fhash(F),actual_hinge_axis=axis.tolist(),actual_outward_material_normal=N.tolist(),actual_source_material_faces=faces,actual_selected_angle_rad=angle,actual_original_station=mounts[n]['original_station'],actual_original_birth=mounts[n]['original_birth'],actual_original_scale=mounts[n]['original_scale'],actual_original_root_center_m=base.tolist(),actual_trajectory=trajectory,actual_actors=[dict(name=m,original_world=by[m]['original_world'],previous_world=by[m]['world_sha256'],world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']))for m,x in new.items()],checks=checks,pass_local=all(c['pass_local']for c in checks));o=D/'floral-ap3-camellia-parent193-leaf2320-living-hinge-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),out['pass_local'],flush=True)
