"""Actual original leaf2397 lamina collision with current older wood.
Same original root and full donor shape. Finite biological native
petiole hinge away from measured obstruction; all former 45 core actors,
140 prior actors and wood exact. Full both strict original predicates."""
import ast,json,sys,hashlib,math,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_conservative_spatial_hierarchy_v2_dec29 import make_contact
contact=make_contact(conservative_survivors,tri_contact)
from floral_ap3_camellia_core46_exact_source_dec29 import source
from floral_ap3_camellia_live_owner_mount_table_dec28 import unit
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
V,F,groups,first,second,p1,p2,ctx,base=source();cfg,axes,sites,skin,M,org,rotation=ctx;B=len(skin.descriptors);prior={n:x for g in groups.values()for n,x in g['actors'].items()};prior.update(first);assert len(prior)==163
owner=[set(skin.descriptors[i][0]for i in f)if all(i<B for i in f)else set()for f in F];W={d:indexed(V,F,d)for d in(0,1)}
n='leaf-2397';P=second[n]['points'];face=second[n]['faces'];root=P[:6].mean(0);tip=P[12:18].mean(0);h0=p2['actual_new_mounts'][n];a=h0['original_axis'];assert a==313
fs=sorted({int(z[1])for c in p2['checks']for z in c['actual_actor_rows'][n]['actual_forbidden_sample']});N=unit(np.mean([unit(np.cross(V[F[j][1]]-V[F[j][0]],V[F[j][2]]-V[F[j][0]]))for j in fs],0));ob=np.mean([V[list(F[j])].mean(0)for j in fs],0)
if (root-ob)@N<0:N=-N
axis=unit(np.cross(unit(tip-root),N));trajectory=[];selected=None
def pose(angle):
 K=np.array(((0.,-axis[2],axis[1]),(axis[2],0.,-axis[0]),(-axis[1],axis[0],0.)));U=np.eye(3)+math.sin(angle)*K+(1-math.cos(angle))*K@K;Q=(P-root)@U.T+root;assert np.max(np.abs(np.linalg.norm(Q-root,axis=1)-np.linalg.norm(P-root,axis=1)))<1e-12 and np.linalg.norm(Q[:6].mean(0)-root)<1e-12;return Q
for k in range(1,15):
 for sign in (1,-1):
  angle=.05*k*sign;Q=pose(angle);r=[]
  for d in(0,1):
   h,_=contact(indexed(Q,face,d),W[d]);good=[z for z in h if owner[z[1]]=={313}and set(z[2])<=set(range(18))];bad=[z for z in h if not(owner[z[1]]=={313}and set(z[2])<=set(range(18)))];r.append((len(good),len(bad),bad[:8]))
  trajectory.append(dict(angle_rad=angle,actual_intended=[x[0]for x in r],actual_forbidden=[x[1]for x in r]))
  if all(g and not b for g,b,s in r):selected=(angle,Q);break
 if selected:break
print('2397 actual candidate',trajectory[-1],flush=True)
m=dict(original_axis=a,original_station=h0['original_station'],original_birth=h0['original_birth'],original_scale=h0['original_scale'],original_root_center=root.tolist(),actual_hinge_axis=axis.tolist(),actual_obstacle_mean_normal=N.tolist(),actual_obstacle_faces=[dict(face=j,source_original_axes=sorted(owner[j]))for j in fs],trajectory=trajectory)
if selected:
 angle,Q=selected;second[n]['points']=Q;m.update(selected_angle_rad=angle,actual_max_displacement_m=float(np.linalg.norm(Q-P,axis=1).max()))
else:m['hold']='No finite intact whole-leaf hinge with all physical wood contacts clear'
# Only candidate changed. Its full prior163 and all22 other new original
# actors tested against actual current wood and both strict predicates.
checks=[]
for d in(0,1):
 x=indexed(second[n]['points'],face,d);h,_=contact(x,W[d]);good=[z for z in h if owner[z[1]]=={313}and set(z[2])<=set(range(18))];bad=[z for z in h if not(owner[z[1]]=={313}and set(z[2])<=set(range(18)))];peers={}
 for k,y in (prior|{k:x for k,x in second.items()if k!=n}).items():
  z,_=contact(x,indexed(y['points'],y['faces'],d))
  if z:peers[k]=len(z)
 r=dict(diagonal=d,actual_intended_root=len(good),actual_forbidden_wood=len(bad),actual_forbidden_sample=bad[:8],actual_peer_contacts=peers,pass_local=bool(good and not bad and not peers));checks.append(r);print(r,flush=True)
prev={x['name']:x for x in p2['actual_actors']};assert all(phash(x['points'])==prev[k]['world_sha256']and fhash(x['faces'])==prev[k]['faces_sha256']for k,x in second.items()if k!=n)
out=dict(scope='Actual original leaf2397 rigid biological hinge at fixed source root and unchanged scale, full current wood and all185 actual peers using original both diagonals. Other45 and rooted140 preserved. No native/whole lifecycle claim.',world_sha256=phash(V),faces_sha256=fhash(F),actual_correction=m,actual_actors=[dict(name=k,previous_world=prev[k]['world_sha256'],world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']))for k,x in second.items()],checks=checks,pass_local=all(x['pass_local']for x in checks))
o=D/'floral-ap3-camellia-core46-leaf2397-living-hinge-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),out['pass_local'],flush=True)
