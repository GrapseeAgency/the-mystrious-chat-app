"""Render Blender's own animated geometry. No camera, model or light edits are saved.
-- output-directory trial|macro|before|wall|branch|portrait|movie [previous-studio.blend]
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
assert tree.get('main_base')=='d1ab9f290fb7532cb394b61cb466499e16b25972'
assert tree.get('pedicel_hubs')
read=L['read']() if mode in ('macro','movie') else None
if read:assert sha(source)==read['studio_sha256']
jobs=L['listings'](mode,read)
if mode=='trial' and os.environ.get('TEST_JOBS'):
 jobs=[(k,float(f),304,228,2) for k,f in [x.split(':')for x in os.environ['TEST_JOBS'].split(',')]]
sigs={source.name:sha(source)}
rows=[]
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
def framing(s):
 # Test the existing petal's own vertices against the saved camera's
 # projection. This measures framing, not visibility through other objects.
 import numpy as np
 dg=bpy.context.evaluated_depsgraph_get()
 ob=bpy.data.objects['Fan | clustered flowers'].evaluated_get(dg)
 m=ob.data
 tags=np.empty(len(m.vertices),'i');m.attributes['petal_id'].data.foreach_get('value',tags)
 mask=tags==450105
 assert mask.any()
 x=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',x)
 p=x.reshape(-1,3)[mask].astype('d');p=np.c_[p,np.ones(len(p))]
 cam=s.camera.evaluated_get(dg)
 projection=cam.calc_matrix_camera(dg,x=s.render.resolution_x,y=s.render.resolution_y,scale_x=s.render.pixel_aspect_x,scale_y=s.render.pixel_aspect_y)
 mat=projection @ cam.matrix_world.inverted() @ ob.matrix_world
 a=p@np.asarray(mat,dtype='d').T
 assert a[:,3].min()>cam.data.clip_start and a[:,3].max()<cam.data.clip_end
 uv=(1.+a[:,:2]/a[:,3:])*0.5
 return dict(serial=450105,sampled_vertices=len(p),centre_uv=uv.mean(0).tolist(),range_uv=[uv.min(0).tolist(),uv.max(0).tolist()],visible_field_fraction=float(np.mean(np.all((uv>=0)&(uv<=1),axis=1))),scope='Projected vertices in frame before occlusion, not a count of exposed pixels.')

def delta(x,y):return max(abs(a-b)for v,w in zip(x,y)for a,b in zip(v,w))
if mode=='before':
 old=Path(args[0]).resolve()
 assert old!=source and sha(old)==tree['previous_hash']=='fdf77f2fbc4a30765718b948d57d3ba65b4cd4e16ffbe5daeb51798aa0e8a9bd'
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
if mode in ('branch','wall'):
 tree.cycles.max_bounces=2;tree.cycles.diffuse_bounces=1;tree.cycles.glossy_bounces=0
# Keep parent optical tests and edited renders at the exact saved flower mesh.
assert all(o.modifiers[0].render_levels==1 for o in bpy.data.collections['C | Pedicel and flower templates'].objects)
for seq,(a,f,w,h,n) in enumerate(jobs):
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
  if a=="air" and mode!="before":record["framing"]=framing(tree)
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
