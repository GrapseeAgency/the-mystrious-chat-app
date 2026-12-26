"""Matched actual native root crest candidate macro, after independent
stock readback and actual original baseline native receipt. Same literal
camera, original date, render settings, unchanged ground and all actors.
No source save, geometry omission or visual acceptance.
"""
from pathlib import Path
import bpy,json,hashlib,sys
import numpy as np
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def cols(c,k,n,d='f4'):
 a=np.empty(len(c)*n,dtype=d);c.foreach_get(k,a);return a.reshape(-1,n)
a=sys.argv[sys.argv.index('--')+1:];assert len(a)==13
slug,scope,M,A,plan_arg,stock_arg,stock_sha,bed_arg,baseline_arg,baseline_sha,baseline_geom_arg,baseline_geom_sha,out_arg=a
assert slug in ('jac','silk')and scope in ('root','combined')
b={
'jac':dict(M='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f',A='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf',old='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369',stock='1e7e8e4ddd3062a7d451666eb21a68de6df217c9bc1b225835a78ee4bb0a8c60',bed='b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4',plan='71123066439ed7feff760e8b02e59beacee8ec1bbab924215f737836b805a56b',actors=9915,date=474),
'silk':dict(M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',old='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',stock='a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4',bed='a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad',plan='41d124ca8d379e390785a1af12c752af7b4e3ae5e4ed9cc26daedbdaeb6fb5f9',actors=5203,date=738)}[slug]
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');plan=Path(plan_arg);stock=Path(stock_arg);bed=Path(bed_arg);out=Path(out_arg)
baseline=Path(baseline_arg);baselinegeom=Path(baseline_geom_arg)
assert sha(P)==M and sha(AP)==A and sha(plan)==b['plan']and sha(stock)==stock_sha and sha(bed)==b['bed']and sha(baseline)==baseline_sha and sha(baselinegeom)==baseline_geom_sha
au=read(AP);q=read(plan);r=read(stock);g=read(bed);f=b['date'];br=read(baseline);bg=read(baselinegeom)
ar=au['local_root_crest_and_optional_upper_cambial_study']
assert au['sha256']==M and q['source_master_sha256']==b['old']and q['source_frame']==f and g['source_master_sha256']==b['old']
assert ar['actual_author_scope']==scope and ar['actual_parent_master_sha256']==b['M']and ar['actual_parent_author_sha256']==b['A']and ar['exact_source_stock_receipt_sha256']==b['stock']
assert ar['exact_root_foot_patch_sha256']==q['source_root_foot_patch_sha256']and ar['exact_root_crest_plan_sha256']==q['source_root_crest_plan_sha256']
assert r['native_master_sha256']==M and r['native_author_sha256']==A and r['actual_author_scope']==scope and r['exact_prior_native_stock_sha256']==b['stock']
assert r['actual_all_other_wood_key_payloads_and_native_base_meshes_exact']and r['actual_all_native_topology_and_absolute_shape_key_date_clocks_exact']and r['actual_native_original_relative_soil_and_pressure_action_exact']and r['actual_no_render_and_no_source_save']
assert r['actual_native_wood_key_payloads_checked']==(31427 if slug=='jac'else 22731) and r['actual_scene_objects']==b['actors']
assert r['actual_native_target_axis_payload_sha256']=={str(x['axis']):x['combined_full_native_key_payload_sha256']for x in ar['actual_native_target_axis_rows']}
assert br['native_source_sha256']==bg['native_source_sha256']==b['M']and br['native_author_sha256']==bg['native_author_sha256']==b['A']
assert br['actual_native_source_frame']==bg['source_native_frame']==f and br['actual_fixed_macro_plan_sha256']==bg['actual_fixed_macro_plan_sha256']==b['plan']
assert br['actual_native_baseline_stock_sha256']==b['stock'] and br['actual_native_geometry_sha256']==baseline_geom_sha and br['raw_native_png_sha256']==sha(baseline.with_suffix('.png'))
assert br['dimensions']==[512,512]and br['samples']==16 and br['native_seed']==579 and br['native_denoising']=='OPENIMAGEDENOISE'
assert not br['adaptive_sampling']and not br['motion_blur']and not br['film_transparent'] and br['source_actor_omissions']==0 and not br['source_scene_saved']
assert bg['actual_no_actor_omissions'] and len(bg['actual_nine_native_soil_hits'])==9 and len(bg['actual_root_and_basal_native_geometry'])==7
if slug=='jac':assert 'Provisional'in au['status']
S=bpy.context.scene;D=bpy.data;assert not D.libraries and len(S.objects)==b['actors']and S.camera.name==au['full_profile_camera']and(S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
base=P.parent.parent.parent
bed_dir=base/'structural-realism/jacaranda-v33-opaque-continued-bed-study';helper=bed_dir/'author_jac_v33_opaque_continued_bed_study_rna_v2.py'
assert sha(helper)=='05e4906f082cee31898b9f0b40cdae11fe5a863e851f5157140902ff16aa0a0b'
t=helper.read_text();m="\nargs=sys.argv[sys.argv.index('--')+1:];assert len(args)==3";assert t.count(m)==1
H={};exec(compile(t.split(m)[0],helper.name,'exec'),H)
ground=D.objects[g['actual_source_ground_actor']];assert ground.data.name==g['actual_source_ground_mesh']and not ground.hide_render and not ground.hide_viewport
key=ground.data.shape_keys;assert key and key.use_relative and len(key.key_blocks)==2
assert [h(cols(x.data,'co',3))for x in key.key_blocks]==[x['positions_sha256']for x in g['actual_source_native_relative_soil_shape_proof']['source_native_relative_shape_key_rows']]
cv,_=H['curves'](key,5);assert h(next(iter(cv.values())))==g['actual_source_native_relative_soil_shape_proof']['source_native_pressure_curve_5_key_handle_coordinate_sha256']
S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
oldscene={o.name:(o.data.as_pointer()if o.data else None,bool(o.hide_render),bool(o.hide_viewport))for o in S.objects}
W=au['stable_axis_history'];roots={i:D.objects[W[i]['native_object']]for i in range(7)};geometry=[];xyz=[]
# Source-derived full combined focal trunk independently reconstructed
# from sealed original archive + literal lower-foot and upper ring edits.
# Existing camera's first three basal rings remain exact in both scopes.
folder=base/'structural-realism/native-root-safe-trunk-cap-study'
pre='jacaranda-v33'if slug=='jac'else'persian-v42'
archive=base/'structural-realism/persian-jacaranda-reviewed-v4-v3'/('jacaranda-v3-offline-precompute-attempt1'if slug=='jac'else'persian-v4-offline-precompute-attempt1')/'corrected-native-ring-arrays.npz'
foot=folder/(pre+'-root-safe-trunk-cap-readable-patch.json')
assert sha(archive)==q['source_exact_archive_sha256']and sha(foot)==q['source_root_foot_patch_sha256']
with np.load(archive,allow_pickle=False)as z:
 ds=z['axis_0000_dates'];j=int(np.flatnonzero(ds==f)[0]);orig=z['axis_0000_rings'][j];trunk=orig.copy()
 fr=next(x for x in read(foot)['actual_source_patch_rows']if x['source_stored_frame']==f)
 assert h(orig)==q['actual_original_root_key_geometry_sha256']['0']and h(orig[0])==fr['exact_original_native_first_ring_float32_sha256']
 trunk[0,:,2]=np.asarray(fr['actual_target_new_Z_m'],dtype='f4')
 assert h(trunk[0])==fr['exact_target_native_first_ring_float32_sha256']and h(trunk)==q['actual_candidate_root_key_geometry_sha256']['0']
 if scope=='combined':
  up=base/'structural-realism/native-upper-cambium-source-study/stagger-v5-source-plan-and-focal-attempt1'/(slug+'-readable-source-plan.json')
  expect='e1b5d46472bb0eb5ae9eeb163f8f9612e149805d98f3167252cac732653d9938'if slug=='jac'else'299d5a4913eca9223e22480e868fc11b27653cae2927aa5fb1cff83994cd5144'
  assert sha(up)==expect==ar['exact_upper_source_plan_sha256']
  ur=next(x for x in read(up)['actual_patch_axes']if x['axis']==0)
  uk=next(x for x in ur['exact_readable_source_patch_rows']if x['source_stored_frame']==f);assert h(orig)==uk['actual_old_full_key_sha256']
  hi=orig.copy()
  for k,v in zip(uk['changed_ring_ids'],uk['exact_target_float32_xyz_m']):
   assert k>=7 and k<=11
   hi[k]=np.asarray(v,dtype='f4')
  assert h(hi)==uk['actual_target_full_key_sha256']
  ml=np.any(trunk!=orig,axis=2);mu=np.any(hi!=orig,axis=2);assert not np.any(ml&mu)
  trunk[mu]=hi[mu]
 assert np.array_equal(trunk[1:3],orig[1:3])
 trunk_target_sha=h(trunk)
for i,o in roots.items():
 assert not o.parent and o.data.shape_keys and not o.data.shape_keys.use_relative
 src=next(k for k in o.data.shape_keys.key_blocks if k.name.startswith('Native continuity | ')and int(k.name.rsplit(' ',1)[-1])==f)
 v=cols(src.data,'co',3).reshape(13,11,3)
 assert h(v)==(trunk_target_sha if i==0 else q['actual_candidate_root_key_geometry_sha256'][str(i)]),i
 e=o.evaluated_get(dg);x=cols(e.data.vertices,'co',3).reshape(13,11,3)
 er=float(np.max(np.abs(v-x)));assert er<2.e-6
 m=np.asarray(e.matrix_world,dtype='f8');assert np.max(np.abs(m-np.eye(4)))<2.e-6
 assert not e.hide_render and not e.hide_viewport
 xyz.append(x[:3].reshape(-1,3)if i==0 else x.reshape(-1,3))
 geometry.append(dict(axis=i,actual_native_candidate_source_key_sha256=h(v),actual_native_evaluated_local_coordinate_max_residual_m=er,actual_source_root_actor_visible_and_world_identity=True))
fc=q['fixed_camera'];assert fc['type']=='ORTHO'and fc['resolution']==[512,512] and fc['no_visible_source_geometries_hidden']
name='Temporary exact fixed basal root crest macro';assert name not in D.objects and name not in D.cameras
cd=D.cameras.new(name);cd.type='ORTHO';cd.ortho_scale=fc['ortho_scale_m'];cd.clip_start=fc['clip_start_m'];cd.clip_end=fc['clip_end_m'];cd.sensor_fit='AUTO';cd.dof.use_dof=False
ob=D.objects.new(name,cd);S.collection.objects.link(ob);ob.matrix_world=Matrix(fc['matrix_world']);S.camera=ob
S.render.resolution_x=512;S.render.resolution_y=512;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
bpy.context.view_layer.update()
points=np.concatenate(xyz);px=np.array([list(world_to_camera_view(S,ob,Vector(x)))for x in points],dtype='f8');px[:,0]*=512.;px[:,1]=512.*(1-px[:,1])
assert px[:,:2].min()>50. and px[:,:2].max()<462.
want=q['actual_projected_candidate_root_and_basal_bbox_pixel_depth'];got=[px.min(0).tolist(),px.max(0).tolist()]
assert np.max(np.abs(np.asarray(want)[:,:2]-np.asarray(got)[:,:2]))<.01
# Nine actual native local-soil BVH intersections under the literal
# orthographic camera. All sample rays must hit the original animated
# bed; no synthetic plane is rendered.
dg=bpy.context.evaluated_depsgraph_get();e=ground.evaluated_get(dg);me=e.data;mat=e.matrix_world
vv=[mat@x.co for x in me.vertices];polys=[tuple(x.vertices)for x in me.polygons];tree=BVHTree.FromPolygons(vv,polys,all_triangles=False)
R=np.asarray(ob.matrix_world,dtype='f8');back=R[:3,2];direction=Vector(-back).normalized();eye=np.array(R[:3,3]);rays=[]
for x in (-.5,0.,.5):
 for y in (-.5,0.,.5):
  o=eye+cd.ortho_scale*(R[:3,0]*x+R[:3,1]*y);near=float(cd.clip_start)
  p,n,i,t0=tree.ray_cast(Vector(o-back*near),direction,float(cd.clip_end)-near)
  assert p is not None and t0 is not None and n.z>0. and near+t0<float(cd.clip_end)
  rays.append(dict(actual_native_local_xy=[x,y],actual_hit_world=[float(j)for j in p],actual_forward_depth_m=float(t0+near),actual_hit_normal_z=float(n.z)))
assert len(rays)==9
assert rays==bg['actual_nine_native_soil_hits']
assert np.array_equal(np.asarray(ob.matrix_world),np.asarray(br['actual_native_render_camera_matrix'])) and float(cd.ortho_scale)==br['actual_native_render_camera_ortho_scale_m']
assert len(S.objects)==b['actors']+1 and set(o.name for o in S.objects)-{name}==set(oldscene)
assert oldscene=={o.name:(o.data.as_pointer()if o.data else None,bool(o.hide_render),bool(o.hide_viewport))for o in S.objects if o.name!=name}
assert out.is_dir()and not out.is_symlink()
stem=slug+'-'+scope+'-candidate-root-crest-macro';png=out/(stem+'.png');receipt=out/(stem+'.json');geom=out/(stem+'-geometry.json')
assert not any(x.exists()or x.is_symlink()for x in(png,receipt,geom))
ge=dict(scope='Actual authored native candidate root basal diagnostic geometry, source root key coordinates exact, same original terrain and literal macro. Upper crop intentional; no film or realism acceptance.',native_source_sha256=M,native_author_sha256=A,actual_author_scope=scope,actual_baseline_receipt_sha256=baseline_sha,actual_baseline_geometry_receipt_sha256=baseline_geom_sha,source_native_frame=f,actual_fixed_macro_plan_sha256=b['plan'],actual_root_and_basal_native_geometry=geometry,actual_native_root_basal_bbox_pixels_depth=got,actual_nine_native_soil_hits=rays,actual_old_source_actors=b['actors'],actual_no_actor_omissions=True)
with geom.open('x',encoding='utf-8')as o:o.write(json.dumps(ge,ensure_ascii=False,indent=2)+'\n')
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=16;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
S.render.use_motion_blur=False;S.render.film_transparent=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8'
S.render.filepath=str(png);S.render.use_file_extension=True
bpy.ops.render.render(write_still=True)
assert png.is_file()and png.stat().st_size>0 and sha(P)==M and sha(AP)==A
rr=dict(scope='Actual one authored native candidate root close diagnostic still matched to original exact baseline. No whole tree film or production claim.',native_source_sha256=M,native_author_sha256=A,actual_author_scope=scope,actual_baseline_receipt_sha256=baseline_sha,actual_baseline_geometry_receipt_sha256=baseline_geom_sha,actual_native_source_frame=f,actual_fixed_macro_plan_sha256=b['plan'],actual_native_candidate_stock_sha256=stock_sha,actual_native_geometry_sha256=sha(geom),raw_native_png_sha256=sha(png),actual_native_render_camera_matrix=[list(x)for x in ob.matrix_world],actual_native_render_camera_ortho_scale_m=float(cd.ortho_scale),dimensions=[512,512],native_denoising='OPENIMAGEDENOISE',samples=16,native_seed=579,adaptive_sampling=False,motion_blur=False,film_transparent=False,actual_old_source_objects_retained=b['actors'],source_actor_omissions=0,source_scene_saved=False,only_temporary_native_camera_and_render_settings_changed=True)
with receipt.open('x',encoding='utf-8')as o:o.write(json.dumps(rr,ensure_ascii=False,indent=2)+'\n')
print('EXACT NATIVE CANDIDATE ROOT CREST MACRO',slug,scope,sha(receipt),flush=True)
