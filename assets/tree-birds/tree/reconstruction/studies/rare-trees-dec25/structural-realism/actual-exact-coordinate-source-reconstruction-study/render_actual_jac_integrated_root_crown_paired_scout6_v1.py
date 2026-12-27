"""Future actual native Jac source paired no-save f474 root geometry scout.
Requires actual physically grounded host/native independent stock, exact
new mature source and composed strict actual contact proof. Same fixed
source camera/material/6spp both. Original native source unchanged.
Not final optical acceptance."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def co(m):
 a=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',a);return a.reshape(-1,3)
def main(mode,master,ms,stock,ss,plan,ps,contact,cs,prior,out,permit):
 assert mode in ('baseline','candidate')and permit=='ROOT_COORDINATED_JAC_INTEGRATED_ROOT_CROWN_MATURE_PAIRED_SCOUT6_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and sha(stock)==ss and sha(plan)==ps and sha(contact)==cs
 a=json.loads(master.with_suffix('.author.json').read_bytes());s=json.loads(stock.read_bytes());p=json.loads(plan.read_bytes());c=json.loads(contact.read_bytes())
 assert a['sha256']==ms==s['master_sha256']and s['actual_grounded_root_upper_host_native_stock_pass'] and s['actual_native_20um_visible_and_forced_matrix_predicate_exact']
 assert c['actual_new_mature_source_sha256']==ps and c['actual_all_actual_mature_geometry_contacts_pass']and c['actual_unresolved_contact_count']==0 and p['actual_topology_closed_oriented_manifold_euler']==2
 n=next(plan.parent.glob('*.npz'));assert sha(n)==p['actual_mature_native_source_numeric_sha256'];z=np.load(n,allow_pickle=False);v=z['vertices'];flat=z['faces_flat'];off=z['face_offsets'];faces=[flat[off[i]:off[i+1]].tolist()for i in range(len(off)-1)]
 S=bpy.context.scene;S.frame_set(474);bpy.context.view_layer.update();assert not bpy.data.libraries and S.camera.name==a['full_profile_camera'];orig={o.name:(o.data.as_pointer()if o.data else None,bool(o.hide_render),bool(o.hide_viewport),bool(o.hide_get()))for o in S.objects}
 roots=[bpy.data.objects[a['stable_axis_history'][i]['native_object']]for i in range(7)];root=roots[0];dg=bpy.context.evaluated_depsgraph_get()
 assert np.array_equal(np.asarray(root.matrix_world,dtype='f8'),np.eye(4))and not root.modifiers and not root.hide_render
 e=root.evaluated_get(dg);m=e.to_mesh()
 try:old=co(m);assert len(old)==143 and np.max(np.abs(old[22:]-v[11:132]))<5e-7
 finally:e.to_mesh_clear()
 oldmesh=root.data;assert len(oldmesh.materials)==1;mat=oldmesh.materials[0]
 if mode=='candidate':
  mesh=bpy.data.meshes.new('Temporary actual Jac mature connected root geometry');mesh.from_pydata(v.tolist(),[],faces);mesh.update();mesh.materials.append(mat)
  for f in mesh.polygons:f.use_smooth=True
  assert np.array_equal(co(mesh),v)and [tuple(f.vertices)for f in mesh.polygons]==[tuple(x)for x in faces]
  root.data=mesh
  for o in roots[1:]:o.hide_render=True;o.hide_set(True)
  bpy.context.view_layer.update()
  assert len(S.objects)==len(orig)and all(o.hide_render and o.hide_get()for o in roots[1:])and root.data==mesh and oldmesh in bpy.data.meshes[:]
  assert orig=={o.name:orig[o.name]if o in roots else (o.data.as_pointer()if o.data else None,bool(o.hide_render),bool(o.hide_viewport),bool(o.hide_get()))for o in S.objects}
 else:assert orig=={o.name:(o.data.as_pointer()if o.data else None,bool(o.hide_render),bool(o.hide_viewport),bool(o.hide_get()))for o in S.objects}
 planp=D.parent/'native-root-safe-trunk-cap-study/actual-root-crest-macro-plan-attempt1/jac-fixed-root-crest-macro-camera-plan.json';assert sha(planp)=='71123066439ed7feff760e8b02e59beacee8ec1bbab924215f737836b805a56b'
 fc=json.loads(planp.read_bytes())['fixed_camera'];name='Temporary actual Jac fixed root macro';assert name not in bpy.data.objects
 cd=bpy.data.cameras.new(name);cd.type='ORTHO';cd.ortho_scale=fc['ortho_scale_m'];cd.clip_start=fc['clip_start_m'];cd.clip_end=fc['clip_end_m'];cd.dof.use_dof=False;camera=bpy.data.objects.new(name,cd);S.collection.objects.link(camera);camera.matrix_world=Matrix(fc['matrix_world']);S.camera=camera;bpy.context.view_layer.update()
 settings=dict(camera_name=camera.name,camera_matrix=[list(row)for row in camera.matrix_world],camera_type=camera.data.type,lens_mm=float(camera.data.lens),ortho_scale_m=float(camera.data.ortho_scale),clip_start=float(camera.data.clip_start),clip_end=float(camera.data.clip_end),sensor_width=float(camera.data.sensor_width),sensor_height=float(camera.data.sensor_height),frame=474,dimensions=[384,384],samples=6,seed=579,denoiser='OPENIMAGEDENOISE',original_scene_actor_count=len(orig),actual_original_root_material=mat.name,no_unrelated_actor_omissions=True)
 if mode=='candidate':
  b=D/'actual-jac-integrated-root-crown-mature-rootmacro-scout6-baseline-v1/actual-native-jac-integrated-root-crown-scout6-receipt.json';assert sha(b)==prior;B=json.loads(b.read_bytes());assert B['settings']==settings and B['actual_parent_master_sha256']==ms and B['actual_png_sha256']==sha(b.parent/'actual-native-jac-integrated-root-crown-scout6.png')
 else:assert prior=='0'*64
 S.render.resolution_x=S.render.resolution_y=384;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
 S.render.use_motion_blur=False;S.render.film_transparent=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8'
 png=out/'actual-native-jac-integrated-root-crown-scout6.png';rec=out/'actual-native-jac-integrated-root-crown-scout6-receipt.json';assert not png.exists()and not rec.exists();S.render.filepath=str(png);S.render.use_file_extension=True;bpy.ops.render.render(write_still=True);assert png.is_file()and png.stat().st_size>0 and sha(master)==ms and sha(stock)==ss
 rec.write_text(json.dumps(dict(scope='Actual paired Jac f474 native diagnostic 6spp identical settings. Candidate replaces true six original root surfaces by one exact connected crown in memory only, same inherited parent material, no unrelated omissions; not final art.',mode=mode,actual_prior_paired_baseline_sha256=prior if mode=='candidate'else None,actual_parent_master_sha256=ms,actual_parent_stock_sha256=ss,actual_new_mature_source_sha256=ps,actual_source_independent_contact_sha256=cs,actual_new_native_source_vertex_sha256=hd(v)if mode=='candidate'else None,actual_new_native_vertices=len(v)if mode=='candidate'else None,actual_new_native_faces=len(faces)if mode=='candidate'else None,actual_original_six_roots_replaced_only_in_memory=[o.name for o in roots[1:]]if mode=='candidate'else [],actual_no_saved_native_source=True,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size,settings=settings),indent=2)+'\n')
if __name__=='__main__':
 mode,m,h,s,ss,p,ps,c,cs,pr,o,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(m).resolve(),h,Path(s).resolve(),ss,Path(p).resolve(),ps,Path(c).resolve(),cs,pr,Path(o).resolve(),permit)
