"""One bounded V3.1 native film slice, exact per-frame linked geometry; restore original native mesh links after each actual pose; never save."""
from pathlib import Path
import bpy,hashlib,json,os,struct,sys,importlib.util
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def image_header(p):
 with p.open('rb')as fl:b=fl.read(24)
 assert b[:8]==bytes.fromhex('89504e470d0a1a0a')and b[12:16]==b'IHDR'
 return list(struct.unpack('>II',b[16:24]))
request=Path(sys.argv[sys.argv.index('--')+1]);q=read(request);plan=Path(q['plan'])
assert sha(plan)==q['plan_sha256'];p=read(plan);z=p['source'];st=p['film']
master=Path(bpy.data.filepath);assert master.name==z['master_name'] and not master.is_symlink()
assert sha(master)==z['master_sha256'] and not bpy.data.libraries
root=master.parent;author=master.with_suffix('.author.json');proof=root/'neutral-factory-ui-identity-proof.json'
receipt=root/'independent-stock-reopen-v1'/'native-reopen.json'
taper=root/'independent-stock-reopen-v1'/'actual-live-taper-and-bed.json'
for file,key in [(author,'author_receipt_sha256'),(proof,'identity_byte_proof_sha256'),(receipt,'native_reopen_sha256'),(taper,'taper_and_bed_reopen_sha256')]:
 assert not file.is_symlink() and sha(file)==z[key]
a=read(author);n=read(proof);v=read(receipt);t=read(taper)
assert a['sha256']==n['clean_master_sha256']==n['original_exact_authored_master_sha256']==v['native_master_sha256']==t['master_sha256']==z['master_sha256']
assert n['matching_source_and_clean_bytes'] is True and n['actual_private_browser_path_count']==0
assert v['scientific_basis']==a['species']==z['species'] and len(v['true_native_sample_frames'])==8
assert t['original_rectangular_ground_elements_hidden'] is True
assert t['real_native_material_transparent_receding_ground'] is True
assert v['geometry_witnesses']['30']['organs']['leaves']['worst_attachment_axis_residual_mm']==z['early_leaf_attachment_axis_residual_mm_to_inspect']
hp=Path(__file__).with_name('exact_native_leaf_pose_instances.py')
assert sha(hp)==p['exact_linked_leaf_adapter_sha256']
spec=importlib.util.spec_from_file_location('exact_leaf_pose_instances',hp);assert spec and spec.loader
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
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
S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.film_transparent=False
expected=[1+(2*i*839+335)//670 for i in range(336)]
for i,f in {11:27,12:30,13:32,295:738}.items():expected[i-1]=f
m=p['sampled_native_source_frame_map'];assert m==expected and all(y-x in(2,3)for x,y in zip(m,m[1:]))
shots=q['shots'];assert 1<=len(shots)<=2
ix=[s['output_index']for s in shots];assert ix==sorted(set(ix)) and not set(ix).intersection({12,214,295})
assert all(1<=s['output_index']<=336 and s['frame']==m[s['output_index']-1]and s['id']=='frame-%04d'%s['output_index']and s['camera']==z['full_profile_camera']for s in shots)
assert not S.render.use_persistent_data

frames=request.parent/'frames';assert frames.is_dir()and not frames.is_symlink()
for row in shots:
 name=row['id'];f=row['frame']
 S.frame_set(f);bpy.context.view_layer.update();S.camera=bpy.data.objects[row['camera']]
 assert S.camera.type=='CAMERA' and S.camera.name==a['full_profile_camera']
 cam_before=[list(v)for v in S.camera.matrix_world];scale_before=S.camera.data.ortho_scale
 source_leaf_links={w['name']:bpy.data.objects[w['name']].data for w in a['leaf_anchor_witnesses']}
 assert len(source_leaf_links)==3081 and len({m.as_pointer()for m in source_leaf_links.values()})==7
 before_mesh_ptrs={m.as_pointer()for m in bpy.data.meshes}
 shape_clock={m.name:tuple((k.name,float(k.value))for k in m.shape_keys.key_blocks)for m in source_leaf_links.values()}
 share=mod.share_exact_leaf_pose(S,a)
 assert share['all_pose_and_geometry_checks_passed'] is True
 assert S.frame_current==f and S.camera.name==a['full_profile_camera']and cam_before==[list(v)for v in S.camera.matrix_world]and scale_before==S.camera.data.ortho_scale
 proof_file=frames/(name+'-exact-linked-geometry.json')
 with proof_file.open('x')as g:g.write(json.dumps(share,ensure_ascii=False,indent=2)+'\n')
 print('EXACT LINKED NATIVE GEOMETRY PROOF',name,sha(proof_file),flush=True)
 out=frames/(name+'.png');side=out.with_suffix('.json')
 assert not out.exists()and not side.exists()
 S.render.filepath=str(out);bpy.ops.render.render(write_still=True)
 dim=image_header(out);assert dim==[st['width'],st['height']]
 # Restore the exact original in-memory shape-keyed data links before another
 # time is evaluated. The only removed datablocks are our seven ephemeral
 # unsaved render copies, never any source object or source mesh.
 temps={bpy.data.objects[n].data.as_pointer():bpy.data.objects[n].data for n in source_leaf_links}
 assert len(temps)==7 and not set(temps).intersection(before_mesh_ptrs)
 for n,m in source_leaf_links.items():bpy.data.objects[n].data=m
 bpy.context.view_layer.update()
 assert all(bpy.data.objects[n].data==m and m.shape_keys for n,m in source_leaf_links.items())
 assert {m.name:tuple((k.name,float(k.value))for k in m.shape_keys.key_blocks)for m in source_leaf_links.values()}==shape_clock
 for m in temps.values():assert m.users==0;bpy.data.meshes.remove(m)
 assert {m.as_pointer()for m in bpy.data.meshes}==before_mesh_ptrs
 assert S.frame_current==f and S.camera.name==a['full_profile_camera']and cam_before==[list(v)for v in S.camera.matrix_world]and scale_before==S.camera.data.ortho_scale

 zrow=dict(master_sha256=z['master_sha256'],identity_byte_proof_sha256=z['identity_byte_proof_sha256'],author_receipt_sha256=z['author_receipt_sha256'],native_reopen_sha256=z['native_reopen_sha256'],taper_and_bed_reopen_sha256=z['taper_and_bed_reopen_sha256'],plan_sha256=q['plan_sha256'],native_source_frame=f,film_output_frame_index=row['output_index'],
  native_camera=S.camera.name,native_camera_matrix=[list(d)for d in S.camera.matrix_world],ortho_scale_m=S.camera.data.ortho_scale,
  stock_blender=bpy.app.version_string,renderer='Cycles',dimensions=dim,samples=st['samples'],native_seed=579,mode='film',native_denoising_enabled=True,native_denoiser_name='OPENIMAGEDENOISE',official_binary_sha256=official['binary_sha256'],stock_build_hash=bpy.app.build_hash.decode('ascii'),
  exact_actual_native_pose=True,synthetic_interpolation=False,static_filler_inserted=False,source_scene_file_modified_or_resaved=False,render_only_in_memory_linked_data_assignment=True,
  exact_linked_geometry_receipt_sha256=sha(proof_file),exact_linked_leaf_adapter_sha256=p['exact_linked_leaf_adapter_sha256'],render_only_exact_linked_geometry=True,source_actor_omissions=0,original_shape_key_mesh_links_restored_after_render=True,original_leaf_link_count_restored=len(source_leaf_links),temporary_unsaved_prototypes_released=7,png_sha256=sha(out),png_bytes=out.stat().st_size)
 with side.open('x')as g:g.write(json.dumps(zrow,ensure_ascii=False,indent=2)+'\n')
 print('EXACT V3.1 LINKED NATIVE FILM SAMPLE',name,f,zrow['png_sha256'],flush=True)
assert sha(master)==z['master_sha256']
