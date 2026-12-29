"""Actual Cam f188 terminal leaf2 and parent10 leaf2189 material contact
resolution. Use measured exact offending wood support to derive a bounded
natural rigid lamina flex at the existing petiole hinge. No donor/leaf
removal, shrink, station change, or wood alteration. All original other
19 actors retain exact qualified source witnesses; changed two audited
against entire same-date core plus all real twenty local peers, both fans.
Previous held Cam 21-actor receipt preserved."""
import ast,sys,json,hashlib,collections,math,types
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';assert hashlib.sha256(a.read_bytes()).hexdigest()=='1c4929b0b0fd93416989253c27b618e6144a08422e5fdeab3c3fb368442b338d';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_camellia_parent10_five_legacy_foliage_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_camellia_live_owner_mount_table_dec28 import unit
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import Mats
from plant_graph import graph
V,F,host,old,new,mounts=source();prior_path=D/'floral-ap3-camellia-parent10-five-legacy-foliage-f188-dec29-proof.json';assert hashlib.sha256(prior_path.read_bytes()).hexdigest()=='8c7db97cb31db0f194ba0f8e0cd327dc05497c14fd6dd45103b4b5e0d104af98';prior=json.load(open(prior_path));assert phash(V)==prior['wood_sha256']and fhash(F)==prior['faces_sha256'];by={x['name']:x for x in prior['actual_actor_rows']};assert all(phash(new[n]['points'])==q['new']and fhash(new[n]['faces'])==q['faces'] for n,q in by.items());targets=('leaf-2','leaf-2189');assert all({name for name,x in d['actors'].items()if not x['pass_local']}==set(targets)for d in prior['checks'])
# Actual source lamina member boundaries from exact original species donors.
cfg,axes,sites=graph('camellia-japonica');M=Mats();org=types.ModuleType('actual_cam_hinge_roles');src=(D/'ap3-integrated-engine-source'/'organs.py').read_text();exec(compile(src.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),'actual-cam-organs','exec'),org.__dict__)
ranges={}
for name in targets:
 i=int(name.split('-')[-1]);s=sites[i];g=org.adult_annual_foliage_geo(False,cfg,s['variant'],M)[0]if i==2 else org.pioneer_geo(False,cfg,s['variant'],M);assert fhash(g.f)==by[name]['faces'];ranges[name]=[(int(lo),int(hi))for lo,hi,*_ in g.leaf_pivots]
# Independent physical contact role rows, same exact old forbidden counts.
roles={name:collections.defaultdict(list)for name in targets};role_rows=[]
for d in(0,1):
 wood=indexed(V,F,d)
 for n in targets:
  A=indexed(new[n]['points'],new[n]['faces'],d);h,_=contact(A,wood);allowed=set(new[n]['neck_roles']);axis=mounts[n]['original_axis'];bad=[(k,fi,vs)for k,fi,vs in h if not(host[fi]==axis and set(vs)<=allowed)];assert len(bad)==prior['checks'][d]['actors'][n]['forbidden_wood_count'];counts=collections.Counter()
  for k,fi,vs in bad:
   lo,hi=next((a,b)for a,b in ranges[n]if min(vs)>=a+18 and max(vs)<b);roles[n][lo,hi].append((tuple(vs),F[fi],host[fi]));counts[(lo,hi,host[fi])]+=1
  role_rows.append(dict(diagonal=d,name=n,actual_members=[dict(member=[a,b],wood_axis=x,pairs=c)for (a,b,x),c in counts.items()]))
print('actual old forbidden members',role_rows,flush=True)

def hinge(P,lo,hi,pairs):
 # Physical root center is retained: whole original member, including
 # petiole, rotates intrinsically rigidly about its actual woody seat.
 # Choose sideways escape from true offending branch tangent and actual
 # lever arm; this is distinct from failed distal lamina-only pitch.
 base=P[lo:lo+6].mean(0);centroid=np.mean([P[list(vs)].mean(0)for vs,fi,ax in pairs],axis=0);lever=unit(centroid-base);axid=pairs[0][2];assert all(ax==axid for vs,fi,ax in pairs);path=np.asarray(axes[axid].points);edges=np.diff(path,axis=0);t=np.clip(np.einsum('ij,ij->i',centroid-path[:-1],edges)/np.einsum('ij,ij->i',edges,edges),0,1);c=path[:-1]+t[:,None]*edges;k=int(np.argmin(np.linalg.norm(c-centroid,axis=1)));tangent=unit(edges[k]);escape=np.cross(lever,tangent)
 if np.linalg.norm(escape)<1e-6:escape=centroid-c[k];escape=escape-lever*(escape@lever)
 escape=unit(escape);hinge_axis=unit(np.cross(lever,escape));K=np.array(((0.,-hinge_axis[2],hinge_axis[1]),(hinge_axis[2],0.,-hinge_axis[0]),(-hinge_axis[1],hinge_axis[0],0.)))
 def rot(p):return np.eye(3)+math.sin(p)*K+(1-math.cos(p))*(K@K)
 margin=.00012;constraints=[(P[list(vs)]-base,(V[list(fi)]-base)@escape)for vs,fi,axis in pairs]
 def clearance(sign,p):
  U=rot(sign*p);return min(float(min(sign*((A@U.T)@escape))-max(sign*b))for A,b in constraints)
 choices=[]
 for sign in (-1,1):
  hi0=.70
  if clearance(sign,hi0)<margin:continue
  a=0.;b=hi0
  for _ in range(60):
   m=(a+b)/2
   if clearance(sign,m)>=margin:b=m
   else:a=m
  choices.append((b,sign))
 assert choices,'physical whole member hinge cannot clear actual branch side within natural bound';angle,sign=min(choices);U=rot(angle*sign);assert abs(np.linalg.det(U)-1)<1e-10;out=P.copy();out[lo:hi]=(P[lo:hi]-base)@U.T+base;assert np.array_equal(out[:lo],P[:lo])and np.array_equal(out[hi:],P[hi:])and np.linalg.norm(out[lo:lo+6].mean(0)-base)<1e-12;assert np.max(np.abs(np.linalg.norm(out[lo:hi]-base,axis=1)-np.linalg.norm(P[lo:hi]-base,axis=1)))<1e-12
 return out,dict(actual_member=[lo,hi],actual_whole_petiole_hinge_angle_rad=angle*sign,actual_hinge_axis=hinge_axis.tolist(),actual_escape_direction=escape.tolist(),actual_wood_axis=axid,actual_required_support_clearance_m=margin,actual_signed_clearance_m=clearance(sign,angle),actual_original_root_center_exact=True,actual_other_members_exact=True,actual_rigid_intrinsic_shape=True)
original_seated={n:x['points'].copy()for n,x in new.items()};corrections={}
for name in targets:
 P=new[name]['points'];details=[]
 for (lo,hi),pairs in sorted(roles[name].items()):P,detail=hinge(P,lo,hi,pairs);details.append(detail)
 new[name]['points']=P;corrections[name]=details
print('actual derived blade hinges',corrections,flush=True)
checks=[]
for d in(0,1):
 W=indexed(V,F,d);A={n:indexed(x['points'],x['faces'],d)for n,x in new.items()};rows={}
 for name in targets:
  x=new[name];h,t=contact(A[name],W);axis=mounts[name]['original_axis'];allowed=set(x['neck_roles']);good=[];bad=[]
  for k,f,vs in h:
   if host[f]==axis and set(vs)<=allowed:good.append((k,f,vs))
   else:bad.append(dict(wood_axis=host[f],actor_vertices=vs,wood_face=f))
  peers={}
  for n,z in A.items():
   if n==name:continue
   hh,tt=contact(A[name],z)
   if hh:peers[n]=len(hh)
  # Exact changed member vs untouched original donor components, same
  # original physical shape, compare previous versus new non-root pairs.
  details=corrections[name];base_old=new[name]['points'].copy() # new geometry
  previous=old[name]['points'] if False else original_seated[name]
  own=[]
  for detail in details:
   lo,hi=detail['actual_member'];faces1=[z for z in x['faces']if min(z)>=lo and max(z)<hi];faces2=[z for z in x['faces']if max(z)<lo or min(z)>=hi]
   if not faces2:continue
   h_old,_=contact(indexed(previous,faces1,d),indexed(previous,faces2,d));h_new,_=contact(indexed(x['points'],faces1,d),indexed(x['points'],faces2,d));root=set(range(lo,lo+18));other_members=ranges[name];is_other_leaf=lambda f:any(min(f)>=a and max(f)<b for a,b in other_members if (a,b)!=(lo,hi));ob={ (k,fi,vs)for k,fi,vs in h_old if not(set(vs)<=root and not is_other_leaf(faces2[fi]))};nb={ (k,fi,vs)for k,fi,vs in h_new if not(set(vs)<=root and not is_other_leaf(faces2[fi]))};own.append(dict(member=[lo,hi],old_forbidden_count=len(ob),new_forbidden_count=len(nb),new_forbidden_pairs=len(nb-ob),actual_old_root_contacts=len(h_old)-len(ob),actual_new_root_contacts=len(h_new)-len(nb)))
  ok=bool(good and not bad and not peers and all(not z['new_forbidden_pairs']and (not z['actual_old_root_contacts']or z['actual_new_root_contacts'])for z in own));rows[name]=dict(intended_contacts=len(good),forbidden_wood_count=len(bad),forbidden_wood_sample=bad[:10],peer_contacts=peers,actual_own_donor_comparison=own,pass_local=ok);print(d,name,'pass',ok,'bad',len(bad),'peers',peers,'root',len(good),'own',own,flush=True)
 checks.append(dict(diagonal=d,changed_actors=rows,previous_other_19_actor_witnesses_preserved=19,pass_local=all(x['pass_local']for x in rows.values())))
for n in new:
 if n not in targets:assert phash(new[n]['points'])==by[n]['new']
p=dict(scope='Exact original Cam 21 local actors, two remaining lamina contacts corrected by physical measured support-constrained whole original petiole-base directional rigid natural member hinge, previous 19 source witnesses exact, whole crown/native/lifecycle held',wood_sha256=phash(V),faces_sha256=fhash(F),old_held_receipt_sha256=hashlib.sha256(prior_path.read_bytes()).hexdigest(),actual_contact_roles=role_rows,actual_corrections=corrections,actual_actor_rows=[dict(name=n,original=by[n]['original'],previous=by[n]['new'],new=phash(z['points']),faces=fhash(z['faces']))for n,z in new.items()],actual_predicate_counts=COUNTERS,checks=checks,pass_local=all(x['pass_local']for x in checks),native_acceptance=False);o=D/'floral-ap3-camellia-parent10-actual-leaf-hinge-v2-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
