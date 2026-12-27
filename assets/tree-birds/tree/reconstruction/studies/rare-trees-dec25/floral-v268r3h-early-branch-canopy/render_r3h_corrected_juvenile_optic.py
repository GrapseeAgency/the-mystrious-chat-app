"""Actual native V268R3 one-frame local optical diagnostic.
Use only after exact independent native stock, root-coordinated. No
source edit/save, visibility replacement, external assets, image postprocess,
or art acceptance claim. Current-fit young/close shots explicitly separate
from fixed adult seasonal camera comparison.
"""
import bpy,argparse,json,hashlib,math,sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

TAXON={'rhododendron-arboreum':'Rhododendron arboreum Sm.','camellia-japonica':'Camellia japonica L.'}
PEAK={'rhododendron-arboreum':407,'camellia-japonica':390}
ADULT=('adult-whole-bloom','adult-whole-post-bloom','adult-whole-winter','adult-whole-return')
SHOT_FRAMES={'seed-whole':(1,), 'juvenile-whole':(85,180),'young-whole':(115,), 'young-root':(115,), 'young-fork':(115,), 'adult-whole-post-bloom':(533,), 'adult-whole-winter':(648,), 'adult-whole-return':(720,), 'fruit-macro':(533,), 'bud-macro':(648,)}
PREFIX=('Evergreen leaf cohort ','Juvenile pioneer foliage ','True individual upper photosynthetic leaf ','New flush ','Initial juvenile true leaves','Advancing main apical vegetative bud','Open flower ','Resting bud ','Fruit capsule ','Detached flower ')

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact(p,h):assert p.is_file() and not p.is_symlink() and sha(p)==h,str(p)
def active(o):return not o.hide_render and max(abs(x) for x in o.scale)>.001
def bounds(points):
 assert len(points)>2
 return {'min_m':[min(p[k] for p in points) for k in range(3)],'max_m':[max(p[k] for p in points) for k in range(3)]}
def center(bb):return Vector(tuple((x+y)/2 for x,y in zip(bb['min_m'],bb['max_m'])))
def points_object(o,dg):
 eo=o.evaluated_get(dg);m=eo.to_mesh()
 try:return [eo.matrix_world@v.co for v in m.vertices]
 finally:eo.to_mesh_clear()
def world_corners(o,dg):
 eo=o.evaluated_get(dg)
 return [eo.matrix_world@Vector(c) for c in eo.bound_box]
def visibility_hash(scene):
 return hashlib.sha256(json.dumps([(o.name,bool(o.hide_render)) for o in sorted(scene.objects,key=lambda t:t.name)],separators=(',',':')).encode()).hexdigest()
def cam_signature(camera):
 q=camera.rotation_euler.to_quaternion()
 row={'location':list(camera.location),'rotation_euler_xyz':list(camera.rotation_euler),'rotation_quaternion':list(q),'lens_mm':float(camera.data.lens),'sensor_fit':camera.data.sensor_fit,'sensor_height_mm':float(camera.data.sensor_height),'sensor_width_mm':float(camera.data.sensor_width),'shift_x':float(camera.data.shift_x),'shift_y':float(camera.data.shift_y),'clip_start':float(camera.data.clip_start),'clip_end':float(camera.data.clip_end)}
 return row,hashlib.sha256(json.dumps(row,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def camera_from_plan(scene,row):
 d=bpy.data.cameras.new('V268R3 immutable seasonal optical lens')
 o=bpy.data.objects.new('V268R3 exact local seasonal optical camera',d);scene.collection.objects.link(o)
 o.location=Vector(row['location']);o.rotation_mode='XYZ'
 # Restore the exact recorded native Euler float32 components rather than
 # round-trip the quaternion through a newly rounded Euler conversion.
 o.rotation_euler=tuple(row['rotation_euler_xyz'])
 d.lens=row['lens_mm'];d.sensor_fit=row['sensor_fit'];d.sensor_height=row['sensor_height_mm'];d.sensor_width=row['sensor_width_mm'];d.shift_x=row['shift_x'];d.shift_y=row['shift_y'];d.clip_start=row['clip_start'];d.clip_end=row['clip_end'];d.dof.use_dof=False
 return o

def actual_fit_camera(scene,points,orientation,lens,margin,shot,clip):
 """Full measured native points fit, not inferred geometry or postcrop.
 A genuinely temporary current-fit camera, exact source unchanged.
 """
 bb=bounds(points);target=center(bb);back=orientation.normalized()
 d=bpy.data.cameras.new('Local V268R3 physical current-fit lens '+shot)
 o=bpy.data.objects.new('V268R3 actual current-fit camera '+shot,d);scene.collection.objects.link(o)
 d.lens=lens;d.sensor_fit='VERTICAL';d.sensor_height=24.;d.sensor_width=36.;d.clip_start=clip;d.clip_end=160.;d.dof.use_dof=False
 q=back.to_track_quat('Z','Y');o.rotation_mode='XYZ';o.rotation_euler=q.to_euler('XYZ')
 right=q@Vector((1,0,0));up=q@Vector((0,1,0))
 view=d.view_frame(scene=scene);tx=max(abs(v.x/v.z) for v in view);ty=max(abs(v.y/v.z) for v in view)
 m=1-2*margin;required=0.
 for p in points:
  rel=p-target;x=rel.dot(right);y=rel.dot(up);z=rel.dot(back)
  required=max(required,z+abs(x)/(tx*m),z+abs(y)/(ty*m),z+clip*3)
 o.location=target+back*max(required*1.015,clip*10)
 scene.camera=o;bpy.context.view_layer.update();return o

def projection(scene,camera,points):
 """Exact projection of all collected actual points using the current
 native perspective, verify extrema with Blender's authoritative helper.
 """
 q=camera.rotation_euler.to_quaternion();right=q@Vector((1,0,0));up=q@Vector((0,1,0));back=q@Vector((0,0,1));origin=camera.location
 view=camera.data.view_frame(scene=scene);tx=max(abs(v.x/v.z) for v in view);ty=max(abs(v.y/v.z) for v in view)
 assert abs(camera.data.shift_x)<1e-10 and abs(camera.data.shift_y)<1e-10
 values=[]
 for i,p in enumerate(points):
  r=p-origin;z=-r.dot(back);assert z>camera.data.clip_start
  values.append((.5+.5*r.dot(right)/(z*tx),.5+.5*r.dot(up)/(z*ty),z,i))
 extremes=[min(values,key=lambda p:p[0]),max(values,key=lambda p:p[0]),min(values,key=lambda p:p[1]),max(values,key=lambda p:p[1])]
 for x,y,z,i in extremes:
  v=world_to_camera_view(scene,camera,points[i]);assert abs(v.x-x)<2e-5 and abs(v.y-y)<2e-5
 return dict(actual_fit_point_count=len(points),projected_x_range=[extremes[0][0],extremes[1][0]],projected_y_range=[extremes[2][1],extremes[3][1]],camera_lens_mm=float(camera.data.lens),minimum_depth_m=min(x[2] for x in values))

def actor_census(scene,dg):
 out={}
 for o in scene.objects:
  for pref in PREFIX:
   if o.name.startswith(pref) and active(o):
    out[pref]=out.get(pref,0)+1;break
 return out

def core_points(scene,dg):
 core=scene.objects['Connected cambial wood | roots and scaffold']
 P=points_object(core,dg);p=[q for q in P if q.z>=-.018]
 assert len(p)>1000
 return core,p,len(P)

def whole_points(scene,dg,core):
 P=list(core);actors=0;minor=0
 for o in scene.objects:
  if any(o.name.startswith(x) for x in PREFIX) and active(o):
   P.extend(world_corners(o,dg));actors+=1
  elif 'axis_id' in o and not o.hide_render and float(o.data.bevel_factor_end)>.001 and float(o.data.bevel_depth)>1e-6:
   # Actual evaluated curve visible bounds rather than stock adult donors.
   q=world_corners(o,dg)
   if all(math.isfinite(x) for v in q for x in v):
    P.extend(q);minor+=1
 return P,actors,minor

def chosen_flower(scene,dg,kind,back):
 pref={'flower-macro':'Open flower ','flower-detail':'Open flower ','bud-macro':'Resting bud ','fruit-macro':'Fruit capsule '}[kind]
 options=[]
 for o in scene.objects:
  if not o.name.startswith(pref) or not active(o):continue
  eo=o.evaluated_get(dg);sz=max(abs(x) for x in eo.scale)
  if sz<(.72 if pref=='Open flower ' else .26):continue
  f=0.
  if pref=='Open flower ':
   mod=eo.modifiers.get('Botanical petal unfold')
   if mod is None:continue
   f=float(mod[o['corolla_open_socket']])
   if f<.82:continue
  forward=(eo.matrix_world.to_3x3()@Vector((0,0,1))).normalized()
  # Keep the actual outer, accessible bloom, with its true forward axis.
  world=eo.matrix_world.translation
  score=world.dot(back)+.55*forward.dot(back)+.12*sz+.1*f
  options.append((score,o,forward,sz,f))
 assert options,'actual visible mature reproductive actor unavailable'
 return max(options,key=lambda row:row[0])[1:]

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for a in ('input','sha256','stock-receipt','stock-sha256','species','shot','output'):p.add_argument('--'+a,required=True)
 p.add_argument('--frame',type=int,required=True);p.add_argument('--adult-camera-receipt');p.add_argument('--adult-camera-sha256')
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);src=Path(a.input);rp=Path(a.stock_receipt);out=Path(a.output)
 species=a.species;shot=a.shot;f=a.frame
 allowed=(PEAK[species],) if shot in ('adult-whole-bloom','flower-macro','flower-detail') else SHOT_FRAMES[shot];assert f in allowed
 exact(src,a.sha256);exact(rp,a.stock_sha256);stock=json.loads(rp.read_text());assert stock['sha256']==a.sha256 and stock['species']==species
 assert not out.exists();out.mkdir(parents=True,exist_ok=False)
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 scene=bpy.context.scene;assert scene['taxon']==TAXON[species] and 'V268R3' in scene['revision']
 scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 vis0=visibility_hash(scene);original_visibility={o.name:bool(o.hide_render)for o in scene.objects};original_camera=scene.camera;census=actor_census(scene,dg)
 base=scene.objects['Main fixed root portrait'];young=scene.objects['Detail camera • grounded young V268R f115']
 back=(young.rotation_euler.to_quaternion()@Vector((0,0,1))).normalized()
 baseback=(base.rotation_euler.to_quaternion()@Vector((0,0,1))).normalized()
 core,body,raw_count=core_points(scene,dg);bb=bounds(body);details={}
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24
 scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
 scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100
 scene.render.threads_mode='FIXED';scene.render.threads=2;scene.render.image_settings.file_format='PNG'
 scene.render.film_transparent=False;scene.render.use_file_extension=True
 if shot in ('seed-whole','juvenile-whole','young-whole') or shot in ADULT:
  points,actor_count,minor=whole_points(scene,dg,body);details.update(actual_visible_live_organ_actors_in_fit=actor_count,actual_visible_minor_wood_axes_in_fit=minor)
  # Soil/root neighborhood remains in composition without including giant
  # landscape bounds (which would shrink the whole living tree).
  points.extend([Vector((0,0,-.025)),Vector((.03,0,0)),Vector((-.03,0,0))])
  if shot=='adult-whole-bloom':
   assert not a.adult_camera_receipt
   camera=actual_fit_camera(scene,points,baseback,float(base.data.lens),.090,shot,.025)
   details['seasonal_camera_mode']='fixed adult camera derived from actual peak full-plant geometry; margin reserved for seasonal follow-through'
  elif shot in ADULT:
   assert a.adult_camera_receipt and a.adult_camera_sha256
   q=Path(a.adult_camera_receipt);exact(q,a.adult_camera_sha256);prior=json.loads(q.read_text())
   assert prior['scene_sha256']==a.sha256 and prior['stock_sha256']==a.stock_sha256 and prior['shot']=='adult-whole-bloom' and prior['source_frame']==PEAK[species]
   camera=camera_from_plan(scene,prior['camera_plan']);scene.camera=camera;bpy.context.view_layer.update()
   details.update(seasonal_camera_mode='exact retained adult bloom camera from same source',adult_bloom_camera_receipt_sha256=a.adult_camera_sha256)
  else:
   camera=actual_fit_camera(scene,points,back,float(young.data.lens),.055,shot,.008)
   details['seasonal_camera_mode']='separate current-fit biological age inspection, not equal-scale seasonal comparison'
  if f<365:assert census.get('Open flower ',0)==0,'visible premature flowers in actual native young state'
  if f<=263:assert census.get('Resting bud ',0)==0,'visible premature reproductive buds in actual juvenile native source'
 elif shot=='young-root':
  h=max(q.z for q in body);limit=max(.09,h*.22)
  points=[q for q in body if -.018<=q.z<=limit]
  assert len(points)>200
  # Include the actual near-ground sector in this deliberate anatomy view.
  points.extend([Vector((0,0,-.025)),Vector((.06,0,0)),Vector((-.06,0,0))])
  rcam=scene.objects['Detail camera • living root flare'];rb=(rcam.rotation_euler.to_quaternion()@Vector((0,0,1))).normalized()
  camera=actual_fit_camera(scene,points,rb,52.,.07,shot,.006)
  details.update(anatomy='actual living root plate and lowest trunk; upper plant intentionally out of this diagnostic view',selected_source_height_m=limit)
 elif shot=='young-fork':
  ids=stock['actual_welded_new_branch_ids'];assert len(ids)==7
  graph=json.loads(bpy.data.texts['Living tree axial graph.json'].as_string());axes=graph['axes']
  options=[]
  for i in ids:
   a0=axes[i]
   if f<a0['birth']:continue
   q=Vector(a0['points'][0]);direction=(Vector(a0['points'][-1])-q).normalized()
   options.append((direction.dot(back),i,q,direction))
  assert options,'no emerged actual young branch collar'
  _,i,q,direction=max(options,key=lambda x:x[0])
  # This is an explicitly small physical junction region in actual evaluated
  # skin. Neighboring distal tips are not hidden or replaced.
  radius=.19 if species.startswith('rho') else .135
  points=[p for p in body if (p-q).length<=radius]
  assert len(points)>160
  side=direction.cross(Vector((0,0,1))).normalized();oblique=(side*.82+back*.65+Vector((0,0,.21))).normalized()
  camera=actual_fit_camera(scene,points,oblique,58.,.075,shot,.005)
  details.update(anatomy='actual persistent welded young branch collar, deliberately local view',selected_source_axis=i,source_axis_seat_m=list(q),local_measure_radius_m=radius)
 else:
  actor,forward,sz,frac=chosen_flower(scene,dg,shot,baseback)
  points=points_object(actor,dg);assert len(points)>20
  selected_points=len(points);subscope='entire actual donor actor'
  if shot=='flower-detail' and species.startswith('rho'):
   # A Rhodo actual 19-bell truss, each contiguous donor block includes
   # the true pedicel, calyx, fused corolla and reproductive tissue.
   n=len(points);assert n%19==0
   stride=n//19;blocks=[points[i*stride:(i+1)*stride] for i in range(19)]
   i=max(range(19),key=lambda k:center(bounds(blocks[k])).dot(baseback))
   points=blocks[i];subscope=f'one actual native Rhododendron bell block {i} of 19; other truss/plant geometry remains visible'
  side=forward.cross(Vector((0,0,1)))
  if side.length<.08:side=forward.cross(Vector((0,1,0)))
  side.normalize()
  macroback=(forward*.84+side*.50+baseback*.32).normalized()
  camera=actual_fit_camera(scene,points,macroback,68.,.075,shot,.003)
  details.update(anatomy=subscope,actual_reproductive_actor=actor.name,actual_actor_scale=sz,actual_cup_open_fraction=frac,entire_actual_donor_vertex_count=selected_points,actual_selected_vertex_count=len(points),selected_world_bounds_m=bounds(points))
 assert active(scene.objects['Connected cambial wood | roots and scaffold'])
 scene.camera=camera;bpy.context.view_layer.update()
 pr=projection(scene,camera,points)
 assert all(.012<=v<=.988 for k in ('projected_x_range','projected_y_range') for v in pr[k]),('actual selected native projective coverage hold',pr)
 if shot in ('seed-whole','juvenile-whole','young-whole'):
  body_projection=projection(scene,camera,body);span=body_projection['projected_y_range'][1]-body_projection['projected_y_range'][0]
  # Actual living plant, not a remote ghost actor, must visibly occupy a
  # substantial part of the portrait. Keep every fitting actor and detail.
  assert span>=.50,('young connected body too small in actual camera',body_projection,pr)
  details.update(actual_body_portrait_projection=body_projection,actual_body_vertical_fraction=span)
 # Preserve literal original object registry/hide_render and prove one
 # exact temporary local camera. All scene objects still participate.
 camera_name=camera.name;camera_data=camera.data;assert camera_name not in original_visibility and camera.type=='CAMERA'
 with_temp={o.name:bool(o.hide_render) for o in scene.objects}
 assert set(with_temp)==set(original_visibility)|{camera_name} and all(with_temp[n]==v for n,v in original_visibility.items())
 vis_temp=visibility_hash(scene)
 cp,cs=cam_signature(camera)
 if shot in ADULT and shot!='adult-whole-bloom':
  assert cs==prior['camera_signature'],'same native seasonal camera exact signature mismatch'
 y=out/f'frame-{f:04d}.png';scene.render.filepath=str(y)
 print('ACTUAL_NATIVE_OPTIC_READY '+json.dumps(dict(shot=shot,frame=f,body_bounds=bb,tree_census=census,projection=pr,details=details)),flush=True)
 bpy.ops.render.render(write_still=True)
 assert y.is_file() and y.stat().st_size>1000
 # The old original-visibility hash incorrectly included the temporary
 # camera after render. Verify the exact full temporary registry before
 # deleting only that camera and restoring the exact original camera.
 # The same original hash must then match literally; no weakened gate.
 assert visibility_hash(scene)==vis_temp and {o.name:bool(o.hide_render)for o in scene.objects}==with_temp
 scene.camera=original_camera
 bpy.data.objects.remove(camera,do_unlink=True)
 assert camera_data.users==0
 bpy.data.cameras.remove(camera_data)
 bpy.context.view_layer.update()
 assert scene.camera==original_camera and visibility_hash(scene)==vis0 and {o.name:bool(o.hide_render)for o in scene.objects}==original_visibility
 details.update(exact_temporary_camera_visibility_hash=vis_temp,exact_original_visibility_hash_before_and_after=vis0,temporary_camera_removed=True,original_camera_restored=True)
 exact(src,a.sha256);exact(rp,a.stock_sha256)
 receipt=dict(scope='Actual single local native optical diagnostic only; artist pixel review, full film and app acceptance pending.',species=species,taxon=scene['taxon'],scene_sha256=a.sha256,stock_sha256=a.stock_sha256,source_frame=f,shot=shot,
  samples=24,denoiser='OPENIMAGEDENOISE',width=360,height=640,original_visibility_unchanged=True,no_scene_save=True,
  camera_plan=cp,camera_signature=cs,actual_projection=pr,actual_live_body_bounds_m=bb,actual_evaluated_connected_wood_vertex_count=raw_count,
  actual_visible_actor_census=census,details=details,outputs=[dict(file=y.name,sha256=sha(y),size_bytes=y.stat().st_size,frame=f)])
 (out/'complete.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
 print('SEALED_NATIVE_FRAMES 1',flush=True)
if __name__=='__main__':main()
