"""Root-only no-save same-camera actual mature Silk single welded root crown
visual diagnostic. Exact source mature geometry and independent contact gate
required. Replace original six visible root shells and lower bole by real
connected geometry in memory; original native source unchanged on disk.
Geometry-only old identical bark material; no age/final art acceptance."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def co(m):
 a=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',a);return a.reshape(-1,3)
def main(mode,master,ms,stock,ss,plan,ps,contact,cs,prior6sha,out,permit):
 assert mode in ('baseline','candidate') and permit=='ROOT_COORDINATED_SILK_INTEGRATED_ROOT_CROWN_MATURE_PAIRED_SCOUT6_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and sha(stock)==ss and sha(plan)==ps and sha(contact)==cs
 ap=master.with_suffix('.author.json');a=json.loads(ap.read_bytes());s=json.loads(stock.read_bytes());p=json.loads(plan.read_bytes());c=json.loads(contact.read_bytes())
 assert a['sha256']==ms==s['master_sha256']and s['actual_root_upper_diagnostic_stock_pass']and c['actual_source_plan_sha256']==ps and c['actual_all_actual_mature_geometry_contacts_pass']and p['actual_topology_closed_oriented_manifold_euler']==2
 baseline=D/'actual-silk-physical-diagnostic-baseline-rootmacro-v1/actual-native-optic-receipt.json';prior=D/'actual-silk-physical-diagnostic-candidate-rootmacro-v2/actual-native-optic-receipt.json'
 assert sha(baseline)=='28607e05f14d1b585e96d311588eb3320fd1001d30f0b430ac80ba56113c8b8d'and sha(prior)=='0ce7fef927463379b7833d7eb8077c04f1b9621827b805ba5256c8280e346146'
 b=json.loads(baseline.read_bytes());r=json.loads(prior.read_bytes());assert b['actual_native_png_sha256']==sha(baseline.parent/'actual-native-optic.png') and r['actual_native_png_sha256']==sha(prior.parent/'actual-native-optic.png') and b['settings']==r['settings']
 n=next(plan.parent.glob('*.npz'));assert sha(n)==p['actual_mature_native_source_numeric_sha256'];z=np.load(n,allow_pickle=False);v=z['vertices'];ff=z['faces_flat'];off=z['face_offsets'];faces=[ff[off[i]:off[i+1]].tolist()for i in range(len(off)-1)]
 S=bpy.context.scene;S.frame_set(738);bpy.context.view_layer.update();assert not bpy.data.libraries and S.camera.name==a['full_profile_camera']
 orig={o.name:(o.data.as_pointer()if o.data else None,bool(o.hide_render),bool(o.hide_viewport),bool(o.hide_get()))for o in S.objects}
 roots=[bpy.data.objects[a['stable_axis_history'][i]['native_object']]for i in range(7)];root=roots[0];dg=bpy.context.evaluated_depsgraph_get()
 assert np.array_equal(np.asarray(root.matrix_world,dtype='f8'),np.eye(4))and not root.modifiers and not root.hide_render
 e=root.evaluated_get(dg);m=e.to_mesh()
 try:old=co(m);assert len(old)==143 and np.max(np.abs(old[22:]-v[11:132]))<5e-7
 finally:e.to_mesh_clear()
 inventory=D/'actual-silk-physical-native-wood-material-inventory-pure-v1.json';assert sha(inventory)=='4ea2e2172ed8c0c8ef05dd2f96ab2b3bda8dc196e5855ca8fd5c8d91ea8ce764'
 mi=json.loads(inventory.read_bytes());assert mi['actual_master_sha256']==ms and mi['rows'][0]['actor']==root.name
 oldmesh=root.data;mat=oldmesh.materials[0];assert mat.name==mi['rows'][0]['actual_native_material']=='Silk V3 • sappy cambium to mature bark'
 if mode=='candidate':
  mesh=bpy.data.meshes.new('Temporary actual mature integrated root crown diagnostic geometry');mesh.from_pydata(v.tolist(),[],faces);mesh.update();mesh.materials.append(mat)
  for f in mesh.polygons:f.use_smooth=True
  assert np.array_equal(co(mesh),v)and [tuple(f.vertices)for f in mesh.polygons]==[tuple(x)for x in faces]
  root.data=mesh
  for o in roots[1:]:o.hide_render=True;o.hide_set(True)
  bpy.context.view_layer.update()
  assert len(S.objects)==len(orig)and all(o.hide_render and o.hide_get()for o in roots[1:])and root.data==mesh and oldmesh in bpy.data.meshes[:]
  assert orig=={o.name:orig[o.name]if o in roots else (o.data.as_pointer()if o.data else None,bool(o.hide_render),bool(o.hide_viewport),bool(o.hide_get()))for o in S.objects}
 else:
  assert orig=={o.name:(o.data.as_pointer()if o.data else None,bool(o.hide_render),bool(o.hide_viewport),bool(o.hide_get()))for o in S.objects}
 planp=D.parent/'native-root-safe-trunk-cap-study/actual-root-crest-macro-plan-attempt1/silk-fixed-root-crest-macro-camera-plan.json';assert sha(planp)=='41d124ca8d379e390785a1af12c752af7b4e3ae5e4ed9cc26daedbdaeb6fb5f9'
 fc=json.loads(planp.read_bytes())['fixed_camera'];name='Temporary reconstructed Silk fixed root macro';assert name not in bpy.data.objects
 cd=bpy.data.cameras.new(name);cd.type='ORTHO';cd.ortho_scale=fc['ortho_scale_m'];cd.clip_start=fc['clip_start_m'];cd.clip_end=fc['clip_end_m'];cd.dof.use_dof=False
 camera=bpy.data.objects.new(name,cd);S.collection.objects.link(camera);camera.matrix_world=Matrix(fc['matrix_world']);S.camera=camera;bpy.context.view_layer.update()
 settings=dict(camera_name=camera.name,camera_matrix=[list(row)for row in camera.matrix_world],camera_type=camera.data.type,lens_mm=float(camera.data.lens),ortho_scale_m=float(camera.data.ortho_scale),clip_start=float(camera.data.clip_start),clip_end=float(camera.data.clip_end),sensor_width=float(camera.data.sensor_width),sensor_height=float(camera.data.sensor_height),frame=738,dimensions=[384,384],samples=6,seed=579,denoiser='OPENIMAGEDENOISE',original_scene_actor_count=len(orig),no_actor_omissions=True)
 reference=dict(r['settings']);reference['samples']=6;assert settings==reference
 if mode=='candidate':
  prev=D/'actual-silk-integrated-root-crown-mature-rootmacro-scout6-baseline-v1/actual-native-integrated-root-crown-scout6-receipt.json'
  assert sha(prev)==prior6sha;pp=json.loads(prev.read_bytes());assert pp['settings']==settings and pp['actual_png_sha256']==sha(prev.parent/'actual-native-integrated-root-crown-scout6.png')
  del settings['no_actor_omissions'];settings['actual_six_original_root_surfaces_replaced_by_one_integrated_crown']=True;settings['actual_no_unrelated_actor_omissions']=True
 else:assert prior6sha=='0'*64
 S.render.resolution_x=S.render.resolution_y=384;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
 S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
 S.render.use_motion_blur=False;S.render.film_transparent=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8'
 png=out/'actual-native-integrated-root-crown-scout6.png';rec=out/'actual-native-integrated-root-crown-scout6-receipt.json';assert not png.exists()and not rec.exists()
 S.render.filepath=str(png);S.render.use_file_extension=True;bpy.ops.render.render(write_still=True);assert png.is_file()and png.stat().st_size>0 and sha(master)==ms and sha(stock)==ss
 rec.write_text(json.dumps(dict(scope='Explicit paired low-cost actual native rootmacro 6spp geometry scout after 12spp integrated render wall timeout. Same parent/camera/material and no unrelated omissions; candidate replaces real six roots. Not comparable as exact pixels to prior12spp nor final art.',mode=mode,actual_prior_paired_scout6_baseline_sha256=prior6sha if mode=='candidate'else None,actual_parent_master_sha256=ms,actual_parent_stock_sha256=ss,actual_new_mature_source_sha256=ps,actual_source_independent_contact_sha256=cs,actual_baseline_receipt_sha256=sha(baseline),actual_previous_rejected_candidate_receipt_sha256=sha(prior),actual_new_native_source_vertex_sha256=hd(v)if mode=="candidate"else None,actual_new_native_vertices=len(v)if mode=="candidate"else None,actual_new_native_faces=len(faces)if mode=="candidate"else None,actual_baseline_native_original_root_vertices=len(old),actual_original_six_roots_replaced_only_in_memory=[o.name for o in roots[1:]]if mode=='candidate'else [],actual_original_root0_upper_trunk_vertices_preserved=121,actual_same_original_bark_material=mat.name,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size,actual_no_saved_native_source=True,settings=settings),indent=2)+'\n')
if __name__=='__main__':
 mode,m,h,s,ss,p,ps,c,cs,pr,o,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(m).resolve(),h,Path(s).resolve(),ss,Path(p).resolve(),ps,Path(c).resolve(),cs,pr,Path(o).resolve(),permit)
