"""One actual fixed-camera Persian V4.2 native birth-collar local still.
Require future actual birth-collar camera-only native plan, actual stock source
receipts, parent-aware exact linked leaf geometry before render. No scene save.
"""
from pathlib import Path
import bpy,hashlib,json,struct,sys,importlib.util
import numpy as np
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 with p.open('x')as f:f.write(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def module(path,dig,label):
 assert sha(path)==dig
 sp=importlib.util.spec_from_file_location(label,path);assert sp and sp.loader
 m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
MASTER='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
AUTHOR='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
IDENTITY='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4'
H={'keys':'7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2','young':'e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715','emergence':'49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627'}
CAMERA='7dcb70cca5959d3aa9f4f698ade05819ecd8c2194a676000c455e273cc201286'
ADAPTER='02019df15e96a6edf7774e0ed64874c3310b87cafae2f48a8c20ef328fe47e31'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==4
frame=int(args[0]);plan_path=Path(args[1]);plan_sha=args[2];out=Path(args[3])
assert sha(plan_path)==plan_sha and out.is_dir()and not out.is_symlink()
p=read(plan_path);assert p['shot_id']=='birth-collar'and p['view']=='fixed-world supported branch birth'
assert p['source_frames']==[335,336,339,342,345,348,350] and frame in p['source_frames']
assert p['child_axis_id']==181 and p['parent_axis_id']==174
assert p['occlusion_review_required']is False,'Actual camera ray gate needs review before rendering'
assert p['source_master_sha256']==MASTER and p['author_receipt_sha256']==AUTHOR and p['neutral_identity_sha256']==IDENTITY
root=Path(__file__).resolve().parent
cm=module(root/'actual_v42_supported_close_camera.py',CAMERA,'actual_close_camera')
lm=module(root/'exact_parent_aware_leaf_pose_instances.py',ADAPTER,'exact_parent_aware_leaf_render')
master=Path(bpy.data.filepath);author=master.with_suffix('.author.json');ident=master.parent/'neutral-factory-ui-identity-proof.json'
assert sha(master)==MASTER and sha(author)==AUTHOR and sha(ident)==IDENTITY
A,pins=cm.check_receipts(H,('keys','young','emergence'))
assert p['required_independent_reopen_receipts']==pins and A['species']=='Albizia julibrissin Durazz.'
assert bpy.app.version_string=='4.3.2'and sha(Path(bpy.app.binary_path).resolve())==BINARY
S=bpy.context.scene;D=bpy.data;assert len(S.objects)==5203 and not D.libraries
assert S.camera.name==A['full_profile_camera'] and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
assert S.render.use_motion_blur is False and S.render.pixel_aspect_x==S.render.pixel_aspect_y==1.
S.frame_set(frame);bpy.context.view_layer.update();original=S.camera
original_camera_matrix=[list(x)for x in original.matrix_world];original_ortho=original.data.ortho_scale;original_names=set(o.name for o in S.objects)
share=lm.share_exact_leaf_pose(S,A)
assert share['all_pose_and_geometry_checks_passed']is True and share['all_original_wood_and_organ_parents_preserved']is True
assert share['all_source_leaves_retained']==3081 and share['all_source_actors_retained']==5203 and share['source_actor_omissions']==0
assert share['parent_aware_native_state_sha256']==share['parent_aware_native_post_state_sha256']
assert share['parent_aware_native_before']['actual_tracked_count']==5183
assert share['unmodified_nonleaf_pre_pose_sha256']==share['unmodified_nonleaf_post_pose_sha256']
assert S.camera==original and original_camera_matrix==[list(x)for x in original.matrix_world] and original_ortho==original.data.ortho_scale
assert set(o.name for o in S.objects)==original_names
stem='birth-collar-f%04d'%frame
geom=out/(stem+'-exact-parent-aware-geometry.json');write(geom,share)
cam=cm.create_temporary_render_camera(plan_path,plan_sha,H)
assert len(S.objects)==5204 and S.camera==cam and set(o.name for o in S.objects)-original_names=={cam.name}
assert S.render.resolution_x==S.render.resolution_y==768 and S.render.resolution_percentage==100
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=16;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
assert S.cycles.use_denoising and S.cycles.denoiser=='OPENIMAGEDENOISE'
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False
png=out/(stem+'.png');meta=out/(stem+'.json');assert not png.exists()and not meta.exists()
print('ACTUAL PERSIAN V4.2 EXACT PARENT-AWARE BIRTH COLLAR GEOMETRY',frame,sha(geom),flush=True)
S.render.filepath=str(png);bpy.ops.render.render(write_still=True)
with png.open('rb')as f:h=f.read(29)
assert h[:8]==bytes.fromhex('89504e470d0a1a0a')and h[12:16]==b'IHDR'and list(struct.unpack('>II',h[16:24]))==[768,768] and h[24]==8 and h[25]==2
assert S.frame_current==frame and S.camera==cam and original_camera_matrix==[list(x)for x in original.matrix_world]and original_ortho==original.data.ortho_scale
assert sha(master)==MASTER and sha(author)==AUTHOR and sha(ident)==IDENTITY and sha(plan_path)==plan_sha
r=dict(scope='Actual native local matched birth-collar diagnostic still, exact actual source and fixed camera; not a finished lifecycle film or photorealism claim.',source_master_sha256=MASTER,source_author_sha256=AUTHOR,neutral_identity_sha256=IDENTITY,actual_independent_reopen_receipts=pins,actual_camera_plan_sha256=plan_sha,shot_id='birth-collar',native_source_frame=frame,source_frame_series=p['source_frames'],native_parent_axis_id=174,native_child_axis_id=181,native_camera_matrix=[list(x)for x in cam.matrix_world],native_camera_ortho_scale_m=cam.data.ortho_scale,native_camera_clip=[cam.data.clip_start,cam.data.clip_end],dimensions=[768,768],samples=16,seed=579,renderer='Cycles CPU',stock_blender=bpy.app.version_string,official_binary_sha256=BINARY,native_denoising='OPENIMAGEDENOISE',motion_blur=False,source_actors_retained=5203,source_actor_omissions=0,geometry_proof_sha256=sha(geom),parent_aware_adapter_sha256=ADAPTER,camera_source_sha256=CAMERA,source_scene_modified_or_saved=False,synthetic_interpolation=False,raw_native_png_sha256=sha(png),raw_native_png_bytes=png.stat().st_size,raw_native_png_local_only=True)
write(meta,r);print('ACTUAL PERSIAN V4.2 MATCHED BIRTH COLLAR NATIVE STILL',frame,sha(png),sha(meta),flush=True)
