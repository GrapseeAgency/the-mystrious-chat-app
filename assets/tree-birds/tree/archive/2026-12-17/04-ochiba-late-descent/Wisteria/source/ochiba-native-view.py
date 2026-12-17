"""Temporary native lifecycle / phone render or matched close seasonal proof.
The portable source is never saved. No preview images enter the source archive.
"""
from pathlib import Path
import bpy,sys,os,numpy as np,hashlib,json
from mathutils import Vector
D=bpy.data;s=bpy.context.scene
print('LOADED EXACT OCHIBA',flush=True)
args=sys.argv[sys.argv.index('--')+1:];mode=args[0]
out=Path(os.environ['R2_PREVIEWS']);out.mkdir(parents=True,exist_ok=True)
assert s.name.startswith('Ochiba •')
hold={o for o in s.objects if 'Nokori · real first autumn donor'in o};assert len(hold)==5
hold|={o for o in s.objects if 'Ochiba original falling leaf'in o}
P=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
def fc(o,path,index=0):
 d=o.animation_data
 return d.action.fcurves.find(path,index=index)if d and d.action else None
def allowed(o,f):
 c=fc(o,'hide_render')
 return not ((c.evaluate(float(f)) if c else float(o.hide_render))>.5)
def frames_at(o,check):
 return any(allowed(o,f)for f in check)
wide=mode=='wide'
if wide:
 fr=(int(args[1]),);idx=args[2];camera=next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith(idx+' ·'))
else:
 assert mode in ('close','end')
 fr=(178,217)if mode=='close'else(259,)
 camera=None
scene_visible=set()
def group(c):
 if c.hide_render:return
 scene_visible.update(c.objects)
 for ch in c.children:group(ch)
group(s.collection)
keep={o for o in scene_visible if o.type=='LIGHT' or (o.type in ('MESH','CURVE','SURFACE')and frames_at(o,fr))}
keep|={o for o in s.objects if o.type=='EMPTY'}|hold
if camera:keep.add(camera)
def refs(nodes,seen):
 if nodes is None or nodes.name in seen:return set()
 seen.add(nodes.name);result=set()
 for nd in nodes.nodes:
  if hasattr(nd,'node_tree'):result|=refs(nd.node_tree,seen)
  for v in nd.inputs:
   q=getattr(v,'default_value',None)
   if isinstance(q,bpy.types.Object):result.add(q)
   elif isinstance(q,bpy.types.Collection):result.update(q.all_objects)
 return result
seen=set()
for _ in range(4):
 n=len(keep); add0=set()
 for o in list(keep):
  if o.parent:add0.add(o.parent)
  for c in o.constraints:
   if getattr(c,'target',None):add0.add(c.target)
  a=o.animation_data
  objects=[a,o.data.shape_keys.animation_data if o.type=='MESH'and o.data.shape_keys else None]
  for d in objects:
   if d:
    for f in d.drivers:
     for v in f.driver.variables:
      add0|={t.id for t in v.targets if isinstance(t.id,bpy.types.Object)}
  for m in o.modifiers:
   for z in ('object','target','origin','mirror_object','offset_object'):
    a=getattr(m,z,None)
    if isinstance(a,bpy.types.Object):add0.add(a)
   if m.type=='NODES':
    add0|=refs(m.node_group,seen)
    for k,v in m.items():
     if isinstance(v,bpy.types.Object):add0.add(v)
     if isinstance(v,bpy.types.Collection):add0.update(v.all_objects)
 keep|=add0
 if len(keep)==n:break
print('OPTICAL ACTORS',len(keep),flush=True)
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
print('TRANSIENT SCENE PRUNED',flush=True)
thumb=os.environ.get('WIDE_THUMBNAIL','0')=='1'
if wide:
 s.camera=camera
 s.render.resolution_x=int(camera['Width']);s.render.resolution_y=int(camera['Height']);s.render.resolution_percentage=38
 if thumb:
  s.render.use_simplify=True;s.render.simplify_subdivision_render=0
else:
 # Recreate the earlier study optics from the same actual ground and
 # returning green coordinates, not from a saved illustrative image.
 t=178;s.frame_set(t);g=bpy.context.evaluated_depsgraph_get()
 def coords(o):
  e=o.evaluated_get(g);a=np.empty(len(e.data.vertices)*3,dtype='f');e.data.vertices.foreach_get('co',a);M=np.asarray(e.matrix_world)
  return a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
 greens=[]
 for o in keep:
  if o.type!='MESH' or 'Ibuki attachment intervals'not in o or not allowed(o,t):continue
  if any(a<=t<=b for a,b in json.loads(o['Ibuki attachment intervals'])):greens.append(coords(o))
 if not greens:
  # An end-only crop may not retain a few actors dark at 259. The
  # same view is taken from the verified close pass through a lens receipt.
  q=json.loads((out/'close-lens.json').read_text());pos=q['position'];rotation=q['rotation'];zoom=q['scale']
 else:
  live=np.concatenate(greens);top=float(np.quantile(live[:,2],.47))
  low=live[live[:,2]<=top+.12];pile=np.concatenate([coords(o)for o in hold])
  cloud=np.concatenate((pile,low));direction=Vector((.67,-1,.67)).normalized()
  rot=(-direction).to_track_quat('-Z','Y')
  V=np.asarray([rot.inverted()@Vector(v)for v in cloud]);mid=(V.min(0)+V.max(0))*.5
  pos=list(rot@Vector(mid)+direction*2.45);rotation=list(rot)
  zoom=max(float(np.ptp(V[:,1])+.18),float((np.ptp(V[:,0])+.14)*760/622),.70)
 if mode=='end':
  q=json.loads((out/'close-lens.json').read_text());pos=q['position'];rotation=q['rotation'];zoom=q['scale']
 m=D.cameras.new('Nokori R2 / temporary matched camera');m.type='ORTHO';m.ortho_scale=zoom;m.clip_start=.015
 camera=D.objects.new(m.name,m);s.collection.objects.link(camera);s.camera=camera;camera.rotation_mode='QUATERNION'
 camera.rotation_quaternion=rotation;camera.location=pos
 if mode=='close':(out/'close-lens.json').write_text(json.dumps(dict(position=pos,rotation=rotation,scale=zoom),indent=2)+'\n')
 s.render.resolution_x=622 if mode=='close'else 402;s.render.resolution_y=760 if mode=='close'else 492;s.render.resolution_percentage=100
s.render.use_stamp_filename=False;s.render.use_persistent_data=False
s.cycles.seed=13;s.cycles.use_animated_seed=False;s.cycles.use_adaptive_sampling=False
s.cycles.use_denoising=True;s.cycles.samples=6 if wide else 12;s.cycles.max_bounces=3
if hasattr(s.cycles,'denoising_quality'):s.cycles.denoising_quality='FAST'
def render(label):
 s.render.filepath=str((out/(label+'.png')).resolve())
 bpy.ops.render.render(write_still=True)
if mode=='end':
 s.frame_set(259);g=bpy.context.evaluated_depsgraph_get()
 rest=[o for o in hold if not o.evaluated_get(g).hide_render]
 assert len(rest)==1 and rest[0].evaluated_get(g).color[3]==0.
 render('End-enabled-0259')
 for o in rest:
  fc(o,'hide_render').mute=True;o.hide_render=True
 bpy.context.view_layer.update()
 assert all(o.hide_render for o in hold)
 render('End-hidden-0259')
else:
 for f in fr:
  s.frame_set(f);label=f'View-{f:04d}-camera-{idx}'if wide else f'Litter-{f:04d}'
  render(label)
  if wide:
   q=dict(frame=f,native_camera=camera.name,temporary_preview_subdivision_cap=0 if thumb else None,
     unchanged_camera_transform=list(np.asarray(camera.matrix_world).reshape(-1)),
     captured_members=len(keep),file=label+'.png')
   (out/(label+'.json')).write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
