"""Small, fixed-optics native photos from a saved or unsaved Blender source."""
import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
D=bpy.data;S=bpy.context.scene
a=sys.argv[sys.argv.index('--')+1:]
dst=Path(a[0]);mode=a[1];opt=Path(a[2]);shots=a[3:]
dst.mkdir(exist_ok=True,parents=True)
p=Path(D.filepath)
with p.open('rb')as f:source=hashlib.file_digest(f,'sha256').hexdigest()
look=json.loads(opt.read_text())
d=D.cameras.new('Fixed temporary originally fallen leaf lens');c=D.objects.new(d.name,d);S.collection.objects.link(c)
d.lens=62.;d.clip_start=.005;d.clip_end=40.;d.dof.use_dof=False
S.render.engine='CYCLES';S.cycles.use_denoising=True;S.cycles.samples=8
S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=0
S.render.threads_mode='FIXED';S.render.threads=4;S.render.use_persistent_data=True
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.resolution_percentage=100
def camera_state():
 g=S.camera.evaluated_get(bpy.context.evaluated_depsgraph_get());o=g.data
 return dict(projection=[list(a)for a in g.matrix_world],optics=[o.lens,o.sensor_width,o.sensor_height,o.shift_x,o.shift_y,o.dof.use_dof,o.dof.focus_distance,o.dof.aperture_fstop])
cams={'wide':'Yoshino | at the garden wall','phone':'Profile | 390 × 844'}
r=[]
for val in shots:
 k,t=val.split('@');f=float(t);S.frame_set(int(f),subframe=f-int(f))
 if k.startswith('pocket'):
  a=look[k];C=Vector(a['center']);beam=Vector(a['beam']).normalized()
  c.location=C+beam*a['distance'];c.rotation_euler=(-beam).to_track_quat('-Z','Y').to_euler()
  S.camera=c;S.render.resolution_x=500;S.render.resolution_y=376
 else:
  S.camera=D.objects[cams[k]]
  S.render.resolution_x=390 if k=='phone'else 410
  S.render.resolution_y=844 if k=='phone'else 488
 bpy.context.view_layer.update()
 out=dst/f'{k}-{f:07.2f}.png';S.render.filepath=str(out.resolve())
 assert 'FINISHED' in bpy.ops.render.render(write_still=True)
 r.append(dict(frame=f,shot=k,filename=out.name,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
    size=[S.render.resolution_x,S.render.resolution_y],samples=S.cycles.samples,**camera_state()))
 (dst/'Optics.json').write_text(json.dumps(dict(sourced_body_sha256=source,mode=mode,frames=r),indent=2)+'\n')
 print('YOUNG WOOD PROOF',mode,f,k,flush=True)
