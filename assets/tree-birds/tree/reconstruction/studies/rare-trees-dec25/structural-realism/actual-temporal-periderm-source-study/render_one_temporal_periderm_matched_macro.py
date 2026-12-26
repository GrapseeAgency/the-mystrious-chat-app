"""Future actual native matched macro source, one variant and shot/date.
Requires exact candidate independent native stock receipt for after view.
Before and after use identical source geometry, camera, light, renderer,
no omission, no source save, no image interpolation or fake proof.
Root-only reviewed bounded native lane. No execution by this source turn.
"""
from pathlib import Path
import bpy,numpy as np,json,hashlib,sys
from mathutils import Matrix,Vector
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==11
slug,variant,shot,author0,sourceplan0,ind0,camera0,archive0,stock0,stocksha,out0=args;assert slug in ('jac','silk')and variant in ('before','after')
author,sourceplan,ind,camera,archive,stock,out=map(Path,(author0,sourceplan0,ind0,camera0,archive0,stock0,out0))
assert sha(author)=='0ded996358274b0720dcab44dc5b305d96f6def0b8e195635abc8c811f6de665'
N={'__name__':'exact_periderm_source_optics_input_definitions'};exec(compile(author.read_bytes(),author.name,'exec'),N)
b,q,iv=N['load_plan'](slug,sourceplan,ind)
assert sha(camera)=={'jac':'5dbd1afef70a02441b26f43e1bffaa260f9244586c783618f29e158de9dd50d9','silk':'91b11aa3ba8d2c076af64ca5935d4f68167c88756941feb8efe0c2c03d8014b9'}[slug]
c=read(camera);assert c['source_master_sha256']==b['oldM'] and c['source_author_sha256']==b['oldA']and c['actual_exact_current_bed_parent_source_sha256']==b['M']and c['exact_periderm_plan_sha256']==b['plan']and c['exact_independent_periderm_source_bounds_sha256']==N['INDEPENDENT'][slug]
s=next(x for x in c['actual_study_close_camera_rows']if x['shot']==shot);f=s['actual_source_frame'];assert s['actual_no_source_geometry_removed']and s['actual_fixed_camera_ortho_scale_m']>0
assert sha(archive)==q['source_exact_original_ring_archive_sha256']and sha(stock)==stocksha
P=Path(bpy.data.filepath);A=P.with_suffix('.author.json');a=read(A);assert a['sha256']==sha(P)and out.parent.is_dir()and not out.exists()and not out.with_suffix('.json').exists()and not out.with_name(out.stem+'-geometry.json').exists()
rt=read(stock)
if variant=='before':
 assert sha(P)==b['M']and sha(A)==b['A']and stocksha==b['stock']
 if slug=='jac':assert rt['native_master_sha256']==b['M']and rt['actual_native_wood_absolute_payload_count']==b['keys']
 else:assert rt['master_sha256']==b['M']and rt['actual_reopened_wood_key_payloads_exact_byte_equal']==b['keys']
else:
 ar=a['separate_temporal_periderm_material_study'];assert ar['source_master_sha256']==b['M']and ar['source_author_sha256']==b['A']and ar['exact_native_source_plan_sha256']==b['plan'] and ar['exact_independent_pure_source_bound_sha256']==N['INDEPENDENT'][slug]
 assert rt['native_master_sha256']==sha(P)and rt['native_author_sha256']==sha(A)and rt['actual_old_native_wood_key_payload_count']==b['keys']and rt['actual_all_new_material_fields_and_FCurve_keys_exact']and rt['actual_old_native_geometry_organ_owners_and_original_channels_exact'] and rt['actual_new_shader_graphs_exact']
D=bpy.data;S=bpy.context.scene;world=S.world;assert len(S.objects)==b['actors']and not D.libraries and S.camera.name==a['full_profile_camera'] and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
original_objects={o.name:o for o in S.objects};W=a['stable_axis_history'];woods={w['native_object']:D.objects[w['native_object']]for w in W};assert len(woods)==b['axes']
# Exact source state identity before assigning an ephemeral camera. If
# already independent after, its all-actor and mesh proof must match.
snapshot=N['proof_snapshot'](S,woods)
if variant=='after':assert snapshot==ar['actual_original_actor_geometry_camera_and_owner_signature']
S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
actual=[]
with np.load(archive,allow_pickle=False)as z:
 for i,h in zip(s['actual_wood_axes'],s['actual_exact_source_interpolated_target_geometry_float64_sha256']):
  w=W[i];o=D.objects[w['native_object']];e=o.evaluated_get(dg);mat=np.array(e.matrix_world,dtype='f8')
  assert np.max(np.abs(mat-np.eye(4)))<2.e-7 and not e.hide_render
  m=e.to_mesh()
  try:vp=N['cols'](m.vertices,'co',3).astype('f8')
  finally:e.to_mesh_clear()
  d=z['axis_%04d_dates'%i];v=z['axis_%04d_rings'%i];j=int(np.searchsorted(d,f,side='right'))
  if j==len(d):x=v[-1].astype('f8')
  elif j==0:x=v[0].astype('f8')
  else:
   u=(f-d[j-1])/(d[j]-d[j-1]);x=v[j-1].astype('f8')*(1-u)+v[j].astype('f8')*u
  assert hd(x)==h;want=x.reshape(-1,3);assert vp.shape==want.shape
  err=float(np.max(np.abs(vp-want)));assert err<5.e-6
  actual.append(dict(axis=i,native_actor=o.name,exact_interpolated_source_sha256=h,actual_native_evaluated_local_float32_sha256=hd(vp.astype('f4')),actual_native_max_source_vertex_error_m=err,actual_owner_world_matrix=mat.tolist()))
# Full native scene rays must actually reach the intended wood actors.
# A foreground leaflet/grass/ground occlusion fails this macro. No actor
# is removed to force an accepted image.
mat=np.asarray(s['actual_fixed_camera_matrix_world'],dtype='f8');loc=mat[:3,3];right=mat[:3,0];up=mat[:3,1];look=mat[:3,2];scale=s['actual_fixed_camera_ortho_scale_m'];allow={W[i]['native_object']for i in s['actual_wood_axes']}
rays=[]
for row in s['actual_source_target_surface_9_rays']:
 xx,yy=row['sample_xy_normalized'];org=loc+scale*(xx*right+yy*up)
 hit,where,normal,face,obj,matrix=S.ray_cast(dg,Vector(org),Vector(-look),distance=s['clip_end_m'])
 rays.append(dict(sample_xy_normalized=[xx,yy],actual_scene_ray_hit=bool(hit),actual_first_hit_actor=obj.original.name if hit and obj else None,actual_first_hit_m=tuple(where)if hit else None,actual_first_hit_normal=tuple(normal)if hit else None,actual_first_hit_is_intended_native_wood=bool(hit and obj and obj.original.name in allow),actual_face=int(face)))
assert rays[4]['actual_first_hit_is_intended_native_wood'] and sum(x['actual_first_hit_is_intended_native_wood']for x in rays)>=3
# Strict paired optics: geometry snapshot (old original channels,
# no material assignment changes for other actors), evaluated target
# shapes and full actual scene rays are the same on a before/after pair.
geom=dict(scope='Exact actual native matched periderm macro geometry and scene hit witness. No hidden actor tricks, same original current tree geometry. This is a source-motion scene proof, not visual approval.',species_slug=slug,variant=variant,shot=shot,frame=f,native_source_sha256=sha(P),native_source_author_sha256=sha(A),actual_exact_macro_plan_sha256=sha(camera),actual_source_geometry_full_actor_snapshot=snapshot,actual_source_evaluated_target_geometry=actual,actual_all_nine_native_scene_rays=rays,actual_same_source_geometry_actors_no_omission=True)
gp=out.with_name(out.stem+'-geometry.json');gp.write_text(json.dumps(geom,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
cdata=D.cameras.new('One exact temporary periderm macro camera');cam=D.objects.new('One exact temporary periderm macro camera',cdata);S.collection.objects.link(cam);cam.matrix_world=Matrix(mat.tolist());cdata.type='ORTHO';cdata.ortho_scale=scale;cdata.clip_start=s['clip_start_m'];cdata.clip_end=s['clip_end_m'];S.camera=cam
assert len(S.objects)==b['actors']+1 and all(S.objects.get(k)==v for k,v in original_objects.items())and S.world==world
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=16;S.cycles.use_adaptive_sampling=False;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.seed=579
S.render.resolution_x,S.render.resolution_y=s['actual_resolution'];S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.;S.render.film_transparent=False;S.render.use_motion_blur=False;S.render.use_file_extension=True
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.filepath=str(out)
S.render.threads_mode='FIXED';S.render.threads=4
bpy.ops.render.render(write_still=True)
assert out.is_file()and out.stat().st_size>1000 and sha(P)==geom['native_source_sha256']and sha(A)==geom['native_source_author_sha256']
rec=dict(scope='One actual native fixed-source periderm macro image. Old/new identical camera, actual target geometry proof, unchanged lighting and no actor removal; raw native image requires separate strict metadata seal. No real-world species/production acceptance.',species_slug=slug,variant=variant,shot=shot,frame=f,native_source_sha256=sha(P),native_source_author_sha256=sha(A),exact_current_source_stock_receipt_sha256=stocksha,exact_camera_plan_sha256=sha(camera),actual_native_geometry_receipt_sha256=sha(gp),raw_native_png_sha256=sha(out),actual_render_settings=dict(engine='CYCLES',native_device='CPU',native_samples=16,native_seed=579,native_denoise='OPENIMAGEDENOISE',adaptive_sampling=False,motion_blur=False,film_transparent=False,dimensions=s['actual_resolution']),source_actor_omissions=0,native_source_save=False)
out.with_suffix('.json').write_text(json.dumps(rec,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
print('ACTUAL NATIVE PERIDERM MATCHED MACRO',slug,variant,shot,f,rec['raw_native_png_sha256'],flush=True)
