"""Bounded actual Rhodo AP3 source f115: physical bud support, wood and
existing leaf clearance, then original existing upper leaf orientation.
Exact original organ equation text, independent double vector evaluation.
Conservative 3um separation gate, native float32 and optics still pending.
"""
import argparse,hashlib,json,math,sys,types,struct,copy
from pathlib import Path
import numpy as np
from floral_ap3_rhodo_living_tip_primordia_dec28 import live_tip_poses
from floral_ap3_rhodo_supported_living_tip_dec28 import build
D=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
for k in ('engine','manifest','output','tip-pose-proof'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();assert not a.output.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.manifest)=='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
assert sha(a.tip_pose_proof)=='95d1abb9feb44d4090980ae44bb46969da07241c9f789ffe435597bfd1e14a42'
pins=json.loads(a.manifest.read_text())['prepared_source_sha256']
assert all(sha(a.engine/n)==h for n,h in pins.items())
sys.path.insert(0,str(a.engine))
from plant_graph import graph,source_mounted_tracks
from vascular_skin_final import Skin
from animation_plan import wind_bin,wind_samples,evaluated_scalar_rows
from juvenile_artist_camera import source_rows
from juvenile_arrangement import flex_upper_blade,JUVENILE_ARRANGEMENT
from juvenile_foliage_spacing import flex_foliage_member,JUVENILE_FOLIAGE_SPACING
from rhododendron_crown_orientation import rho_crown_roll,rho_cluster_signature
# The original AP3 equations are evaluated in an explicitly separate
# ordinary double-vector implementation, not masquerading as mathutils.
source=(a.engine/'organs.py').read_text();assert source.count('from mathutils import Vector')==1
org=types.ModuleType('ordinary_rhodo_source_double')
exec(compile(source.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(a.engine/'organs.py')+' [independent double source]','exec'),org.__dict__)
class Materials(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
M=Materials();MARGIN=3e-6
def qt_mul(a,b):
 w,x,y,z=a;s,u,v,t=b
 return np.array((w*s-x*u-y*v-z*t,w*u+x*s+y*t-z*v,w*v-x*t+y*s+z*u,w*t+x*v-y*u+z*s))
def qt_normal(q):return q/np.linalg.norm(q)
def quat_xyz(x):
 i,j,k=np.asarray(x)*.5
 return qt_mul(qt_mul((math.cos(k),0,0,math.sin(k)),(math.cos(j),0,math.sin(j),0)),(math.cos(i),math.sin(i),0,0))
def matrix(q):
 w,x,y,z=qt_normal(q)
 return np.array(((1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)),(2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)),(2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y))))
def rotation(s,roll):
 t=np.asarray(s['tangent']);t/=np.linalg.norm(t)
 host=np.array((1+t[2],-t[1],t[0],0.));assert np.linalg.norm(host)>1e-6
 rows=[(f,quat_xyz(x))for f,x in wind_samples(wind_bin(s['phase']))]
 wind=np.array([evaluated_scalar_rows([(f,q[j])for f,q in rows],115)for j in range(4)])
 return matrix(host)@matrix(wind)@matrix((math.cos(roll/2),0,0,math.sin(roll/2)))
def tris(f,k):
 if len(f)==4:return ((f[0],f[1],f[2]),(f[0],f[2],f[3])) if k==0 else ((f[0],f[1],f[3]),(f[1],f[2],f[3]))
 return tuple((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
def mesh_tri(points,faces,diag):
 ids=[];owners=[]
 for i,f in enumerate(faces):
  t=tris(f,diag);ids.extend(t);owners.extend([i]*len(t))
 ids=np.asarray(ids,dtype=np.int32);p=np.asarray(points)[ids]
 return (ids,p,np.asarray(owners),p.min(1),p.max(1))
def bounded_gap(x,y):
 u=np.roll(x,-1,axis=0)-x;v=np.roll(y,-1,axis=0)-y
 m=np.cross(u[0],u[1]);n=np.cross(v[0],v[1])
 w=np.concatenate(([m,n],np.cross(u[:,None,:],v[None,:,:]).reshape(-1,3),np.cross(m,u),np.cross(n,v)),axis=0)
 ln=np.linalg.norm(w,axis=1);w=w[ln>1e-19]/ln[ln>1e-19,None]
 if not len(w):return -math.inf
 xx=x@w.T;yy=y@w.T
 return float(np.max(np.maximum(xx.min(0)-yy.max(0),yy.min(0)-xx.max(0))))
def hits(A,B,margin=MARGIN):
 _,x,xf,xl,xh=A;_,y,yf,yl,yh=B
 low=xl.min(0);high=xh.max(0)
 selected=np.flatnonzero(np.all(yh>=low-margin,axis=1)&np.all(yl<=high+margin,axis=1))
 result=set();count=0
 for i,q in enumerate(x):
  ix=selected[np.all(yh[selected]>=xl[i]-margin,axis=1)&np.all(yl[selected]<=xh[i]+margin,axis=1)]
  for j in ix:
   count+=1
   if bounded_gap(q,y[j])<=margin:result.add((int(xf[i]),int(yf[j])))
 return result,count
def ray_inside(point,triangles,ray):
 # Exact double Moller-Trumbore with a nonsingular slightly tilted ray.
 # Deduplicate shared triangle edge hits; odd positive crossing parity.
 q=np.asarray(point);d=np.asarray(ray);d=d/np.linalg.norm(d)
 a=triangles[:,0];e=triangles[:,1]-a;f=triangles[:,2]-a
 p=np.cross(d,f);det=np.einsum('ij,ij->i',e,p);ok=np.abs(det)>1e-20;det=np.where(ok,det,1.)
 v=q-a;u=np.einsum('ij,ij->i',v,p)/det;k=np.cross(v,e);w=k@d/det;t=np.einsum('ij,ij->i',f,k)/det
 ts=sorted(t[ok&(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8)&(t>1e-9)])
 unique=[]
 for x in ts:
  if not unique or x-unique[-1]>1e-8:unique.append(float(x))
 return len(unique)%2==1,unique[0]if unique else None
def top_area(g,world,materials):
 inv={v:k for k,v in materials.items()};area=0.;up=0.
 for f,m in zip(g.f,g.mi):
  k=inv[m]
  if k not in ('leaf_new','leaf_dark','leaf_green','leaf_deep') and not k.startswith('rho_mature_leaf_'):continue
  for i,j,l in tris(f,0):
   q=np.cross(world[j]-world[i],world[l]-world[i])*.5
   area+=float(np.linalg.norm(q));up+=max(0.,float(q[2]))
 return dict(actual_top_area_m2=area,upward_projected_area_m2=up,upward_fraction=up/max(1e-18,area))
slug='rhododendron-arboreum';cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);raw=skin.positions(115)
assert hashlib.sha256(b''.join(struct.pack('<fff',*q)for q in raw)).hexdigest()=='b906784d772b6c700a1474d1583cef8214777fc37c2495bd307d9245f533d44c'
poses=live_tip_poses(skin,raw,115);assert json.loads(json.dumps(poses))==next(r['poses']for r in json.loads(a.tip_pose_proof.read_text())['rows']if r['frame']==115)
tracks=source_mounted_tracks(skin,axes,sites,slug,[115])
visible=[];cache={};upper=JUVENILE_ARRANGEMENT.get(slug,{});fol=JUVENILE_FOLIAGE_SPACING.get(slug,{})
# Actual all original visibly active source actors, no visual proxy.
for i,s in enumerate(sites):
 k,rows,w,hidden=source_rows(s)
 if hidden:continue
 v=s['variant'];key=k,v,i if i in upper or i in fol else None
 if key not in cache:
  g=org.juvenile_upper_leaf_geo(True,cfg,v,M)if k=='upper'else org.pioneer_geo(True,cfg,v,M)if k=='pioneer'else org.adult_annual_foliage_geo(True,cfg,v,M)[0]
  if i in upper:_,pitch,roll=upper[i];flex_upper_blade(g,pitch,roll)
  if i in fol:
   for member,pitch,roll in fol[i]:flex_foliage_member(g,True,member,pitch,roll)
  cache[key]=g
 g=cache[key];roll=s['real_leaf_azimuth']if k=='upper'else rho_crown_roll(s,rho_cluster_signature(g))if k=='foliage'else 0.
 off=dict(tracks[i])[115]if i in tracks else (0.,0.,0.);loc=np.asarray(s['point'])+np.asarray(off)
 R=rotation(s,roll);world=w*np.asarray(g.v)@R.T+loc
 visible.append(dict(id=i,site=s,kind=k,scale=w,g=g,R=R,loc=loc,world=world))
assert len(visible)==54
wood=[mesh_tri(raw,skin.faces,d)for d in(0,1)]
print('actual original visible source',len(visible),'poses',len(poses),flush=True)
def visible_contacts(A,diag,exclude=None):
 result={};n=0
 for row in visible:
  if row['id']==exclude:continue
  p=row['world']
  if np.any(p.max(0)<A[3].min(0)-MARGIN)or np.any(p.min(0)>A[4].max(0)+MARGIN):continue
  c,k=hits(A,mesh_tri(p,row['g'].f,diag));n+=k
  if c:result[row['id']]=len(c)
 return result,n
tip_rows=[]
for pose in poses:
 d=build(pose,org,M);base=d['base_ring'];p0=np.asarray(d['points']);faces=d['faces'];i=pose['axis'];rays=[];checks=[]
 for diag in(0,1):
  whole=wood[diag];t=whole[1]
  direction=np.asarray(pose['tangent'])+np.array((.003173,.002183,.000973))
  seats=[ray_inside(p0[j],t,direction)for j in base]
  A=mesh_tri(p0,faces,diag);contact,n=hits(A,whole)
  allowed=[];held=[]
  for af,bf in contact:
   oldface=skin.faces[bf]
   local=max(np.linalg.norm(np.asarray(raw[k])-np.asarray(pose['cap_center']))for k in oldface)
   # Only actual tiny central neck on own distal source cap may touch.
   if skin.face_axis[bf]==i and af<d['core_faces'] and local<.0015 and max(d['local'][k][2]for k in faces[af])<.16*d['actual_core_length_m']:allowed.append((af,bf))
   else:held.append((af,bf))
  vis,vn=visible_contacts(A,diag)
  # Finite inner petiole seat on closed bud core: three true leaves, not
  # floating loose sheets. Each six-vertex base must be inside core.
  core=mesh_tri(p0,faces[:d['core_faces']],diag);ct=core[1];ls=[]
  for leaf in d['leaves']:
   ids=range(leaf['start'],leaf['start']+6);ls.append([ray_inside(p0[j],ct,direction)for j in ids])
  allseat=all(x[0]for x in seats)and all(x[0]for y in ls for x in y)
  checks.append(dict(diagonal=diag,actual_neck_inside_old_wood=seats,actual_finite_leaf_petiole_inside_core=ls,allowed_own_terminal_contact_pairs=len(allowed),held_wood_face_pairs=sorted(held),near_original_leaf_sites=vis,wood_pair_tests=n,leaf_pair_tests=vn,pass_local_support_clearance=allseat and bool(allowed) and not held and not vis))
 tip_rows.append(dict(axis=i,source_live_radius_m=pose['live_radius_m'],source_cap_radius_m=pose['cap_radius_m'],actual_core_length_m=d['actual_core_length_m'],actual_max_core_radius_m=d['actual_max_core_radius_m'],actual_primordial_scale=d['actual_primordial_scale'],new_vertices=len(p0),new_faces=len(faces),checks=checks))
 print('tip',i,[(x['pass_local_support_clearance'],len(x['held_wood_face_pairs']),x['near_original_leaf_sites'])for x in checks],flush=True)
# Existing juvenile leaves: choose the three exact prior source-supported
# upper sites, preserve first 18 finite petiole vertices, pivots, original
# graph/age/scale and wind; choose one biological upward-flex dose, not
# multiple camera-fitting trials.
leaf_rows=[]
for row in visible:
 if row['id']not in (4636,4638,4678):continue
 i=row['id'];old=row['g'];assert row['kind']=='upper'
 candidate=copy.deepcopy(old);w=row['scale'];pitch=.28*max(.35,1-w);roll=.035*math.sin(row['site']['real_leaf_azimuth'])
 flex_upper_blade(candidate,pitch,roll);assert candidate.v[:18]==old.v[:18] and candidate.f==old.f
 oldp=row['world'];newp=w*np.asarray(candidate.v)@row['R'].T+row['loc']
 oldarea=top_area(old,oldp,M);newarea=top_area(candidate,newp,M);checks=[]
 for diag in(0,1):
  A0=mesh_tri(oldp,old.f,diag);A1=mesh_tri(newp,candidate.f,diag)
  oldwood,n0=hits(A0,wood[diag]);newwood,n1=hits(A1,wood[diag]);oldleaf,l0=visible_contacts(A0,diag,i);newleaf,l1=visible_contacts(A1,diag,i)
  oldw={q[1]for q in oldwood};neww={q[1]for q in newwood};newother=set(newleaf)-set(oldleaf)
  checks.append(dict(diagonal=diag,old_wood_contacts=len(oldwood),new_wood_contacts=len(newwood),new_wood_face_ids=sorted(neww-oldw),old_other_leaf_sites=oldleaf,new_other_leaf_sites=newleaf,old_pair_tests=n0+l0,new_pair_tests=n1+l1,pass_no_new_contact=not(neww-oldw)and not newother and all(newleaf.get(k,0)<=v for k,v in oldleaf.items())))
 passed=all(x['pass_no_new_contact']for x in checks)and newarea['upward_projected_area_m2']>oldarea['upward_projected_area_m2']*1.04
 leaf_rows.append(dict(site=i,variant=row['site']['variant'],original_scale=w,pitch_rad=pitch,roll_rad=roll,unchanged_pivot=True,old=oldarea,new=newarea,checks=checks,pass_source=passed));print('leaf',i,passed,oldarea['upward_fraction'],newarea['upward_fraction'],flush=True)
receipt=dict(kind='actual AP3 source Rhodo f115 supported young tip/old leaf bounded independent double audit',source_manifest_sha256=sha(a.manifest),original_organs_sha256=sha(a.engine/'organs.py'),tip_pose_proof_sha256=sha(a.tip_pose_proof),source_double_vector_sha256=sha(D/'floral_ap3_source_vector_double_dec28.py'),supported_tip_source_sha256=sha(D/'floral_ap3_rhodo_supported_living_tip_dec28.py'),audit_sha256=sha(Path(__file__)),conservative_triangle_gap_m=MARGIN,actual_original_visible_actors=len(visible),tip_rows=tip_rows,leaf_rows=leaf_rows,native_data_or_art_acceptance=False,full_age_or_inter_primordia_clearance_claim=False)
a.output.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('SOURCE_RESULT',sha(a.output),flush=True)
