#!/usr/bin/env python3
"""Pure geometry overlay for authored juvenile Profile, using its own exact actors."""
import collections
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
from scipy.spatial import ConvexHull

EXPECTED=[
 '4ae3a0f15f1bf8cb93f76e0ce44aa0bb3905ac95624648f4fb4f56a624bac8b0',
 '28db0287a3d520e91961e70ceb408c0bb9c11c0f97def452f102c1895e6293ac',
 '45538edd7a2fba4726acbd297441bc3d00d6034c6ea488992166fc88da0410f9',
]
if len(sys.argv)!=5:raise SystemExit('usage: producer EXACT_F3770 EXACT_F6250 F6250_FAR_DELTA NEW_F3770_FAR_DELTA')
base,prior,prior_far,out=map(Path,sys.argv[1:])
assert not out.exists()
def digest(b):return hashlib.sha256(b).hexdigest()
for name,e in zip((base,prior,prior_far),EXPECTED):
 with name.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==e
def checked(z,d):
 b=z.read(d['path']);assert len(b)==d['bytes'] and digest(b)==d['sha256'];return b
def metadata(z):return json.loads(z.read('stage.json'))

with ZipFile(base) as z, ZipFile(prior) as p, ZipFile(prior_far) as delta:
 a=metadata(z); b=metadata(p); d=metadata(delta)
 assert (a['frame'],b['frame'],d['frame'])==(3770,6250,6250)
 assert a['source_sha256']==b['source_sha256']==d['source_sha256']
 assert a['coordinates']==b['coordinates'] and a['trunk_world_matrix']==b['trunk_world_matrix']
 assert d['presentation_lod']['source_archive_sha256']==EXPECTED[1]
 assert a['camera']['name']=='Grove • full profile' and a['camera']['raster']==[752,1482] and a['camera']['type']=='ORTHO'
 assert a['camera_provenance']['separate_historical_diagnostic_raster']==[203,400]
 raw=checked(z,a['rows']); rows=[json.loads(l) for l in raw.splitlines()]
 counts=collections.Counter(r['mesh'] for r in rows)
 assert len(rows)==4915
 C=np.array(a['camera']['projection_matrix']).reshape(4,4)@np.linalg.inv(np.array(a['camera']['world_matrix']).reshape(4,4))
 angles=np.linspace(0,2*np.pi,64,endpoint=False);dirs=np.column_stack((np.cos(angles),np.sin(angles)))
 stat={}; overlays={}
 for juvenile,older in ((1028,1035),(1029,1037)):
  mesh=a['prototype_table'][juvenile]; full=b['prototype_table'][older]; opt=d['prototype_table'][older]
  assert mesh['source_mesh']==full['source_mesh']==opt['source_mesh']
  assert mesh['counts']==full['counts']
  assert mesh['streams'].keys()==full['streams'].keys()
  for k, desc in mesh['streams'].items():
   old=full['streams'][k]
   assert checked(z,desc)==checked(p,old)
  assert [k for k,_ in mesh['uv_layers']]==[k for k,_ in full['uv_layers']]
  for (_,desc),(_,old) in zip(mesh['uv_layers'],full['uv_layers']):
   assert checked(z,desc)==checked(p,old)
  V=np.frombuffer(checked(z,mesh['streams']['xyz_f32']),'<f4').astype(float).reshape(-1,3)
  CV=np.frombuffer(checked(z,mesh['streams']['corner_vertex_i32']),'<i4')
  TF=np.frombuffer(checked(z,mesh['streams']['triangle_face_i32']),'<i4')
  TC=np.frombuffer(checked(z,mesh['streams']['triangle_corner_i32']),'<i4').reshape(-1,3)
  FM=np.frombuffer(checked(z,mesh['streams']['face_material_i32']),'<i4')
  ix=checked(delta,opt['streams']['triangle_corner_i32']); face=checked(delta,opt['streams']['triangle_face_i32'])
  new=np.frombuffer(ix,'<i4').reshape(-1,3); face_i=np.frombuffer(face,'<i4')
  assert 0<=new.min()<=new.max()<len(CV) and 0<=face_i.min()<=face_i.max()<len(FM)
  role=FM[face_i]; assert set(map(int,role))=={0,1,2,3}
  basepts=V[:,0]<=.003
  lo_skin=CV[new[role==0]]; hi_skin=CV[TC[FM[TF]==0]]
  def edge_set(faces):
   return {tuple(sorted((int(n[k]),int(n[(k+1)%3])))) for n in faces for k in range(3)
           if basepts[n[k]] and basepts[n[(k+1)%3]] and n[k]!=n[(k+1)%3]}
  orig_basal={tuple(int(x) for x in row) for row in TC[FM[TF]==0] if basepts[CV[row]].all()}
  far_basal={tuple(int(x) for x in row) for row in new[role==0] if basepts[CV[row]].all()}
  edges=edge_set(hi_skin)
  assert orig_basal==far_basal and edges.issubset(edge_set(lo_skin))
  assert (len(orig_basal),len(edges))==({1028:(588,914),1029:(576,896)}[juvenile])
  placed=[r for r in rows if r['mesh']==juvenile]
  assert len(placed)==1342 and all(r['source_carrier'][0]=='Profile / Nursery flush' for r in placed)
  assert all(r['effective_slots']==placed[0]['effective_slots'] for r in placed)
  names=[q[1][0] for q in placed[0]['effective_slots']]
  assert names==['Velvet / tawny stipule','Velvet / honey','Velvet / silver','Velvet / dusk']
  W=np.array([r['matrix_world'] for r in placed]).reshape(-1,4,4)
  # Every basal triangle retains exact corner order, vertex position and its
  # exact original actor world matrix. Compare actual authored stage world points.
  pts=np.array(sorted(orig_basal)); alt=np.array(sorted(far_basal))
  hom=lambda q:np.c_[V[CV[q].ravel()],np.ones(q.size)]
  seat_change=0.
  H,J=hom(pts),hom(alt)
  for i in range(0,len(W),64):
   seat_change=max(seat_change,float(np.max(np.abs(W[i:i+64]@H.T-W[i:i+64]@J.T))))
  assert seat_change==0.
  # 168 CSS px height ×2 DPR; NDC maps to +/- half the physical raster height.
  P=(C@W)[:,:2,:3]*np.array([752,1482])[None,:,None]*168/1482
  hard=np.array([[x,y,v] for x in (V[:,0].min(),V[:,0].max()) for y in (V[:,1].min(),V[:,1].max()) for v in (V[:,2].min(),V[:,2].max())])
  footprint=float(np.ptp(P@hard.T,axis=2).max())
  all_hull=V[ConvexHull(V).vertices];far=V[np.unique(CV[new])];far_hull=far[ConvexHull(far).vertices]
  loss=0.
  for i in range(0,len(P),64):
   q=dirs@P[i:i+64]
   upper=lambda hull:np.einsum('ndk,vk->ndv',q,hull).max(2)
   loss=max(loss,float(np.max(upper(all_hull)-upper(far_hull))))
  assert footprint<=.5 and loss<=.025
  for key, chunk in (('triangle_corner_i32',ix),('triangle_face_i32',face)):
   val=mesh['streams'][key]; overlays[val['path']]=chunk;val.update(bytes=len(chunk),sha256=digest(chunk))
  mesh['counts']['triangle']=len(new)
  stat[juvenile]={'same_exact_original_streams_as_f6250_prototype':older,'source_actor_rows':len(placed),
   'original_role_names':names,'kept_triangles_per_role':{str(i):int((role==i).sum()) for i in range(4)},
   'exact_basal_skin_triangles':len(orig_basal),'exact_basal_skin_indexed_triangle_edges':len(edges),
   'native_world_position_seat_stream_delta_m':seat_change,'max_original_aabb_side_device_px':footprint,
   'max_64_direction_convex_support_loss_device_px':loss}
 expanded=sum(p0['counts']['triangle']*counts[p0['index']] for p0 in a['prototype_table'])
 assert len(overlays)==4 and expanded==4949414 and expanded<=6500000
 a['presentation_lod']={'mode':'f3770-fixed-camera-stipule-index-delta-v1','source_archive_sha256':EXPECTED[0],
  'prior_verified_same_donor_archive_sha256':EXPECTED[1],'prior_validated_indices_sha256':EXPECTED[2],
  'not_original_geometry':True,'fit_height_max_css_px':168,'device_pixel_ratio_max':2,
  'requires_exact_source_projection_and_rotation':True,'zoom_yaw_pan_prohibited':True,
  'camera':a['camera']['name'],'camera_raster':[752,1482],
  'unchanged_actor_bytes':a['rows']['sha256'],'draw_triangle_count':expanded,
  'optical_caps':{'maximum_aabb_side_px':.5,'maximum_sampled_64_direction_convex_support_loss_px':.025},
  'scope':'Only two genuine stipule index streams approximated; original early cups, young-tip parts, entire wood and environment stay exact. No original material or pigment reproduction.',
  'seat_scope':'Preserves exact original basal skin triangles and transformed world points, not a proven twig weld or substrate contact.',
  'prototypes':stat}
 overlays['stage.json']=json.dumps(a,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':')).encode()
 with ZipFile(out,'x') as w:
  for name,body in sorted(overlays.items()):
   member=ZipInfo(name,(1980,1,1,0,0,0));member.create_system=3;member.external_attr=0o600<<16
   w.writestr(member,body,compress_type=ZIP_DEFLATED,compresslevel=6)
 print(json.dumps(a['presentation_lod'],sort_keys=True))
 print(out.stat().st_size,digest(out.read_bytes()))
