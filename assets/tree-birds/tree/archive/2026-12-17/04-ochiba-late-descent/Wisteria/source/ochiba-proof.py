"""Actual stock native views on one exact Ochiba scene. Never saves it."""
from pathlib import Path
from mathutils import Vector
import bpy,math,numpy as np,json,hashlib,os,sys
D=bpy.data;S=bpy.context.scene
assert S.name.startswith('Ochiba •')
B=Path(D.filepath)
with B.open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
assert sha==json.loads(Path('tmp/ochiba-readback.json').read_text())['master_sha256']
root=Path(os.getenv('OCHIBA_REVIEW','tmp/previews'));root.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0];F=tuple(int(a)for a in args[1:]);assert len(F)<=2 and len(F)>=1
C=next(o for o in S.objects if o.type=='CAMERA'and o.name.startswith(('25 ·'if mode=='young'else'21 ·')))
V=set()
def collect(c):
 if c.hide_render:return
 V.update(c.objects)
 for x in c.children:collect(x)
collect(S.collection)
def allowed(o,t):
 a=o.animation_data
 g=a.action.fcurves.find('hide_render')if a and a.action else None
 return not (g.evaluate(t)>=.5 if g else o.hide_render)
keep={o for o in V if o.type=='LIGHT' or o.type in ('MESH','CURVE','SURFACE')and any(allowed(o,t)for t in F)}
keep.add(C)
if mode=='ground':
 assert F==(978,)
 # The original donor is still needed for the matched before-state even if
 # its rendered leaf was already retired by this winter date.
 for o in S.objects:
  if 'Ochiba original falling leaf'in o:
   keep.add(o);keep.add(D.objects[o['Ochiba original falling leaf']])
seen=set()
def deps(n):
 if not n or n.name in seen:return set()
 seen.add(n.name);R=set()
 for a in n.nodes:
  if hasattr(a,'node_tree'):R|=deps(a.node_tree)
  for k in a.inputs:
   v=getattr(k,'default_value',None)
   if isinstance(v,bpy.types.Object):R.add(v)
   elif isinstance(v,bpy.types.Collection):R.update(v.all_objects)
 return R
for _ in range(8):
 old=len(keep);add=set()
 for p in keep:
  if p.parent:add.add(p.parent)
  for c in p.constraints:
   if getattr(c,'target',None):add.add(c.target)
  for x in (p.animation_data,p.data.shape_keys.animation_data if p.type=='MESH'and p.data.shape_keys else None):
   if x:
    for f in x.drivers:
     for v in f.driver.variables:add.update(t.id for t in v.targets if isinstance(t.id,bpy.types.Object))
  for m in p.modifiers:
   if m.type=='NODES':
    add|=deps(m.node_group)
    add.update(v for k,v in m.items()if isinstance(v,bpy.types.Object))
    for k,v in m.items():
     if isinstance(v,bpy.types.Collection):add.update(v.all_objects)
   for z in ('object','target','origin','mirror_object','offset_object'):
    v=getattr(m,z,None)
    if isinstance(v,bpy.types.Object):add.add(v)
 keep|=add
 if len(keep)==old:break
print('OPTICAL CUTOFF',mode,F,len(keep),flush=True)
# Capture the old action references before orphan purge removes unused originals.
oldhold=[]
if mode=='ground':
 for u in keep:
  if 'Ochiba original falling leaf'in u:
   orig=D.objects[u['Ochiba original falling leaf']];act=D.actions[orig['Ochiba exact stored original action']]
   assert act.use_fake_user
   oldhold.append((u,orig,act,orig.animation_data.action))
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
S.render.use_persistent_data=False;S.render.use_stamp_filename=False
S.cycles.seed=19;S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.use_denoising=True
S.cycles.samples=7 if mode in ('young','ground')else 6;S.cycles.max_bounces=3
if hasattr(S.cycles,'denoising_quality'):S.cycles.denoising_quality='FAST'
if mode=='ground':
 spot=[o.matrix_world.translation for o,_,_,_ in oldhold if o['Ochiba original autumn window']=='mature autumn']
 S.frame_set(978);spot=[o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation for o,_,_,_ in oldhold if o['Ochiba original autumn window']=='mature autumn']
 assert len(spot)==18
 q=np.array(spot);mid=Vector((*np.mean(q[:,:2],axis=0),.16));dir=Vector((.55,-1.,.82)).normalized()
 cam=D.cameras.new('Ochiba | matched native floor study');cam.type='ORTHO';cam.ortho_scale=max(1.85,float(np.ptp(q[:,0])+.38))
 C=D.objects.new(cam.name,cam);S.collection.objects.link(C);C.rotation_mode='QUATERNION'
 C.rotation_quaternion=(-dir).to_track_quat('-Z','Y');C.location=mid+dir*.7*cam.ortho_scale
 S.render.resolution_x=760;S.render.resolution_y=662;S.render.resolution_percentage=100
else:
 S.render.resolution_x=int(C['Width']);S.render.resolution_y=int(C['Height']);S.render.resolution_percentage=39
 if mode!='young':
  S.render.use_simplify=True;S.render.simplify_subdivision_render=0
S.camera=C
def render(name,t):
 S.frame_set(t)
 path=root/(name+'.png');S.render.filepath=str(path.resolve());bpy.ops.render.render(write_still=True)
 with path.open('rb')as f:md=hashlib.file_digest(f,'sha256').hexdigest()
 r=dict(file=path.name,file_sha256=md,native_camera=C.name,camera_transform=np.array(C.matrix_world).ravel().tolist(),
  frame=t,source_sha256=sha,temporary_subdivision_cap=0 if mode not in ('young','ground')else None,held_frame_not_app=True)
 (root/(name+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 print('OCHIBA NATIVE VIEW VERIFIED',name,md,flush=True)
if mode=='ground':
 render('Winter-ground-Ochiba',978)
 for u,orig,act,_ in oldhold:
  r=u.animation_data.action.fcurves.find('hide_render');r.mute=True;u.hide_render=True
  orig.animation_data.action=act;orig.update_tag()
 bpy.context.view_layer.update()
 render('Winter-ground-Tare',978)
else:
 for f in F:render(f'Native-{f:04d}',f)
