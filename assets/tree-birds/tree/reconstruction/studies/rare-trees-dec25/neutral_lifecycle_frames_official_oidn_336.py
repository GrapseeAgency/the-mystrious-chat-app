"""Render explicit un-interpolated poses of a pinned neutral-UI derivative, never save the scene."""
from pathlib import Path
import bpy,hashlib,json,os,struct,sys
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def image_header(p):
 with p.open('rb')as fl:b=fl.read(24)
 assert b[:8]==bytes.fromhex('89504e470d0a1a0a')and b[12:16]==b'IHDR'
 return list(struct.unpack('>II',b[16:24]))
req=Path(sys.argv[sys.argv.index('--')+1]);q=read(req)
master=Path(bpy.data.filepath);assert master.name.endswith('-native-v1-neutral-ui.blend') and not master.is_symlink()
assert sha(master)==q['neutral_master_sha256'] and not bpy.data.libraries
a=read(master.with_suffix('.author.json'));assert sha(master.with_suffix('.author.json'))==q['author_receipt_sha256']
assert a['sha256']==q['neutral_master_sha256']
mp=master.parent/'neutral-factory-ui-proof.json';assert sha(mp)==q['neutral_metadata_byte_proof_sha256']
assert read(mp)['derived_native_sha256']==q['neutral_master_sha256']
vp=Path(q['neutral_independent_reopen_receipt']);assert sha(vp)==q['neutral_independent_reopen_receipt_sha256']
v=read(vp);assert v['native_master_sha256']==q['neutral_master_sha256'] and len(v['true_native_sample_frames'])==8
S=bpy.context.scene;assert (S.frame_start,S.frame_end)==(1,840) and S.camera.name==a['full_profile_camera']
assert S.render.fps==24 and abs(S.render.fps_base-1.)<1.e-7
assert bpy.app.version_string.startswith('4.3.2')
assert Path(bpy.app.binary_path).resolve()==Path(q['official_binary_path'])
assert sha(Path(bpy.app.binary_path))==q['official_binary_sha256']
S.render.engine='CYCLES';S.render.resolution_x=q['width'];S.render.resolution_y=q['height'];S.render.resolution_percentage=100
S.cycles.samples=q['samples'];S.cycles.device='CPU';S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.seed=579
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
assert S.cycles.use_denoising and S.cycles.denoiser=='OPENIMAGEDENOISE'
S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.film_transparent=False
mode=q['mode'];limit={'scout':3,'detail':1,'film':4}[mode]
assert 1<=len(q['shots'])<=limit
root=req.parent.parent;frames=root/'frames';assert frames.is_dir()and not frames.is_symlink()
def expected_source(i):return 1+(2*(i-1)*839+335)//(2*335)
for row in q['shots']:
 name=row['id'];f=int(row['frame']);ix=row.get('output_frame_index')
 assert 1<=f<=840
 if mode=='film':
  assert isinstance(ix,int) and 1<=ix<=336 and f==expected_source(ix) and name=='frame-%04d'%ix
 else:assert ix is None
 S.frame_set(f);bpy.context.view_layer.update();S.camera=bpy.data.objects[row['camera']]
 assert S.camera.type=='CAMERA'
 if mode in ('film','scout'):assert S.camera.name==a['full_profile_camera']
 p=req.parent/(name+'.png');out=frames/(name+'.png');side=out.with_suffix('.json')
 assert not p.exists() and not out.exists()and not side.exists()
 S.render.filepath=str(p);bpy.ops.render.render(write_still=True)
 dim=image_header(p);assert dim==[q['width'],q['height']]
 digest=sha(p);size=p.stat().st_size
 os.link(p,out)
 z=dict(neutral_native_master_sha256=q['neutral_master_sha256'],neutral_metadata_byte_proof_sha256=q['neutral_metadata_byte_proof_sha256'],
  neutral_independent_reopen_receipt_sha256=q['neutral_independent_reopen_receipt_sha256'],author_receipt_sha256=q['author_receipt_sha256'],
  plan_sha256=q['plan_sha256'],native_source_frame=f,film_output_frame_index=ix,
  native_camera=S.camera.name,native_camera_matrix=[list(d)for d in S.camera.matrix_world],ortho_scale_m=S.camera.data.ortho_scale,
  stock_blender=bpy.app.version_string,renderer='Cycles',dimensions=dim,samples=q['samples'],native_seed=579,mode=mode,native_denoising_enabled=True,native_denoiser_name='OPENIMAGEDENOISE',official_binary_sha256=q['official_binary_sha256'],stock_build_hash=bpy.app.build_hash.decode('ascii'),
  exact_actual_native_pose=True,synthetic_interpolation=False,static_filler_inserted=False,scene_edited_or_resaved=False,
  png_sha256=digest,png_bytes=size)
 with side.open('x')as g:g.write(json.dumps(z,ensure_ascii=False,indent=2)+'\n')
 print('EXACT STOCK NATIVE NEUTRAL FRAME',name,'original',f,'output',ix,digest,flush=True)
assert sha(master)==q['neutral_master_sha256']
