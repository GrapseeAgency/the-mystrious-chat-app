"""Native same-lens A/B on the exact model; never writes either editable."""
from pathlib import Path
import bpy, hashlib, json, os, sys, math, numpy as np
from mathutils import Vector
D=bpy.data; S=bpy.context.scene
assert S.name.startswith('Tare •')
read=json.loads(Path(os.getenv('TARE_READBACK','tmp/tare-readback-v3.json')).read_text())
with open(D.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==read['master_sha256']
args=sys.argv[sys.argv.index('--')+1:];mode=args[0]
p=Path(os.environ.get('TARE_PREVIEWS','tmp/previews'));p.mkdir(parents=True,exist_ok=True)
MOD='Tare · supported pod weight'
def fr(t):z=math.floor(t);S.frame_set(z,subframe=t-z)
def allowed(o,t):
 a=o.animation_data
 h=a.action.fcurves.find('hide_render')if a and a.action else None
 return not (h.evaluate(t)>.5 if h else o.hide_render)
def local(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.data
 b=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',b)
 A=np.asarray(e.matrix_world,dtype='d');return b.reshape(-1,3)@A[:3,:3].T + A[:3,3]
visible=set()
def collect(c):
 if c.hide_render:return
 visible.update(c.objects)
 for a in c.children:collect(a)
collect(S.collection)
if mode=='phone':
 t=float(args[1]); v=None;camera=next(x for x in S.objects if x.type=='CAMERA'and x.name.startswith('21 ·'))
 L={o for o in visible if o.type=='LIGHT' or o.type in ('MESH','CURVE','SURFACE')and allowed(o,t)};L.add(camera)
else:
 assert mode in ('close','seam')
 ranked=sorted(read['measurements'],key=lambda z:max(p['world_body_shift_mm']for p in z['matched_cage_and_render_tissue']),reverse=True)
 rank=int(args[1]);r=ranked[rank];v=D.objects[r['subject']]
 t=float(r['crest']) if mode=='close'else float(r['first_seed'])+.5;fr(t)
 origin=v.matrix_world.translation.copy()
 L={o for o in visible if o.type=='LIGHT' or o.type=='MESH' and allowed(o,t) and ('Leaflets'not in o and o.name.startswith(('A · arm','A · stem','Shoulder','Floor','Garden','Trained')) or (o.matrix_world.translation-origin).length<.23)}
 L.add(v)
seen=set()
def deps(g):
 if not g or g.name in seen:return set()
 seen.add(g.name);add=set()
 for a in g.nodes:
  if hasattr(a,'node_tree'):add|=deps(a.node_tree)
  for w in a.inputs:
   c=getattr(w,'default_value',None)
   if isinstance(c,bpy.types.Object):add.add(c)
   elif isinstance(c,bpy.types.Collection):add.update(c.all_objects)
 return add
for _ in range(7):
 n=len(L);r=set()
 for o in L:
  if o.parent:r.add(o.parent)
  for c in o.constraints:
   if getattr(c,'target',None):r.add(c.target)
  for a in (o.animation_data, o.data.shape_keys.animation_data if o.type=='MESH'and o.data.shape_keys else None):
   if a:
    r|={t.id for x in a.drivers for z in x.driver.variables for t in z.targets if isinstance(t.id,bpy.types.Object)}
  for m in o.modifiers:
   if m.type=='NODES':
    r|=deps(m.node_group)
    for k,vv in m.items():
     if isinstance(vv,bpy.types.Object):r.add(vv)
     elif isinstance(vv,bpy.types.Collection):r.update(vv.all_objects)
   for k in ('object','target','origin','mirror_object','offset_object'):
    vv=getattr(m,k,None)
    if isinstance(vv,bpy.types.Object):r.add(vv)
 L|=r
 if n==len(L):break
D.batch_remove(ids=[o for o in D.objects if o not in L]);D.orphans_purge(do_recursive=True)
fr(t)
if v:
 direction=Vector((.57,-1,.24)).normalized()
 rot=(-direction).to_track_quat('-Z','Y');rt=rot.inverted()
 body=np.asarray([rt@Vector(z)for z in local(v)])
 mid=(body.min(0)+body.max(0))*.5;mid[1]+=.018
 cam=D.cameras.new('Tare | same native contact view');cam.type='ORTHO';cam.ortho_scale=max(.18,float(np.ptp(body[:,1])+.085));cam.clip_start=.01
 camera=D.objects.new(cam.name,cam);S.collection.objects.link(camera);S.camera=camera
 camera.rotation_mode='QUATERNION';camera.rotation_quaternion=rot;camera.location=rot@Vector(mid)+direction*1.5
 S.render.resolution_x=564;S.render.resolution_y=686;S.render.resolution_percentage=100
 token=f'{mode}-{rank}-{t:.2f}'
else:
 S.camera=camera;S.render.resolution_x=int(camera['Width']);S.render.resolution_y=int(camera['Height']);S.render.resolution_percentage=45
 S.render.use_simplify=True;S.render.simplify_subdivision_render=0;token='phone-'+str(int(t))
S.render.use_stamp_filename=False;S.render.use_persistent_data=False
S.cycles.seed=22;S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.use_denoising=True
S.cycles.max_bounces=3;S.cycles.samples=10 if v else 6
if hasattr(S.cycles,'denoising_quality'):S.cycles.denoising_quality='FAST'
receipt=dict(frame=t,subject=v.name if v else None,native_camera=camera.name,scope='Identical real saved native pose and optics, with only the reversible added Tare body modifier toggled. Whole-plant view uses the original phone optics with temporary base-subdivision preview quality.',
 camera_matrix=np.asarray(camera.matrix_world,dtype='d').ravel().tolist(),source_sha256=read['master_sha256'],images={})
for typ in ['Awase','Tare']:
 for o in L:
  if MOD in o.modifiers:
   a=o.modifiers[MOD];a.show_render=a.show_viewport=typ=='Tare';o.update_tag()
 bpy.context.view_layer.update()
 name=p/(token+'-'+typ+'.png')
 S.render.filepath=str(name.resolve())
 bpy.ops.render.render(write_still=True)
 with name.open('rb')as f:receipt['images'][name.name]=hashlib.file_digest(f,'sha256').hexdigest()
(p/(token+'.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print('NATIVE TARE MATCHED VIEW',token,flush=True)
