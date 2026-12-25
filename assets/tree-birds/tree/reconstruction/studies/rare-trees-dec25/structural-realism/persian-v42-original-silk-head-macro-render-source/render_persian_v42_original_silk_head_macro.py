"""Actual one original Persian Silk V4.2 head-1286 fixed native macro.

Must consume the actual passing root-reviewed original camera ray plan for
variant 2, not a fabricated view. No source actor omission, no crop or
lighting alteration, no source save. Genuine full-scene render-only exact
leaf instancing uses already pinned parent-aware geometry equality.
"""
from pathlib import Path
import hashlib,json,struct,sys,importlib.util
import bpy,numpy as np
from mathutils import Matrix,Vector
M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
I='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4'
CAM='830c819d71f2d0982201ec86b3fa526421d0aa6872feb19a5132a2cff3524e69'
ADAPTER='02019df15e96a6edf7774e0ed64874c3310b87cafae2f48a8c20ef328fe47e31'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
PURE='5cc9e93200cc7943d4ddbea5f1e5d254b386f4935ecb6a3a03cbe145ae9bf043'
H=dict(keys='7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2',young='e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715',emergence='49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627',season='2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3')
HEAD='Silk V3 • true attached silk head 1286';OWNER='Silk V3 • native subordinate branch 574';SHOT='silk-head-1286'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 with p.open('x')as f:f.write(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def xy(m):
 x=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',x);return x.reshape(-1,3)
def gate(o,f):
 a=o.animation_data.action;r=a.fcurves.find('hide_render',index=0);v=a.fcurves.find('hide_viewport',index=0)
 assert r and v and not r.mute and not v.mute
 r0=r.evaluate(f)>=.5;assert r0==(v.evaluate(f)>=.5);return bool(r0)
def points(v):
 p=18;rows=[('head_seat',v[:6].mean(0)),('peduncle',v[6:12].mean(0))]
 for f in range(15):
  p+=28;rows.append(('calyx_'+str(f),v[p+6:p+12].mean(0)))
  p+=18;n=17+(f+2)%9
  for u in sorted({n//4,3*n//4}):
   start=p+20*u;rows.append(('filament_'+str(f)+'_'+str(u),v[start+12:start+16].mean(0)))
  p+=20*n
 assert p==len(v)
 return rows
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==5
frame=int(args[0]);plan=Path(args[1]);psha=args[2];out=Path(args[3]);pure_path=Path(args[4])
assert frame in (498,510,534)and sha(plan)==psha and sha(pure_path)==PURE and out.is_dir()and not out.is_symlink()
p=read(plan);pure=read(pure_path)
assert p['source_master_sha256']==M and p['source_author_sha256']==A and p['source_identity_sha256']==I and p['source_stock_receipts']==H
assert p['selected_existing_head']==HEAD and p['existing_wood_owner']==OWNER and p['actual_variant']==2 and p['existing_wood_axis']==574 and p['actual_source_frames']==[498,510,534]
assert not p['occlusion_review_required']and p['actual_minimum_filament_ray_fraction']>=.30 and p['no_source_actor_hidden_or_modified']
pc=p['camera'];assert pc['resolution']==[768,768] and not pc['dof']and pc['clip_start_m']==.001 and pc['clip_end_m']==70. and .115<=pc['ortho_scale_m']<.29
assert pure['actual_source_actor']==HEAD and pure['actual_source_axis']==574 and pure['actual_source_original_owner_object']==OWNER
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
assert sha(P)==M and sha(AP)==A and sha(IP)==I
au=read(AP);assert au['species']=='Albizia julibrissin Durazz.'and au['sha256']==M
for phase,d in H.items():
 f=P.parent/('independent-stock-v42-'+phase+'-attempt1')/('native-v42-'+phase+'-reopen.json')
 assert sha(f)==d;q=read(f)
 assert q['phase']==phase and q['native_master_sha256']==M and q['native_author_sha256']==A and q['neutral_identity_sha256']==I and q['source_object_count']==5203
adapter=Path(__file__).resolve().parent/'exact_parent_aware_leaf_pose_instances.py'
assert sha(adapter)==ADAPTER
sp=importlib.util.spec_from_file_location('exact_leaf_render',adapter);assert sp and sp.loader
lm=importlib.util.module_from_spec(sp);sp.loader.exec_module(lm)
assert bpy.app.version_string=='4.3.2'and sha(Path(bpy.app.binary_path).resolve())==BINARY
D=bpy.data;S=bpy.context.scene
assert len(S.objects)==5203 and not D.libraries and S.camera.name==au['full_profile_camera']and(S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
assert S.render.use_motion_blur is False and S.render.pixel_aspect_x==S.render.pixel_aspect_y==1.
w=next(x for x in au['flower_anchor_witnesses']if x['name']==HEAD);assert w['axis']==574 and w['station']==.91 and au['stable_axis_history'][574]['native_object']==OWNER
o=D.objects[HEAD];owner=D.objects[OWNER];assert o.parent==owner and not o.constraints and not o.modifiers and not o.data.shape_keys and o.data.name==pure['actual_source_donor_mesh']
assert h(xy(o.data).tobytes())==pure['source_position_sha256']
S.frame_set(frame);bpy.context.view_layer.update();orig=S.camera
oldcam=[list(x)for x in orig.matrix_world];oldscale=orig.data.ortho_scale;names=set(x.name for x in S.objects)
pw=next(x for x in p['actual_source_pose_witnesses']if x['native_source_frame']==frame)
d=Vector(pc['camera_out_direction']);assert abs(d.length-1.)<1.e-5
def actual_pose():
 dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);q=owner.evaluated_get(dg)
 assert not gate(o,frame)and not gate(owner,frame)and not e.hide_render and not e.hide_viewport and not q.hide_render and not q.hide_viewport
 x=xy(e.data);assert h(x.tobytes())==pure['source_position_sha256']==pw['actual_source_mesh_local_position_sha256']
 mw=np.asarray(e.matrix_world,dtype='f8');pm=np.asarray(q.matrix_world,dtype='f8')
 assert np.max(np.abs(mw-np.asarray(pw['actual_original_world_matrix'])))<2.e-6
 W=au['stable_axis_history'];dep={}
 for i,k in enumerate(W):dep[i]=0 if i==0 else dep[k['parent']]+1
 n=13 if dep[574]<=2 else 9;k=11 if dep[574]<=1 else 7
 a=xy(q.data).reshape(n,k,3).astype('f8');c=(a@pm[:3,:3].T+pm[:3,3]).mean(axis=1)
 t=.91*(len(c)-1);i=min(len(c)-2,int(t));seat=c[i]*(i+1-t)+c[i+1]*(t-i)
 assert np.max(np.abs(seat-np.asarray(pw['actual_owner_seat_m'])))<3.e-6
 gap=float(np.linalg.norm(mw[:3,3]-seat));assert gap<5.e-5
 world=x.astype('f8')@mw[:3,:3].T+mw[:3,3]
 assert np.max(np.abs(np.stack((world.min(0),world.max(0)))-np.asarray(pw['actual_head_world_bbox_m'])))<3.e-6
 hits=[]
 for label,xyz in points(world):
  aim=Vector(xyz);hit,loc,norm,index,obj,mat=S.ray_cast(dg,aim+d*.52,-d,distance=.525)
  objname=obj.name if hit and obj else None;gap0=float((loc-aim).length)if hit else None
  ok=bool(hit and gap0<=.0045 and(objname==HEAD or(label=='head_seat'and objname==OWNER)))
  hits.append(dict(sample=label,first_hit_native_object=objname,first_hit_distance_from_target_m=gap0,target_head_surface_visible=ok))
 f=[k for k in hits if k['sample'].startswith('filament_')];assert len(f)==30
 ray=dict(actual_sample_count=len(hits),actual_filament_sample_count=30,actual_visible_filament_samples=sum(k['target_head_surface_visible']for k in f),actual_visible_head_or_owner_seat=hits[0]['target_head_surface_visible'],actual_ray_samples=hits)
 assert ray['actual_visible_filament_samples']/30>=.30 and ray['actual_visible_head_or_owner_seat']
 return dict(actual_head_world_matrix=mw.tolist(),actual_owner_world_matrix=pm.tolist(),actual_wood_owner_axis=574,actual_wood_owner_station=.91,actual_owner_seat_m=seat.tolist(),actual_owner_seat_error_m=gap,actual_head_geometry_hash=h(x.tobytes()),actual_fixed_direction_native_ray_witness=ray)
def compare_ray(a,b):
 for k in ('actual_sample_count','actual_filament_sample_count','actual_visible_filament_samples','actual_visible_head_or_owner_seat'):
  assert a[k]==b[k]
 for x,y in zip(a['actual_ray_samples'],b['actual_ray_samples']):
  for k in ('sample','first_hit_native_object','target_head_surface_visible'):assert x[k]==y[k]
  xx=x['first_hit_distance_from_target_m'];yy=y['first_hit_distance_from_target_m']
  assert ((xx is None and yy is None)or(xx is not None and yy is not None and abs(xx-yy)<5.e-5))
before=actual_pose();compare_ray(before['actual_fixed_direction_native_ray_witness'],p['actual_fixed_direction_scene_ray_tests'][str(frame)])
share=lm.share_exact_leaf_pose(S,au);after=actual_pose()
compare_ray(before['actual_fixed_direction_native_ray_witness'],after['actual_fixed_direction_native_ray_witness'])
assert all(before[k]==after[k]for k in before if k!='actual_fixed_direction_native_ray_witness')
assert share['all_pose_and_geometry_checks_passed']and share['all_original_wood_and_organ_parents_preserved']and share['all_source_leaves_retained']==3081 and share['all_source_actors_retained']==5203 and share['source_actor_omissions']==0
assert share['parent_aware_native_state_sha256']==share['parent_aware_native_post_state_sha256']and share['parent_aware_native_before']['actual_tracked_count']==5183 and share['unmodified_nonleaf_pre_pose_sha256']==share['unmodified_nonleaf_post_pose_sha256']
assert set(x.name for x in S.objects)==names and S.camera==orig and oldcam==[list(x)for x in orig.matrix_world]and oldscale==orig.data.ortho_scale
share['actual_native_current_head_attachment_and_ray_witness']=before
share['actual_native_current_head_unchanged_after_leaf_equality']=True
stem='%s-f%04d'%(SHOT,frame);geom=out/(stem+'-exact-parent-aware-geometry.json');write(geom,share)
data=D.cameras.new('Temporary exact fixed head 1286 macro');cam=D.objects.new('Temporary exact fixed head 1286 macro',data);S.collection.objects.link(cam)
cam.matrix_world=Matrix(pc['matrix_world']);data.type='ORTHO';data.ortho_scale=pc['ortho_scale_m'];data.clip_start=pc['clip_start_m'];data.clip_end=pc['clip_end_m'];data.dof.use_dof=False
S.camera=cam;S.render.resolution_x=S.render.resolution_y=768;S.render.resolution_percentage=100
assert len(S.objects)==5204 and set(x.name for x in S.objects)-names=={cam.name}
assert np.max(np.abs(np.asarray(cam.matrix_world)-np.asarray(pc['matrix_world'])))<1.e-6 and abs(cam.data.ortho_scale-pc['ortho_scale_m'])<2.e-8
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=16;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False
png=out/(stem+'.png');meta=out/(stem+'.json');assert not png.exists()and not meta.exists()
print('ACTUAL EXACT CURRENT ORIGINAL SILK MACRO GEOMETRY',frame,sha(geom),flush=True)
S.render.filepath=str(png);bpy.ops.render.render(write_still=True)
with png.open('rb')as f:head=f.read(29)
assert head[:8]==bytes.fromhex('89504e470d0a1a0a')and head[12:16]==b'IHDR'and list(struct.unpack('>II',head[16:24]))==[768,768]and head[24]==8 and head[25]==2
assert S.frame_current==frame and S.camera==cam and oldcam==[list(x)for x in orig.matrix_world]and oldscale==orig.data.ortho_scale
assert sha(P)==M and sha(AP)==A and sha(IP)==I and sha(plan)==psha
r=dict(scope='Actual original V4.2 full scene fixed local silk-head-1286 macro. Not edited anatomy, finished lifecycle, photoreal, or comparative candidate claim.',source_master_sha256=M,source_author_sha256=A,neutral_identity_sha256=I,actual_independent_reopen_receipts=H,actual_camera_plan_sha256=psha,actual_source_anatomy_pure_witness_sha256=PURE,shot_id=SHOT,selected_actual_head=HEAD,native_source_frame=frame,source_frame_series=p['actual_source_frames'],native_camera_matrix=[list(x)for x in cam.matrix_world],native_camera_ortho_scale_m=cam.data.ortho_scale,native_camera_clip=[cam.data.clip_start,cam.data.clip_end],dimensions=[768,768],samples=16,seed=579,renderer='Cycles CPU',stock_blender=bpy.app.version_string,official_binary_sha256=BINARY,native_denoising='OPENIMAGEDENOISE',motion_blur=False,source_actors_retained=5203,source_actor_omissions=0,geometry_proof_sha256=sha(geom),parent_aware_adapter_sha256=ADAPTER,camera_source_sha256=CAM,source_scene_saved=False,only_temporary_camera_and_render_settings_and_exact_render_leaf_instances_changed=True,synthetic_interpolation=False,raw_native_png_sha256=sha(png),raw_native_png_bytes=png.stat().st_size,raw_native_png_local_only=True)
write(meta,r);print('ACTUAL NATIVE ORIGINAL SILK HEAD MACRO',frame,sha(png),sha(meta),flush=True)
