"""Render Blender's own animated geometry. No camera, model or light edits are saved.
-- output-directory trial|macro|before|wall|branch|portrait|movie|garden|angles [previous-studio.blend]
"""
from pathlib import Path
import bpy, math, sys, time, json, os, hashlib, runpy, struct
from mathutils import Matrix
L=runpy.run_path(str(Path(__file__).with_name('shots.py')))
cameras=L['cameras']
folder,mode,*args=sys.argv[sys.argv.index('--')+1:]
dest=Path(folder).resolve();dest.mkdir(exist_ok=True,parents=True)
source=Path(bpy.data.filepath).resolve()
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for buf in iter(lambda:f.read(1024**2),b''):h.update(buf)
 return h.hexdigest()
tree=bpy.context.scene
assert tree.get('main_base')=='a7d6eda4f1647b82d38507cc7c0ced56223a5131'
assert tree.get('pedicel_hubs')
read=None
if read:assert sha(source)==read['studio_sha256']
jobs=L['listings'](mode,read)
if mode=='trial' and os.environ.get('TEST_JOBS'):
 jobs=[(k,float(f),304,228,2) for k,f in [x.split(':')for x in os.environ['TEST_JOBS'].split(',')]]
sigs={source.name:sha(source)}
rows=[]
previous=[]
# Resume only after an exact source and exposure match. A fresh directory
# still computes each pose. Skip archived motion poses in scheduled batches.
cache=dest/(mode+'.json')
if mode in ('movie','garden') and cache.is_file():
 try:
  found=json.loads(cache.read_text())
  if found.get('inputs')==sigs:previous=found.get('frames',[])
 except ValueError:pass
def move(f):
 sc=bpy.context.scene
 sc.frame_set(math.floor(f),subframe=(f%1));bpy.context.view_layer.update()
 return sc
def measure(kind):
 lens=bpy.data.objects[cameras[kind]].evaluated_get(bpy.context.evaluated_depsgraph_get())
 optics=lens.data;dof=optics.dof
 if mode=="before":assert not dof.focus_object
 return dict(matrix=[list(x)for x in lens.matrix_world],
             optics={k:getattr(optics,k)for k in ['lens','sensor_fit','sensor_width','sensor_height','clip_start','clip_end','shift_x','shift_y']},
             dof={k:getattr(dof,k)for k in ['use_dof','focus_distance','aperture_fstop','aperture_blades','aperture_ratio','aperture_rotation']})
def measure_fork(s):
 # The same station in the saved, evaluated object, including the wind.
 import numpy as np
 dg=bpy.context.evaluated_depsgraph_get()
 ob=bpy.data.objects['Nurse wood | annual extension and release'].evaluated_get(dg)
 m=ob.data;ids=np.empty(len(m.vertices),'i');m.attributes['fork_id'].data.foreach_get('value',ids)
 cam=s.camera.evaluated_get(dg);pick=int(cam.get('lateral',3))
 mask=ids==pick
 assert mask.any(),(s.frame_current,pick,np.unique(ids))
 co=np.empty(3*len(ids),'f');m.vertices.foreach_get('co',co)
 p=co.reshape(-1,3)[mask].astype('d');p=np.c_[p,np.ones(len(p))]
 projection=cam.calc_matrix_camera(dg,x=s.render.resolution_x,y=s.render.resolution_y,scale_x=s.render.pixel_aspect_x,scale_y=s.render.pixel_aspect_y)
 mat=projection @ cam.matrix_world.inverted() @ ob.matrix_world
 a=p@np.asarray(mat,dtype='d').T
 uv=(1.+a[:,:2]/a[:,3:])*.5
 return dict(active_lateral=pick,sampled_vertices=len(p),centre_uv=uv.mean(0).tolist(),range_uv=[uv.min(0).tolist(),uv.max(0).tolist()],in_frame_fraction=float(np.mean(np.all((uv>=0)&(uv<=1),axis=1))),scope='New scale and cuff vertices tested against camera frustum, not occlusion by other objects.')

def delta(x,y):return max(abs(a-b)for v,w in zip(x,y)for a,b in zip(v,w))
if mode=='angles':
 # Two alternate native viewpoints. Keep the anchor and subject point,
 # never move a branch or hide a leaf to get an unobstructed result.
 from mathutils import Vector
 for key,lens in [('echo',32.),('late',56.)]:
  cam=bpy.data.objects[cameras[key]]
  outward=cam.rotation_euler.to_matrix()@Vector((0,0,1))
  d=cam.data.dof.focus_distance
  aim=cam.location-outward*d
  if key=='late':
   q=next(x for x in json.loads(tree['lateral_study']) if x['axis']==57)
   side=Vector(q['side']);tip=Vector(q['towards']).normalized();up=Vector(q['up']).normalized()
   outward=(-side+.33*tip-.16*up).normalized()
   cam.rotation_euler=(-outward).to_track_quat('-Z','Y').to_euler()
  close=d*lens/cam.data.lens
  cam.location=aim+outward*close;cam.data.lens=lens;cam.data.dof.focus_distance=close
if mode=='before':
 old=Path(args[0]).resolve()
 assert old!=source and sha(old)==tree['previous_hash']=='d196e55f3da62a79576517cd543061691313d0d0a2b71f723aa77bd04458ccb8'
 sigs[old.name]=sha(old)
 past=[]
 for a,f,*_ in jobs:
  move(f);past.append(measure(a))
 bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
 tree=bpy.context.scene
 for a in sorted({j[0]for j in jobs}):
  name=cameras[a]
  assert name not in bpy.data.objects
  temp=bpy.data.objects.new(name,bpy.data.cameras.new(name));tree.collection.objects.link(temp)
tree.render.image_settings.file_format='PNG';tree.render.image_settings.color_mode='RGB'
tree.render.resolution_percentage=100;tree.render.use_persistent_data=True
tree.cycles.use_denoising=True
assert tree.render.engine=='CYCLES'
if mode!='portrait':
 tree.cycles.max_bounces=3;tree.cycles.diffuse_bounces=2;tree.cycles.glossy_bounces=1
if mode in ('branch','wall','garden'):
 tree.cycles.max_bounces=2;tree.cycles.diffuse_bounces=1;tree.cycles.glossy_bounces=0
# Keep parent optical tests and edited renders at the exact saved flower mesh.
assert all(o.modifiers[0].render_levels==1 for o in bpy.data.collections['C | Pedicel and flower templates'].objects)
for seq,(a,f,w,h,n) in enumerate(jobs):
 if mode=='garden' and seq>=int(os.environ.get('GARDEN_LIMIT',len(jobs))):break
 if seq<len(previous):
  prior=previous[seq];filename=f'pose-{seq:03d}.png'if mode=='movie' else L['still_name'](a,f)
  keys=['order','file','frame','kind','camera','width','height','samples']
  if ([prior.get(k)for k in keys]==[seq,filename,f,a,cameras[a],w,h,n] and
      (dest/filename).is_file() and sha(dest/filename)==prior.get('sha256')):
   rows.append(prior);continue
 start=time.monotonic()
 name=cameras[a];tree.camera=bpy.data.objects[name]
 tree.render.resolution_x=w;tree.render.resolution_y=h;tree.cycles.samples=n
 if mode=='before':
  temp=tree.camera;row=past[seq];temp.matrix_world=Matrix(row['matrix'])
  for k,x in row['optics'].items():setattr(temp.data,k,x)
  for k,x in row['dof'].items():setattr(temp.data.dof,k,x)
 move(f)
 p=dest/(f'pose-{seq:03d}.png' if mode=='movie' else L['still_name'](a,f))
 record=dict(order=seq,file=p.name,frame=f,actual=tree.frame_current+tree.frame_subframe,kind=a,camera=name,width=w,height=h,samples=n)
 if mode!='portrait':
  record.update(measure(a))
  if a in ("angle-echo","angle-late","swell","early","echo","arch","late","pan") and mode!="before":record["framing"]=measure_fork(tree)
 if mode=='before':
  record['matrix_max_abs_delta']=delta(record['matrix'],past[seq]['matrix'])
  assert record['matrix_max_abs_delta']<1.e-6
  assert record['optics']==past[seq]['optics'] and record['dof']==past[seq]['dof']
 assert abs(record['actual']-f)<.00025
 if not p.exists() or mode=='trial':
  tree.render.filepath=str(p)
  assert 'FINISHED' in bpy.ops.render.render(write_still=True)
 with open(p,'rb') as png:
  assert struct.unpack('>II',png.read(24)[16:24])==(w,h)
 record['sha256']=sha(p);rows.append(record)
 print('NATIVE',mode,seq+1,len(jobs),a,f,round(time.monotonic()-start,2),flush=True)
 (dest/(mode+'.json')).write_text(json.dumps(dict(inputs=sigs,frames=rows),indent=2))
assert sigs[source.name]==sha(source)
if mode=='before':assert sigs[old.name]==sha(old)
