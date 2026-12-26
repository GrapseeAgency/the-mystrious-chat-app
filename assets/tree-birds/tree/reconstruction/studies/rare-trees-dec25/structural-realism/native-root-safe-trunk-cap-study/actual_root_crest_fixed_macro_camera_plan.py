"""One source-derived fixed close camera for genuine root crest A/B.
Uses actual original profile azimuth and exact old + candidate root
geometry. The full tree is intentionally not in this diagnostic crop.
No native execution, image manipulation, ground or source modification.
"""
from pathlib import Path
import hashlib,json,sys,math
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';folder=root/'native-root-safe-trunk-cap-study'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
pre='jacaranda-v33'if slug=='jac'else'persian-v42';date=474 if slug=='jac'else 738
p=root/'jacaranda-v33-opaque-continued-bed-study'/('jacaranda-v33-actual-opaque-bed-candidate-proof.json'if slug=='jac'else'persian-v42-actual-bed-and-camera-limit-proof.json')
foot=folder/(pre+'-root-safe-trunk-cap-readable-patch.json');crest=folder/'root-crest-readable-plan-and-focal-attempt1'/(slug+'-readable-root-crest-plan.json')
archive=root/'persian-jacaranda-reviewed-v4-v3'/('jacaranda-v3-offline-precompute-attempt1'if slug=='jac'else'persian-v4-offline-precompute-attempt1')/'corrected-native-ring-arrays.npz'
pins={'jac':('b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4','4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c','e02234e087a05964a55f2719177df4ed0cb17fac7f226b376dcdcd6a349ebe12','1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'),'silk':('a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad','36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666','24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')}
assert [sha(q)for q in (p,foot,crest,archive)]==list(pins[slug])
g=read(p);f=read(foot);c=read(crest);assert g['source_master_sha256']==f['source_master_sha256']==c['source_master_sha256']
row=next(x for x in g['actual_selected_native_camera_pose_rows']if x['source_frame']==date)
M=np.asarray(row['matrix_world'],dtype='f8');assert M.shape==(4,4)
with np.load(archive,allow_pickle=False)as z:
 old={};new={}
 for i in range(7):
  d=z['axis_%04d_dates'%i];a=z['axis_%04d_rings'%i];j=int(np.flatnonzero(d==date)[0]);x=a[j].copy();y=x.copy()
  if i==0:
   q=next(q for q in f['actual_source_patch_rows']if q['source_stored_frame']==date)
   assert h(x[0])==q['exact_original_native_first_ring_float32_sha256'];y[0,:,2]=np.asarray(q['actual_target_new_Z_m'],dtype='f4');assert h(y[0])==q['exact_target_native_first_ring_float32_sha256']
  else:
   q=next(q for q in c['actual_root_source_patch_axes']if q['axis']==i)
   for r in q['actual_changed_root_keys']:
    if r['source_stored_frame']!=date:continue
    assert h(x)==r['old_native_full_key_sha256']
    for k,v in zip(r['actual_changed_ring_ids'],r['exact_target_Z_m']):y[k,:,2]=np.asarray(v,dtype='f4')
    assert h(y)==r['target_native_full_key_sha256']
  old[i]=x;new[i]=y
 # Full actual root toe geometries and first three bole rings, including
 # buried root tips. The rest of the tree is intentionally outside this
 # special diagnostic field; no geometry will be hidden in the renderer.
 x=np.concatenate([old[0][:3].reshape(-1,3)]+[old[i].reshape(-1,3)for i in range(1,7)]).astype('f8')
 y=np.concatenate([new[0][:3].reshape(-1,3)]+[new[i].reshape(-1,3)for i in range(1,7)]).astype('f8')
 both=np.concatenate((x,y))
# Retain actual profile camera azimuth. Elevate close view to show the
# entire root/soil contact area instead of the original nearly horizontal
# whole-plant direction. No different camera between before and after.
horiz=M[:3,2].copy();horiz[2]=0.;horiz/=np.linalg.norm(horiz);up=np.array([0.,0.,1.])
theta=math.radians(32.);back=horiz*math.cos(theta)+up*math.sin(theta)
right=np.cross(up,back);right/=np.linalg.norm(right);vertical=np.cross(back,right);vertical/=np.linalg.norm(vertical)
R=np.column_stack((right,vertical,back));assert np.max(abs(R.T@R-np.eye(3)))<1.e-12 and abs(np.linalg.det(R)-1.)<1.e-12
pcoords=both@R;lo=pcoords.min(0);hi=pcoords.max(0);scale=float(max(hi[0]-lo[0],hi[1]-lo[1])/.80)
focus=R@((lo+hi)*.5);eye=focus+back*3.;C=np.eye(4);C[:3,:3]=R;C[:3,3]=eye
width=height=512
def project(v):
 q=(v-eye)@R;p=np.column_stack((width*(.5+q[:,0]/scale),height*(.5-q[:,1]/scale),-q[:,2]))
 assert p[:,:2].min()>=width*.099 and p[:,:2].max()<=width*.901 and p[:,2].min()>.004
 return [np.min(p,axis=0).tolist(),np.max(p,axis=0).tolist()]
oldpix=project(x);newpix=project(y)
plane=g['actual_source_ground_outer_plane_z_m'];ray_hits=[]
for a in (-.5,0.,.5):
 for b in (-.5,0.,.5):
  o=eye+right*scale*a+vertical*scale*b
  t=(o[2]-plane)/back[2];h0=o-back*t
  assert o[2]>plane+.1 and .004<t<100. and np.linalg.norm(h0[:2])<g['actual_source_ground_original_radius_m']-.5
  ray_hits.append(dict(actual_plan_origin_z_m=float(o[2]),actual_plan_dist_to_local_reference_plane_m=float(t),actual_plan_hit_xy_radius_m=float(np.linalg.norm(h0[:2]))))
out=dict(scope='Exact source-derived fixed basal diagnostic camera, original profile azimuth, all true existing old and proposed candidate root toes and lowest three bole rings within the same uncropped root field. Intentional macro crop of upper tree. Native evaluated camera and terrain BVH verification and actual before-after rendering still needed. No image output.',source_master_sha256=g['source_master_sha256'],source_author_sha256=g['source_author_sha256'],source_actual_original_camera_proof_sha256=sha(p),source_root_foot_patch_sha256=sha(foot),source_root_crest_plan_sha256=sha(crest),source_exact_archive_sha256=sha(archive),source_frame=date,actual_original_root_key_geometry_sha256={str(i):h(old[i])for i in old},actual_candidate_root_key_geometry_sha256={str(i):h(new[i])for i in new},fixed_camera=dict(type='ORTHO',matrix_world=C.astype('f4').tolist(),ortho_scale_m=float(np.float32(scale)),clip_start_m=.004,clip_end_m=100.,resolution=[512,512],pitch_down_degrees=32.,same_actual_original_profile_azimuth=True,no_visible_source_geometries_hidden=True),actual_projected_old_root_and_basal_bbox_pixel_depth=oldpix,actual_projected_candidate_root_and_basal_bbox_pixel_depth=newpix,actual_plan_ground_reference_plane_hits=ray_hits)
print(json.dumps(out,ensure_ascii=False,indent=2))
