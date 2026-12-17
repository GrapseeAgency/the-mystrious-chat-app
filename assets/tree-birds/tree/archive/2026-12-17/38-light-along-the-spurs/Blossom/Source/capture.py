"""Registered native Yoshino images. Temporary lenses are never saved."""
from pathlib import Path
import json,sys,hashlib,bpy
from mathutils import Vector
D=bpy.data;S=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
dst=Path(args[0]);mode=args[1]
layout=Path(args[2])
settings=json.loads(layout.read_text())if layout.is_file()else {}
dst.mkdir(exist_ok=True,parents=True)
def hash(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
source=hash(Path(D.filepath))
S.render.engine='CYCLES';S.cycles.use_denoising=True
S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=0
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.threads_mode='FIXED';S.render.threads=4;S.render.use_persistent_data=True;S.render.resolution_percentage=100
if any(q.startswith(('spray','warm','cool'))for q in args[3:]):
 lens=D.cameras.new('Temporary lens at a retained untagged branch')
 camera=D.objects.new(lens.name,lens);S.collection.objects.link(camera);lens.clip_start=.007;lens.dof.use_dof=False
reg=[]
for v in args[3:]:
 k,t=v.split('@');T=float(t);S.frame_set(int(T),subframe=T-int(T))
 if k=='garden':
  S.camera=D.objects['Yoshino | at the garden wall'];x,y,s=518,620,10
 elif k=='wall':
  S.camera=D.objects['Yoshino | whole specimen'];x,y,s=490,540,9
 else:
  z=settings[k];target=Vector(z['site']);beam=Vector(z['beam']).normalized()
  camera.location=target+beam*z['distance'];camera.rotation_euler=(-beam).to_track_quat('-Z','Y').to_euler()
  lens.lens=z.get('lens',74.)
  S.camera=camera;x,y,s=530,420,10
 bpy.context.view_layer.update()
 S.render.resolution_x=x;S.render.resolution_y=y;S.cycles.samples=s
 d=S.camera.evaluated_get(bpy.context.evaluated_depsgraph_get());c=d.data;f=dst/f'{k}-{T:07.2f}.png'
 S.render.filepath=str(f.resolve())
 assert 'FINISHED'in bpy.ops.render.render(write_still=True)
 reg.append(dict(frame=T,shot=k,filename=f.name,sha256=hash(f),size=[x,y],samples=s,
   world=[list(u) for u in d.matrix_world],optics=[c.lens,c.sensor_width,c.sensor_height,c.shift_x,c.shift_y,c.dof.use_dof,c.dof.focus_distance,c.dof.aperture_fstop]))
 (dst/'Optics.json').write_text(json.dumps(dict(source_sha256=source,mode=mode,frames=reg),indent=2)+'\n')
 print('YOSHINO REGISTERED BLOOM',mode,k,T,flush=True)
