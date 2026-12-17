"""Temporary matched stock Blender images, never saves the native source."""
import bpy,numpy as np,sys,os,json,math,hashlib
from pathlib import Path
from mathutils import Vector
D=bpy.data;S=bpy.context.scene;assert S.name.startswith('Awase •')
out=Path(os.getenv('R2_PREVIEWS','tmp/previews'));out.mkdir(parents=True,exist_ok=True)
d=json.loads(Path('tmp/awase-readback.json').read_text())
mode,ref=sys.argv[sys.argv.index('--')+1:]
group='Awase · pinnae release across the rachis'
def setf(f):
 g=math.floor(f);S.frame_set(g,subframe=f-g)
def allowed(o,f):
 a=o.animation_data
 g=a.action.fcurves.find('hide_render') if a and a.action else None
 return not (g.evaluate(f)>.5 if g else o.hide_render)
def coords(o):
 q=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 x=np.empty(len(q.data.vertices)*3,'f');q.data.vertices.foreach_get('co',x);A=np.asarray(q.matrix_world,dtype='d')
 return x.reshape(-1,3)@A[:3,:3].T+A[:3,3]
SS=set()
def objects(c):
 if c.hide_render:return
 SS.update(c.objects)
 for ch in c.children:objects(ch)
objects(S.collection)
if mode=='close':
 cand=[g for g in d['per_phase_and_arm']if g['phase']==ref]
 g=max(cand,key=lambda g:g['final_modifier_stack_max_mm'])
 nr=g['start']+g['duration']*.5
 leaf=D.objects[g['native_leaf']]
 setf(nr)
 focus=leaf.matrix_world.translation.copy()
 dd=Vector((.65,-1,.68)).normalized()
 keep={o for o in SS if o.type=='LIGHT'}
 keep|={o for o in SS if o.type=='MESH'and (o.name.startswith(('A · arm','A · stem','Shoulder','Trained','Garden','Floor')) or ('Leaflets'in o and (o.matrix_world.translation-focus).length<.14)) and allowed(o,nr)}
 # Names of old wood branches can begin with A · arm just like pinnate actors.
 keep={o for o in keep if 'Leaflets'not in o or (o.matrix_world.translation-focus).length<.13};keep.add(leaf)
 locs=[nr]
else:
 assert mode=='phone'
 nr=float(ref);leaf=None
 camera=next(o for o in S.objects if o.type=='CAMERA'and o.name.startswith('21 ·'))
 keep={o for o in SS if o.type=='LIGHT'or o.type in ('MESH','CURVE','SURFACE')and allowed(o,nr)}
 keep.add(camera);locs=[nr]
def refs(nd,seen):
 if nd is None or nd.name in seen:return set()
 seen.add(nd.name);rr=set()
 for z in nd.nodes:
  if hasattr(z,'node_tree'):rr|=refs(z.node_tree,seen)
  for i in z.inputs:
   v=getattr(i,'default_value',None)
   if isinstance(v,bpy.types.Object):rr.add(v)
   elif isinstance(v,bpy.types.Collection):rr.update(v.all_objects)
 return rr
seen=set()
for j in range(5):
 old=len(keep);add=set()
 for o in list(keep):
  if o.parent:add.add(o.parent)
  for c in o.constraints:
   if getattr(c,'target',None):add.add(c.target)
  for a in (o.animation_data, o.data.shape_keys.animation_data if o.type=='MESH'and o.data.shape_keys else None):
   if a:
    add|={t.id for fc in a.drivers for v in fc.driver.variables for t in v.targets if isinstance(t.id,bpy.types.Object)}
  for m in o.modifiers:
   if m.type=='NODES':
    add|=refs(m.node_group,seen)
    for k,v in m.items():
     if isinstance(v,bpy.types.Object):add.add(v)
     elif isinstance(v,bpy.types.Collection):add.update(v.all_objects)
   for k in ('object','target','origin','mirror_object','offset_object'):
    p=getattr(m,k,None)
    if isinstance(p,bpy.types.Object):add.add(p)
 keep|=add
 if len(keep)==old:break
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def render(name):
 S.render.filepath=str((out/(name+'.png')).resolve())
 bpy.ops.render.render(write_still=True)
 return name+'.png'
S.render.use_stamp_filename=False;S.render.use_persistent_data=False
S.cycles.seed=8;S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.use_denoising=True
S.cycles.max_bounces=3;S.cycles.samples=9 if mode=='close'else 6
if hasattr(S.cycles,'denoising_quality'):S.cycles.denoising_quality='FAST'
setf(nr)
if mode=='close':
 pp=coords(leaf);rot=(-dd).to_track_quat('-Z','Y');r0=rot.inverted()
 cloud=np.asarray([r0@Vector(v)for v in pp]);center=rot@Vector((cloud.max(0)+cloud.min(0))*.5)
 camera_data=D.cameras.new('Awase | matched lens');camera_data.type='ORTHO';camera_data.clip_start=.005
 camera_data.ortho_scale=max(.145,float(np.ptp(cloud[:,0])*.1+np.ptp(cloud[:,1])*1.8),float(np.ptp(cloud[:,0])*1.46))
 camera=D.objects.new(camera_data.name,camera_data);S.collection.objects.link(camera);S.camera=camera
 camera.rotation_mode='QUATERNION';camera.rotation_quaternion=rot;camera.location=center+dd*1.4
 S.render.resolution_x=560;S.render.resolution_y=628;S.render.resolution_percentage=100
 culled=sorted(o.name for o in keep if group in o.modifiers);key=ref.lower().replace(' ','-')
 leafname=leaf.name
else:
 S.camera=camera;S.render.resolution_x=int(camera['Width']);S.render.resolution_y=int(camera['Height']);S.render.resolution_percentage=43
 S.render.use_simplify=True;S.render.simplify_subdivision_render=0
 culled=sorted(o.name for o in keep if group in o.modifiers);key=f'phone-{int(nr):04d}';leafname=None
print('MATCHED NATIVE OPTICS WILL RENDER',key,'actors',len(keep),'target',leafname,flush=True)
files=[]
for typ in ('Prior','Awase'):
 for n in culled:
  o=D.objects[n];m=o.modifiers[group];m.show_viewport=m.show_render=(typ=='Awase');o.update_tag()
 bpy.context.view_layer.update()
 files.append(render(key+'-'+typ))
q=dict(frame=nr,subject=leafname,camera=camera.name,temporary_subdivision_cap=None if mode=='close'else 0,
 original_camera_matrix=np.array(camera.matrix_world).ravel().tolist(),retained_scene_actors=len(keep),images={n:hashlib.sha256((out/n).read_bytes()).hexdigest()for n in files},
 scope='Exact Awase stock reopen split only by the new modifier’s render gate, same camera, shot, seed, wood and older positions. Phone views use original saved optics; close optics temporarily isolate the chosen station.')
(out/(key+'.json')).write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n')
