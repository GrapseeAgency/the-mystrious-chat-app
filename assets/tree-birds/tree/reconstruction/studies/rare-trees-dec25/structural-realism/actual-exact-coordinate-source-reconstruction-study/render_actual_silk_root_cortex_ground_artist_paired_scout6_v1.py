"""Actual saved native root cortex/ground artist matched macro diagnostic.
Original same connected integrated source mesh f738 for all variants; old
native root geometry unchanged, exact same camera/light inherited,6spp.
Baseline actual integrated root native stock; cortical variant actual cortex
native stock; ecological variant actual artist native stock, allows exactly
one source true grass mesh and root/soil material changes. No save/final art."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def co(m):
 a=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',a);return a.reshape(-1,3)
def main(mode,master,ms,stock,ss,prior,out,permit):
 assert mode in ('baseline','cortex','ecology')and permit=='ROOT_COORDINATED_SILK_ROOT_ARTIST_PAIRED_SCOUT6_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and sha(stock)==ss
 a=json.loads(master.with_suffix('.author.json').read_bytes());s=json.loads(stock.read_bytes());assert a['sha256']==ms==s['actual_native_master_sha256']
 flag={'baseline':'actual_integrated_root_crown_all_age_native_stock_pass','cortex':'actual_integrated_cortical_bark_stock_pass','ecology':'actual_native_ecological_artist_stock_pass'}[mode];assert s[flag]
 source=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(source)=='9fe76871b10e261839c0bcd5a2178e01e88bed0674906506da89b7d8be37179a';z=np.load(source,allow_pickle=False);v=z['vertices'][np.flatnonzero(z['dates']==738.)[0]];F=[z['faces_flat'][z['face_offsets'][i]:z['face_offsets'][i+1]].tolist()for i in range(len(z['face_offsets'])-1)]
 S=bpy.context.scene;S.frame_set(738);bpy.context.view_layer.update();assert not bpy.data.libraries and S.camera.name==a['full_profile_camera']
 hist=a['stable_axis_history'];root=bpy.data.objects[hist[0]['native_object']];roots=[bpy.data.objects[hist[i]['native_object']]for i in range(1,7)];assert all(len(o.users_collection)==1 and o.users_collection[0].hide_render for o in roots)
 assert np.array_equal(np.asarray(root.matrix_world,dtype='f8'),np.eye(4))and not root.modifiers and not root.hide_render
 e=root.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:got=co(m);assert got.shape==v.shape and np.max(np.abs(got-v))<5e-7 and [tuple(f.vertices)for f in m.polygons]==[tuple(x)for x in F]
 finally:e.to_mesh_clear()
 root_mat=root.data.materials[0].name;bed=bpy.data.objects['Silk V3 • seamless planted bed'];soil_mat=bed.data.materials[0].name
 if mode=='baseline':assert root_mat=='Silk V3 • sappy cambium to mature bark'and soil_mat=='Silk V3 • rooted seamless loam'
 if mode=='cortex':assert root_mat=='Silk cortical skin | smooth mottled gray-brown | fine lenticels'and soil_mat=='Silk V3 • rooted seamless loam'
 if mode=='ecology':assert root_mat=='Silk mature root cortex | irregular cork relief'and soil_mat=='Silk humic loam | irregular organic aggregate';grass=bpy.data.objects['Actual Silk ecological understory | rooted blades'];assert len(grass.data.vertices)==34146 and len(grass.data.polygons)==18970 and not grass.hide_render
 names=sorted(o.name for o in S.objects);plan=D.parent/'native-root-safe-trunk-cap-study/actual-root-crest-macro-plan-attempt1/silk-fixed-root-crest-macro-camera-plan.json';assert sha(plan)=='41d124ca8d379e390785a1af12c752af7b4e3ae5e4ed9cc26daedbdaeb6fb5f9'
 fc=json.loads(plan.read_bytes())['fixed_camera'];name='Temporary reconstructed Silk fixed root macro';assert name not in bpy.data.objects
 cd=bpy.data.cameras.new(name);cd.type='ORTHO';cd.ortho_scale=fc['ortho_scale_m'];cd.clip_start=fc['clip_start_m'];cd.clip_end=fc['clip_end_m'];cd.dof.use_dof=False;camera=bpy.data.objects.new(name,cd);S.collection.objects.link(camera);camera.matrix_world=Matrix(fc['matrix_world']);S.camera=camera;bpy.context.view_layer.update()
 settings=dict(camera_name=camera.name,camera_matrix=[list(row)for row in camera.matrix_world],camera_type=camera.data.type,lens_mm=float(camera.data.lens),ortho_scale_m=float(camera.data.ortho_scale),clip_start=float(camera.data.clip_start),clip_end=float(camera.data.clip_end),sensor_width=float(camera.data.sensor_width),sensor_height=float(camera.data.sensor_height),frame=738,dimensions=[384,384],samples=6,seed=579,denoiser='OPENIMAGEDENOISE')
 old=D/'actual-silk-integrated-root-crown-mature-rootmacro-scout6-candidate-v1/actual-native-integrated-root-crown-scout6-receipt.json';assert sha(old)=='dee570bf30dcf17d91c52416550c48dcd38a6ca3e73637976a241215ce2c379e';O=json.loads(old.read_bytes());ref={k:O['settings'][k]for k in settings};assert ref==settings
 if mode!='baseline':
  B=D/'actual-silk-root-artist-paired-scout6-baseline-v1/actual-silk-root-artist-scout6-receipt.json';assert sha(B)==prior;R=json.loads(B.read_bytes());assert R['mode']=='baseline'and R['settings']==settings and R['actual_old_root_source_vertex_sha256']==hd(v)and R['actual_png_sha256']==sha(B.parent/'actual-silk-root-artist-scout6.png')
  expect=sorted(R['actual_original_scene_actor_names']+(['Actual Silk ecological understory | rooted blades']if mode=='ecology'else []));assert expect==names
 else:assert prior=='0'*64
 S.render.resolution_x=S.render.resolution_y=384;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
 S.render.use_motion_blur=False;S.render.film_transparent=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8'
 png=out/'actual-silk-root-artist-scout6.png';rec=out/'actual-silk-root-artist-scout6-receipt.json';assert not png.exists()and not rec.exists();S.render.filepath=str(png);S.render.use_file_extension=True;bpy.ops.render.render(write_still=True);assert png.is_file()and png.stat().st_size>0 and sha(master)==ms and sha(stock)==ss
 rec.write_text(json.dumps(dict(scope='Actual saved native Silk integrated physical root cortex/ground artist matched six-sample geometry and artist appearance scout. Same exact f738 connected root vertices, fixed camera/settings/seed, unchanged original scene actors with only explicit ecology true blades addition. Old/source material vs actual cortex/soil variant. No native save, no final artwork acceptance.',mode=mode,actual_saved_native_parent_sha256=ms,actual_native_stock_sha256=ss,actual_paired_baseline_sha256=prior if mode!='baseline'else None,actual_old_root_source_vertex_sha256=hd(v),actual_root_material=root_mat,actual_soil_material=soil_mat,actual_original_scene_actor_names=names,actual_original_scene_actor_count=len(names),actual_visibly_new_grass_actor=mode=='ecology',actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size,settings=settings),indent=2)+'\n')
if __name__=='__main__':
 mode,m,h,s,ss,pr,o,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(m).resolve(),h,Path(s).resolve(),ss,pr,Path(o).resolve(),permit)
