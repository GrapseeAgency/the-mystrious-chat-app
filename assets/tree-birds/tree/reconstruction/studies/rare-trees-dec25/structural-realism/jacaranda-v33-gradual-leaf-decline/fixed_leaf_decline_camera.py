"""Source-only fixed portrait camera for Jac first-life leaf-decline A/B slice.
Actual root-assigned camera-only slot on exact future native scenes; no render/save.
"""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
from mathutils import Matrix,Vector
DATES=(451,462,474,486,498,510,702,726,738,750,762,774)
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def verify_source(mode,ms,as_,ns):
 P=Path(bpy.data.filepath);ap=P.with_suffix('.author.json');ip=P.parent/'neutral-factory-ui-identity-proof.json'
 assert sha(P)==ms and sha(ap)==as_ and sha(ip)==ns
 A=read(ap);p=read(ip)
 assert A['sha256']==ms and A['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional'in A['status']
 assert p['clean_master_sha256']==ms and p['author_receipt_sha256']==as_ and p['actual_private_browser_path_count']==0
 assert A['supported_juvenile_emergence_revision']['actual_organ_native_parent_bindings']==9092
 assert A['first_displayed_reproductive_crop_revision']['original_prior_unshown_dry_crop_actors_zeroed']==118
 if mode=='verify-candidate':
  r=A['gradual_dry_leaf_decline_revision'];assert r['exact_leaf_decline_kernel_sha256']=='2a981be16d3152f10e66856811af42697660e37772faec622b1137923c5fbe4b'
  assert r['existing_actual_leaf_actor_count']==6128 and r['existing_leaf_native_mesh_ids_and_parent_bindings_unchanged']
  assert r['all_existing_native_flower_and_current_crop_action_mesh_parent_signatures_unchanged_count']==2964 and r['existing_scene_actor_ids_and_camera_actions_unchanged']
 return A
def gate(o,f):
 a=o.animation_data.action
 r=a.fcurves.find('hide_render',index=0);v=a.fcurves.find('hide_viewport',index=0);assert r and v and not r.mute and not v.mute
 x=(r.evaluate(float(f))>=.5,v.evaluate(float(f))>=.5);assert x[0]==x[1];return x[0]
def frozen_original(A):
 S=bpy.context.scene;S.frame_set(451);bpy.context.view_layer.update()
 c=bpy.data.objects[A['full_profile_camera']]
 assert S.camera==c and c.type=='CAMERA'and c.data.type=='ORTHO'
 frame=np.asarray([list(v)for v in c.data.view_frame(scene=S)],dtype='f8')
 bounds=[float(frame[:,0].min()),float(frame[:,0].max()),float(frame[:,1].min()),float(frame[:,1].max())]
 return dict(original_native_profile_camera=c.name,frozen_original_source_date=451,
 matrix_world=[list(x)for x in c.matrix_world],camera_type='ORTHO',ortho_scale_m=float(c.data.ortho_scale),shift_x=float(c.data.shift_x),shift_y=float(c.data.shift_y),
 clip_start_m=float(c.data.clip_start),clip_end_m=float(c.data.clip_end),sensor_fit=c.data.sensor_fit,sensor_width=float(c.data.sensor_width),sensor_height=float(c.data.sensor_height),
 dof=False,portrait_dimensions=[360,612],native_original_camera_local_frame_bounds=bounds)
def projection(A,camera):
 S=bpy.context.scene;D=bpy.data;m=np.linalg.inv(np.asarray(camera['matrix_world'],dtype='f8'))
 xmin,xmax,ymin,ymax=camera['native_original_camera_local_frame_bounds']
 assert xmax>xmin and ymax>ymin
 all_actors=[('wood',w,D.objects[w['native_object']])for w in A['stable_axis_history']]
 for kind,key in [('leaf','leaf_anchor_witnesses'),('bloom','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
  all_actors.extend((kind,w,D.objects[w['name']])for w in A[key])
 assert len(all_actors)==9894
 poses={}
 for f in DATES:
  S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
  bounds=[];counts={};outside={};hidden=0
  for kind,w,o in all_actors:
   if gate(o,f):hidden+=1;continue
   e=o.evaluated_get(g);assert not e.hide_render and not e.hide_viewport
   transform=np.asarray(e.matrix_world,dtype='f8')
   if np.max(np.linalg.norm(transform[:3,:3],axis=0))<1.e-10:continue
   q=np.asarray([list(v)for v in e.bound_box],dtype='f8')
   assert q.shape==(8,3)and np.isfinite(q).all()
   world=q@transform[:3,:3].T+transform[:3,3]
   cam=world@m[:3,:3].T+m[:3,3];uv=np.column_stack(((cam[:,0]-xmin)/(xmax-xmin),(cam[:,1]-ymin)/(ymax-ymin)))
   bb=[float(uv[:,0].min()),float(uv[:,0].max()),float(uv[:,1].min()),float(uv[:,1].max())];bounds.append(bb)
   counts[kind]=counts.get(kind,0)+1
   if bb[0]<0 or bb[1]>1 or bb[2]<0 or bb[3]>1:outside[kind]=outside.get(kind,0)+1
  b=np.asarray(bounds,dtype='f8');assert len(b)>0
  poses[str(f)]=dict(actual_native_nonzero_visible_actor_counts=counts,actual_hidden_gate_count=hidden,
   conservative_actual_visible_native_mesh_bbox_projected_bounds=[float(b[:,0].min()),float(b[:,1].max()),float(b[:,2].min()),float(b[:,3].max())],
   conservative_actual_actor_bbox_outside_count=outside)
 return poses
def create_fixed_render_camera(plan_path,plan_sha):
 p=Path(plan_path);assert sha(p)==plan_sha
 d=read(p);q=d['fixed_camera'];S=bpy.context.scene;D=bpy.data
 assert S.frame_current in DATES and S.frame_subframe==0.
 name='Temporary Jac fixed dry-decline comparison';assert name not in D.objects and name not in D.cameras
 c=D.cameras.new(name);c.type='ORTHO';c.ortho_scale=q['ortho_scale_m'];c.shift_x=q['shift_x'];c.shift_y=q['shift_y'];c.clip_start=q['clip_start_m'];c.clip_end=q['clip_end_m']
 c.sensor_fit=q['sensor_fit'];c.sensor_width=q['sensor_width'];c.sensor_height=q['sensor_height'];c.dof.use_dof=False
 o=D.objects.new(name,c);S.collection.objects.link(o);o.matrix_world=Matrix(q['matrix_world']);S.camera=o
 S.render.resolution_x=360;S.render.resolution_y=612;S.render.resolution_percentage=100
 bpy.context.view_layer.update()
 assert np.max(np.abs(np.asarray(o.matrix_world,dtype='f8')-np.asarray(q['matrix_world'],dtype='f8')))<2.e-6
 return o
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:];assert len(args)in (5,7)
 mode,outarg,ms,as_,ns=args[:5];assert mode in ('derive-baseline','verify-candidate')
 assert (mode=='derive-baseline'and len(args)==5)or(mode=='verify-candidate'and len(args)==7)
 A=verify_source(mode,ms,as_,ns)
 out=Path(outarg);assert out.parent.is_dir()and not out.exists()and not out.is_symlink()
 S=bpy.context.scene;entry=S.frame_current;cam=S.camera;dims=(S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)
 try:
  S.render.resolution_x=360;S.render.resolution_y=612;S.render.resolution_percentage=100
  camera=frozen_original(A)
  if mode=='verify-candidate':
   priorpath=Path(args[5]);assert sha(priorpath)==args[6];prior=read(priorpath)
   assert prior['mode']=='derive-baseline'and prior['native_source_sha256']==A['gradual_dry_leaf_decline_revision']['exact_supported_first_life_predecessor_master_sha256']
   assert prior['fixed_camera']==camera,'Historical profile camera not identical; review before comparison'
  poses=projection(A,camera)
  b=np.asarray([v['conservative_actual_visible_native_mesh_bbox_projected_bounds']for v in poses.values()])
  union=[float(b[:,0].min()),float(b[:,1].max()),float(b[:,2].min()),float(b[:,3].max())]
  result=dict(mode=mode,native_source_sha256=ms,actual_author_receipt_sha256=as_,actual_neutral_identity_sha256=ns,source_dates=list(DATES),fixed_camera=camera,actual_native_bbox_visibility_witnesses=poses,
   conservative_actual_source_projection_union=union,fixed_profile_frame_whole_visible_bbox_fit=union[0]>=0 and union[1]<=1 and union[2]>=0 and union[3]<=1,
   scope='Actual native conservative visible mesh bbox projection only. Fixed original f451 profile matrix and intrinsics, same physical source dates, no per-frame zoom/crop. No rendered image, whole collision, photoreal or pollination claim. If old or new source bounds outside, review one common widened fixed camera for both before matched render, never separately crop.')
  if mode=='verify-candidate':result['exact_baseline_fixed_camera_plan_sha256']=args[6]
 finally:
  S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=dims;S.frame_set(entry);bpy.context.view_layer.update();assert S.camera==cam
 with out.open('x')as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print('EXACT NATIVE JAC FIXED CAMERA COMPARISON PLAN',mode,out.name,flush=True)
