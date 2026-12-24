"""One bounded slice of actual native provisional Jacaranda V2 lifecycle; never save the scene."""
from pathlib import Path
import bpy,hashlib,json,os,struct,sys
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def image_header(p):
 with p.open('rb')as fl:b=fl.read(24)
 assert b[:8]==bytes.fromhex('89504e470d0a1a0a')and b[12:16]==b'IHDR'
 return list(struct.unpack('>II',b[16:24]))
request=Path(sys.argv[sys.argv.index('--')+1]);q=read(request);plan=Path(q['plan'])
assert sha(plan)==q['plan_sha256'];p=read(plan);z=p['source'];st=p['film']
assert q['native_reopen_sha256']==z['native_reopen_sha256'] and q['taper_and_bed_reopen_sha256']==z['taper_and_bed_reopen_sha256']
master=Path(bpy.data.filepath);assert master.name==z['master_name'] and not master.is_symlink()
assert sha(master)==z['master_sha256'] and not bpy.data.libraries
root=master.parent;author=master.with_suffix('.author.json');proof=root/'neutral-factory-ui-identity-proof.json'
receipt=root/'independent-stock-reopen-v1'/'native-reopen.json'
taper=root/'independent-stock-reopen-v1'/'actual-live-taper-and-bed.json'
for file,key in [(author,'author_receipt_sha256'),(proof,'identity_byte_proof_sha256')]:
 assert not file.is_symlink() and sha(file)==z[key]
for file,key in [(receipt,'native_reopen_sha256'),(taper,'taper_and_bed_reopen_sha256')]:
 assert not file.is_symlink() and sha(file)==q[key]
a=read(author);n=read(proof);v=read(receipt);t=read(taper)
assert a['sha256']==n['clean_master_sha256']==n['original_exact_authored_master_sha256']==v['native_master_sha256']==t['master_sha256']==z['master_sha256']
assert n['matching_source_and_clean_bytes'] is True and n['actual_private_browser_path_count']==0
assert v['scientific_basis']==a['species']==z['species'] and len(v['true_native_sample_frames'])==8
assert t['original_rectangular_ground_elements_hidden'] is True
assert t['real_native_material_transparent_receding_ground'] is True
assert 'Provisional' in a['status'] and 'Provisional' in v['native_identity_status']
assert v['geometry_witnesses']['510']['organs']['flowers']['visible_geometry_count']>100
assert t['actual_evaluated_native_dates']['30']['trunk_base_max_actual_ring_diameter_mm']<15
S=bpy.context.scene
assert (S.frame_start,S.frame_end)==(1,840) and S.camera.name==a['full_profile_camera']==z['full_profile_camera']
assert S.render.fps==24 and abs(S.render.fps_base-1.)<1.e-7
official=p['official_runtime'];assert bpy.app.version_string.startswith('4.3.2')
assert Path(bpy.app.binary_path).resolve()==Path(official['binary_path'])
assert sha(Path(bpy.app.binary_path))==official['binary_sha256']
S.render.engine='CYCLES';S.render.resolution_x=st['width'];S.render.resolution_y=st['height'];S.render.resolution_percentage=100
S.cycles.samples=st['samples'];S.cycles.device='CPU';S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.seed=579
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
assert S.cycles.use_denoising and S.cycles.denoiser=='OPENIMAGEDENOISE'
S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.render.use_persistent_data=False
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.film_transparent=False
expected=[1+(2*i*839+335)//670 for i in range(336)]
for i,f in {11:27,12:30,13:32,204:510,310:774}.items():expected[i-1]=f
m=p['sampled_native_source_frame_map'];assert m==expected and all(y-x in(2,3)for x,y in zip(m,m[1:]))
shots=q['shots'];assert 1<=len(shots)<=12
ix=[s['output_index']for s in shots];assert ix==sorted(set(ix)) and not set(ix).intersection({12,204,310})
assert all(1<=s['output_index']<=336 and s['frame']==m[s['output_index']-1]and s['id']=='frame-%04d'%s['output_index']and s['camera']==z['full_profile_camera']for s in shots)
frames=request.parent/'frames';assert frames.is_dir()and not frames.is_symlink()
for row in shots:
 name=row['id'];f=row['frame']
 S.frame_set(f);bpy.context.view_layer.update();S.camera=bpy.data.objects[row['camera']]
 assert S.camera.type=='CAMERA' and S.camera.name==a['full_profile_camera']
 out=frames/(name+'.png');side=out.with_suffix('.json')
 assert not out.exists()and not side.exists()
 S.render.filepath=str(out);bpy.ops.render.render(write_still=True)
 dim=image_header(out);assert dim==[st['width'],st['height']]
 zrow=dict(master_sha256=z['master_sha256'],identity_byte_proof_sha256=z['identity_byte_proof_sha256'],author_receipt_sha256=z['author_receipt_sha256'],native_reopen_sha256=q['native_reopen_sha256'],taper_and_bed_reopen_sha256=q['taper_and_bed_reopen_sha256'],plan_sha256=q['plan_sha256'],native_source_frame=f,film_output_frame_index=row['output_index'],
  native_camera=S.camera.name,native_camera_matrix=[list(d)for d in S.camera.matrix_world],ortho_scale_m=S.camera.data.ortho_scale,
  stock_blender=bpy.app.version_string,renderer='Cycles',dimensions=dim,samples=st['samples'],native_seed=579,mode='film',native_denoising_enabled=True,native_denoiser_name='OPENIMAGEDENOISE',official_binary_sha256=official['binary_sha256'],stock_build_hash=bpy.app.build_hash.decode('ascii'),
  exact_actual_native_pose=True,synthetic_interpolation=False,static_filler_inserted=False,scene_edited_or_resaved=False,
  png_sha256=sha(out),png_bytes=out.stat().st_size)
 with side.open('x')as g:g.write(json.dumps(zrow,ensure_ascii=False,indent=2)+'\n')
 print('EXACT PROVISIONAL JACARANDA V2 STOCK NATIVE FILM FRAME',name,f,zrow['png_sha256'],flush=True)
assert sha(master)==z['master_sha256']
