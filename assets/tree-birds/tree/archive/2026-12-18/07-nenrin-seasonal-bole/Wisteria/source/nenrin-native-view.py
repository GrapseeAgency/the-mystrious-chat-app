"""Temporary native lifecycle / phone render or matched close seasonal proof.
The portable source is never saved. No preview images enter the source archive.
"""
from pathlib import Path
import bpy,sys,os,numpy as np,hashlib,json
from mathutils import Vector
D=bpy.data;s=bpy.context.scene
print('LOADED NATIVE INDEPENDENT OPTICS',D.filepath,flush=True)
args=sys.argv[sys.argv.index('--')+1:];mode=args[0]
out=Path(os.environ['R2_PREVIEWS']);out.mkdir(parents=True,exist_ok=True)
assert s.name.startswith('Ochiba •')
hold=set()
def fc(o,path,index=0):
 d=o.animation_data
 return d.action.fcurves.find(path,index=index)if d and d.action else None
def allowed(o,f):
 c=fc(o,'hide_render')
 return not ((c.evaluate(float(f)) if c else float(o.hide_render))>.5)
def frames_at(o,check):
 return any(allowed(o,f)for f in check)
wide=mode=='wide'; fr=(int(args[1]),);subject=None;camera=None
ip=args[2]; variant=args[3]
if wide:
 camera=next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith(ip+' ·'))
else:
 assert mode=='close';subject=D.objects[ip]
scene_visible=set()
def group(c):
 if c.hide_render:return
 scene_visible.update(c.objects)
 for ch in c.children:group(ch)
group(s.collection)
keep={o for o in scene_visible if o.type=='LIGHT' or (o.type in ('MESH','CURVE','SURFACE')and frames_at(o,fr))}
keep|={o for o in s.objects if o.type=='EMPTY'}|hold
if camera:keep.add(camera)
if subject:keep.add(subject)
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

f=fr[0];s.frame_set(f)
if wide:
 assert camera
 s.camera=camera
 s.render.resolution_x=int(camera['Width']);s.render.resolution_y=int(camera['Height']);s.render.resolution_percentage=42
 if f>680:
  s.render.use_simplify=True;s.render.simplify_subdivision_render=0
else:
 from bpy_extras.object_utils import world_to_camera_view
 g=bpy.context.evaluated_depsgraph_get()
 e=subject.evaluated_get(g);assert not e.hide_render
 A=np.empty(3*len(e.data.vertices),'f');e.data.vertices.foreach_get('co',A)
 M=np.asarray(e.matrix_world)
 points=A.reshape(-1,3)@M[:3,:3].T+M[:3,3]
 a=np.ptp(points,axis=0)
 old_lens=out/('lens-'+str(f)+'.json')
 if variant=='old':
  # A slight side view of the actual old braid. The same frozen lens is reused,
  # without replacing the source camera or changing the visual style.
  v=Vector((.57,-1,.15)).normalized()
  rot=(-v).to_track_quat('-Z','Y')
  band=points[(points[:,2]>.19)&(points[:,2]<1.63)]
  assert len(band)>250
  view=np.array([rot.inverted()@Vector(p)for p in band])
  mid=(view.max(0)+view.min(0))*.5
  scale=max(.85,1.04*max(float(np.ptp(view[:,0])),float(np.ptp(view[:,1]))))
  pos=rot@Vector(mid)+v*max(1.9,2.*scale)
  q=dict(frame=f,subject=subject.name,location=list(pos),rotation=list(rot),scale=scale)
  assert not old_lens.exists()
  old_lens.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
 else:
  q=json.loads(old_lens.read_text());assert q['frame']==f and q['subject']==subject.name
  pos=q['location'];rot=q['rotation'];scale=q['scale']
 m=D.cameras.new('Nenrin • temporary matched winter-bole lens');m.type='ORTHO';m.ortho_scale=scale;m.clip_start=.01
 camera=D.objects.new(m.name,m);s.collection.objects.link(camera);camera.rotation_mode='QUATERNION';camera.rotation_quaternion=rot
 camera.location=pos;s.camera=camera
 s.render.resolution_x=680;s.render.resolution_y=780;s.render.resolution_percentage=100
s.render.use_stamp_filename=False;s.render.use_persistent_data=False
s.cycles.seed=29;s.cycles.use_animated_seed=False;s.cycles.use_adaptive_sampling=False
s.cycles.use_denoising=True;s.cycles.samples=7 if wide else 16;s.cycles.max_bounces=4
if hasattr(s.cycles,'denoising_quality'):s.cycles.denoising_quality='FAST'
s.render.filepath=str((out/f'{mode}-{f:04d}-{variant}.png').resolve());assert not Path(s.render.filepath).exists()
bpy.ops.render.render(write_still=True)
with open(D.filepath,'rb')as z:source_sha=hashlib.file_digest(z,'sha256').hexdigest()
x=dict(frame=f,source_variant=variant,source_sha256=source_sha,camera=camera.name,optical_preview_only=True,view=mode,
      original_lens=wide,root_sample_count=len(keep),temporary_base_subdivision=wide and f>680,
      image=Path(s.render.filepath).name,resolution=[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage])
(out/f'{mode}-{f:04d}-{variant}.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
