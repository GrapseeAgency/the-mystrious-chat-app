"""Small actual-source direct wood/cap/bud/leaf-seat continuity closure.
Distinct from the 150s held nearby-foliage contact audit; no broad contacts.
Preserves old source geometry, measures all axes and old actual native receipt.
"""
import hashlib,json,sys,math,ast,types
from pathlib import Path
from collections import defaultdict
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
E=D/'ap3-integrated-engine-source';MPath=D/'prepared-floral-r3ap3-complete-integrated-artist-source-hashes.json'
assert sha(MPath)=='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
m=json.loads(MPath.read_text());assert all(sha(E/n)==h for n,h in m['prepared_source_sha256'].items())
sys.path.insert(0,str(E));from plant_graph import graph,source_mounted_tracks,length_fraction
from vascular_skin_final import Skin
from floral_ap3_rhodo_juvenile_distal_internode_cogrowth_v2_dec28 import source,START
from floral_ap3_rhodo_living_tip_primordia_dec28 import live_tip_poses
from floral_ap3_rhodo_supported_living_tip_v2_dec28 import build
from juvenile_artist_camera import source_rows
from juvenile_arrangement import JUVENILE_ARRANGEMENT,flex_upper_blade
from floral_ap3_rhodo_dec28_qualified_artist_candidate import QUALIFIED_LEAVES,apply_existing_leaf
from animation_plan import wind_samples,wind_bin,evaluated_scalar_rows
from rhododendron_crown_orientation import rho_crown_roll,rho_cluster_signature
P=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(P)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
tree=ast.parse(P.read_text());names={'qt_mul','qt_normal','quat_xyz','matrix','rotation','tris','ray_inside'}
nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name in names];assert {n.name for n in nodes}==names
n=next(n for n in nodes if n.name=='rotation');s=ast.unparse(n);assert s.count('matrix(host) @ matrix(wind)')==1
nodes=[ast.parse(s.replace('matrix(host) @ matrix(wind)','matrix(wind) @ matrix(host)')).body[0]if n.name=='rotation'else n for n in nodes]
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(P)+' direct source native order functions','exec'))
orgsource=(E/'organs.py').read_text();assert orgsource.count('from mathutils import Vector')==1
org=types.ModuleType('direct_source_double_organs')
exec(compile(orgsource.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),org.__dict__)
class Mats(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
M=Mats();slug='rhododendron-arboreum';cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);old=skin.positions(115);new,station,meta=source(skin,old,115)
old=np.asarray(old);new=np.asarray(new);D0=new-old
r=defaultdict(list)
for j,(i,k,col) in enumerate(skin.descriptors):r[i,k].append(j)
def center(P,ids):return P[ids].mean(0)
def vec(x):return [float(v)for v in x]
def actual_triangles(P,faces,d):return np.asarray([P[list(t)]for f in faces for t in tris(f,d)])
held=D/'floral-ap3-rhodo-distal-direct-mount-continuity-dec28-proof.json'
assert sha(held)=='f45e8c1deae41c25fec13b0d166e17f16b3b70750b787511c5b522d50c2fd6ad' and not json.loads(held.read_text())['pass_direct']
# Actual microscopic dormant geometries must remain exact relative to
# the original cap motion, including every future descendant attachment.
dormant=[]
for i in START:
 us=skin.plans[i]['us'];front=length_fraction(axes[i],115)
 k=min(j for j,u in enumerate(us)if u>=front)
 cap=r[i,k];shift=D0[cap[0]]
 ids=[v for j in range(k,len(us))for v in r[i,j]]
 childids=[]
 if i==0:
  future={x.id for x in axes if x.id in skin.plans and x.parent==0 and x.station>=us[k]}
  for x in axes:
   if x.id in skin.plans and x.parent in future:future.add(x.id)
  childids=[v for v,(a0,k0,c0)in enumerate(skin.descriptors)if a0 in future]
 err=float(np.linalg.norm(D0[ids]-shift,axis=1).max())
 child_error=float(np.linalg.norm(D0[childids]-shift,axis=1).max())if childids else 0.
 dormant.append(dict(axis=i,cap_ring=k,cap_station=us[k],dormant_ring_vertices=len(ids),actual_dormant_descendant_vertices=len(childids),common_cap_motion=vec(shift),max_dormant_coordinate_relative_error_m=err,max_dormant_descendant_coordinate_relative_error_m=child_error,pass_rigid_dormancy=err<1e-12 and child_error<1e-12))
metrics=[];changed_faces=[]
for i in START:
 ks=sorted(k for ii,k in r if ii==i)
 active=[]
 for k,l in zip(ks,ks[1:]):
  a,b=r[i,k],r[i,l]
  if not(np.any(D0[a])or np.any(D0[b])):continue
  v=center(old,b)-center(old,a);w=center(new,b)-center(new,a)
  vn=float(np.linalg.norm(v));wn=float(np.linalg.norm(w))
  if vn<1e-12:continue
  active.append(dict(lower=k,upper=l,old_center_separation_m=vn,new_center_separation_m=wn,projected_axial_ratio=float(v@w/(vn*vn))))
 fs=[j for j,f in enumerate(skin.faces)if skin.face_axis[j]==i and any(np.any(D0[k])for k in f)]
 changed_faces.extend(fs);runs=[]
 for d in(0,1):
  ids=[t for j in fs for t in tris(skin.faces[j],d)]
  a=old[np.asarray(ids)];b=new[np.asarray(ids)]
  p=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);q=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);pn=np.linalg.norm(p,axis=1);qn=np.linalg.norm(q,axis=1)
  good=pn>1e-12
  flips=np.flatnonzero(good&(np.einsum('ij,ij->i',p,q)<=0))
  collapses=np.flatnonzero(good&(qn<=1e-12))
  runs.append(dict(diagonal=d,actual_changed_triangles=len(ids),previous_noncollapsed=int(good.sum()),normal_sign_reversals=int(len(flips)),new_collapsed=int(len(collapses)),min_area_ratio=float((qn[good]/pn[good]).min())if good.any()else None))
 metrics.append(dict(axis=i,actual_adjacent_ring_intervals=active,all_axial_intervals_forward=all(x['projected_axial_ratio']>0 for x in active),changed_face_count=len(fs),local_triangle_checks=runs))
# Actual two terminal bud V2 donors regenerated at shifted true host caps.
# Test the ten finite neck bottom ring points against exact own local wood
# terminal region only (outward ray, cap and side strips included).
tips=[]
for op,np0 in zip(live_tip_poses(skin,old.tolist(),115),live_tip_poses(skin,new.tolist(),115)):
 i=op['axis'];assert i==np0['axis']
 b0=build(op,org,M);b1=build(np0,org,M)
 ks=sorted(k for ii,k in r if ii==i);lower=max(ks[-1]-3,0)
 fs=[f for j,f in enumerate(skin.faces)if skin.face_axis[j]==i and all(skin.descriptors[v][0]==i and skin.descriptors[v][1]>=lower for v in f)]
 runs=[]
 for d in(0,1):
  T0=actual_triangles(old,fs,d);T1=actual_triangles(new,fs,d)
  def seats(b,p,T):
   ray=np.asarray(p['tangent'])+np.array((.003173,.002183,.000973))
   return [ray_inside(b['points'][j],T,ray)for j in b['base_ring']]
  x=seats(b0,op,T0);y=seats(b1,np0,T1)
  runs.append(dict(diagonal=d,old_neck_vertices_inside=sum(v[0]for v in x),new_neck_vertices_inside=sum(v[0]for v in y),new_neck_first_exit_m=[float(v[1])if v[1] is not None else None for v in y],local_actual_triangle_count=len(T1)))
 tips.append(dict(axis=i,old_cap=op['cap_center'],new_cap=np0['cap_center'],actual_core_faces_unchanged=b0['faces']==b1['faces'],actual_live_radius_old_m=op['live_radius_m'],actual_live_radius_new_m=np0['live_radius_m'],direct_local_support=runs))
# Independent exact owner displacement from same COMPLETE source rings
# used by original source_mounted_tracks, not generic station interpolation.
A=D/'ap3-dec28-rhodo-native-order-cold-native-author-v1/artist-specimen-receipt.json';assert sha(A)=='afd11675d8158069d078b2e8867ca717bcd59c76244527b4dbe8e866382a4f4f'
rows=json.loads(A.read_text())['actual_visible_source_actors'];moved=[]
for a in rows:
 i=a['axis'];j=a['site'];st=sites[j]['station'];delta=np.asarray(station(i,st))
 if np.linalg.norm(delta)<1e-12:continue
 us=skin.plans[i]['us'];complete=[k for ii,k in r if ii==i and len(r[ii,k])==skin.plans[i]['n']]
 lo=max(k for k in complete if us[k]<=st);hi=min(k for k in complete if us[k]>=st);t=(st-us[lo])/(us[hi]-us[lo])if hi!=lo else 0.
 true=(1-t)*(center(new,r[i,lo])-center(old,r[i,lo]))+t*(center(new,r[i,hi])-center(old,r[i,hi]))
 error=float(np.linalg.norm(delta-true))
 moved.append(dict(site=j,axis=i,lower_complete_ring=lo,upper_complete_ring=hi,proposed_translation=vec(delta),actual_complete_ring_translation=vec(true),actual_mount_displacement_error_m=error,pass_exact_complete_ring_mount=error<1e-9))
report=dict(scope='distinct V2 rigid dormant source direct wood/ring/cap and exact old existing leaf mounts; broad contact held; no native',source_sha256=sha(D/'floral_ap3_rhodo_juvenile_distal_internode_cogrowth_v2_dec28.py'),audit_sha256=sha(Path(__file__)),actual_original_native_author_sha256=sha(A),previous_direct_hold_sha256=sha(held),rigid_dormant_coordinate_checks=dormant,body_connection_metrics=metrics,tip_direct_connection_metrics=tips,actual_moved_existing_leaf_mounts=moved,pass_direct=all(x['pass_rigid_dormancy']for x in dormant)and all(x['all_axial_intervals_forward']and all(not y['normal_sign_reversals']and not y['new_collapsed']for y in x['local_triangle_checks'])for x in metrics)and all(all(z['new_neck_vertices_inside']==10 for z in x['direct_local_support'])for x in tips)and all(x['pass_exact_complete_ring_mount']for x in moved),previous_150s_nearby_foliage_contact_audit_held=True,native_acceptance=False)
o=D/'floral-ap3-rhodo-distal-v2-direct-mount-continuity-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print('DIRECT',report['pass_direct'],sha(o))
print('WOOD',[(x['axis'],x['all_axial_intervals_forward'],[(q['normal_sign_reversals'],q['new_collapsed'])for q in x['local_triangle_checks']])for x in metrics])
print('TIPS',[(x['axis'],[r['new_neck_vertices_inside']for r in x['direct_local_support']])for x in tips])
print('MOUNTS',[(x['site'],x['actual_mount_displacement_error_m'])for x in moved])
