"""Cam original terminal donor2 second real member against entire actual
axis26 wood, not only former contact triangles. Preserve V2-qualified
leaf2189 exactly, other19 original actor geometry and previous held trials.
Evaluate deterministic finite whole-member natural hinge trajectory on
actual physical hinge direction; smallest clear bounded pose must pass
full wood/local peers and same donor actual root. No leaf shrink/removal.
"""
import ast,sys,json,hashlib,itertools,math,types
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_camellia_parent10_five_legacy_foliage_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_camellia_live_owner_mount_table_dec28 import unit
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import Mats
from plant_graph import graph
V,F,host,old,new,mounts=source();p=D/'floral-ap3-camellia-parent10-actual-leaf-hinge-v2-f188-dec29-proof.json';assert hashlib.sha256(p.read_bytes()).hexdigest()=='e57654f085c3cfbfc25b7388975061d8645f2b03329788bd97cd441b2e135b31';q=json.loads(p.read_text());assert phash(V)==q['wood_sha256']and fhash(F)==q['faces_sha256'];by={x['name']:x for x in q['actual_actor_rows']};assert all(phash(x['points'])==by[n]['previous']and fhash(x['faces'])==by[n]['faces']for n,x in new.items());assert all(d['changed_actors']['leaf-2189']['pass_local']and not d['changed_actors']['leaf-2']['pass_local']for d in q['checks'])
def rotate(P,lo,hi,axis,angle):
 axis=unit(axis);K=np.array(((0.,-axis[2],axis[1]),(axis[2],0.,-axis[0]),(-axis[1],axis[0],0.)));U=np.eye(3)+math.sin(angle)*K+(1-math.cos(angle))*(K@K);assert abs(np.linalg.det(U)-1)<1e-10;base=P[lo:lo+6].mean(0);Q=P.copy();Q[lo:hi]=(P[lo:hi]-base)@U.T+base;assert np.linalg.norm(Q[lo:lo+6].mean(0)-base)<1e-12 and np.max(np.abs(np.linalg.norm(Q[lo:hi]-base,axis=1)-np.linalg.norm(P[lo:hi]-base,axis=1)))<1e-12 and np.array_equal(Q[:lo],P[:lo])and np.array_equal(Q[hi:],P[hi:]);return Q
# Retain successful original leaf2189 V2 correction byte-for-byte.
m=q['actual_corrections']['leaf-2189'][0];n='leaf-2189';lo,hi=m['actual_member'];new[n]['points']=rotate(new[n]['points'],lo,hi,m['actual_hinge_axis'],m['actual_whole_petiole_hinge_angle_rad']);assert phash(new[n]['points'])==by[n]['new']
m=q['actual_corrections']['leaf-2'][0];lo,hi=m['actual_member'];axis=np.asarray(m['actual_hinge_axis']);P=new['leaf-2']['points'];leafF=new['leaf-2']['faces'];member=[x for x in leafF if min(x)>=lo and max(x)<hi];obstacle=[x for j,x in enumerate(F)if host[j]==26];W={d:indexed(V,obstacle,d)for d in(0,1)};trajectory=[];candidates=[]
# Physically same fixed petiole seat and intrinsic geometry. Sample entire
# natural ±0.70 rad trajectory in exact .05rad increments. Both fans on
# every candidate; full source audit only for a robust zero-contact pose.
for step in range(1,15):
 angle=step*.05
 for sign in (-1,1):
  a=angle*sign;Z=rotate(P,lo,hi,axis,a);hits=[]
  for d in(0,1):
   h,t=contact(indexed(Z,member,d),W[d]);hits.append(len(h))
  trajectory.append(dict(angle_rad=a,actual_whole_member_axis26_contacts=hits))
  if not any(hits):candidates.append((abs(a),a))
 if candidates:break
print('whole actual branch trajectory',trajectory,flush=True)
assert candidates,'no physically clear whole original leaf member in bounded natural hinge trajectory';_,angle=min(candidates);Q=rotate(P,lo,hi,axis,angle);new['leaf-2']['points']=Q
# Exact audit of all actual wood, all twenty local peer actors, and actual
# same donor woody attachment / other member interactions, both diagonals.
cfg,axes,sites=graph('camellia-japonica');M=Mats();org=types.ModuleType('actual_cam_member_roles');src=(D/'ap3-integrated-engine-source'/'organs.py').read_text();exec(compile(src.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),'actual-cam-mesh','exec'),org.__dict__);g=org.adult_annual_foliage_geo(False,cfg,sites[2]['variant'],M)[0];assert fhash(g.f)==by['leaf-2']['faces'];members=[(a,b)for a,b,*_ in g.leaf_pivots]
other=[x for x in leafF if max(x)<lo or min(x)>=hi];checks=[]
for d in(0,1):
 wood=indexed(V,F,d);T=indexed(Q,leafF,d);h,t=contact(T,wood);good=[];bad=[];root=set(new['leaf-2']['neck_roles'])
 for k,f,vs in h:
  if host[f]==11 and set(vs)<=root:good.append((k,f,vs))
  else:bad.append((host[f],vs,f))
 peers={}
 for n,x in new.items():
  if n=='leaf-2':continue
  h,t=contact(T,indexed(x['points'],x['faces'],d))
  if h:peers[n]=len(h)
 oldh,_=contact(indexed(P,member,d),indexed(P,other,d));newh,_=contact(indexed(Q,member,d),indexed(Q,other,d));roots=set(range(lo,lo+18));otherleaf=lambda f:any(min(f)>=a and max(f)<b for a,b in members if(a,b)!=(lo,hi));oldbad={(k,f,vs)for k,f,vs in oldh if not(set(vs)<=roots and not otherleaf(other[f]))};newbad={(k,f,vs)for k,f,vs in newh if not(set(vs)<=roots and not otherleaf(other[f]))};oldroot=len(oldh)-len(oldbad);newroot=len(newh)-len(newbad);ok=bool(good and not bad and not peers and not (newbad-oldbad)and (not oldroot or newroot));checks.append(dict(diagonal=d,actual_wood_seat_contacts=len(good),forbidden_wood=len(bad),forbidden_wood_sample=bad[:8],peer_contacts=peers,actual_old_own_donor_root_contacts=oldroot,actual_new_own_donor_root_contacts=newroot,actual_new_forbidden_own_donor_pairs=len(newbad-oldbad),pass_local=ok));print(d,'pass',ok,'wood',len(bad),'peers',peers,'host root',len(good),'own root',oldroot,newroot,'new own bad',len(newbad-oldbad),flush=True)
p=dict(scope='Actual original Cam terminal leaf2 complete rigid member against full axis26 physical trajectory; previous V2-qualified leaf2189 exact, previous 19 original qualified donors exact, both actual full wood/peer/own-donor contact checks. Other crown/native/life held.',wood_sha256=phash(V),faces_sha256=fhash(F),actual_trajectory=trajectory,actual_selected_angle_rad=angle,actual_hinge_axis=axis.tolist(),actual_actor_rows=[dict(name=n,original=by[n]['original'],previous=by[n]['previous'],new=phash(x['points']),faces=fhash(x['faces']))for n,x in new.items()],actual_predicate_counts=COUNTERS,checks=checks,pass_local=all(x['pass_local']for x in checks),native_acceptance=False);o=D/'floral-ap3-camellia-parent10-whole-lamina-clearance-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,indent=2,sort_keys=True)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
