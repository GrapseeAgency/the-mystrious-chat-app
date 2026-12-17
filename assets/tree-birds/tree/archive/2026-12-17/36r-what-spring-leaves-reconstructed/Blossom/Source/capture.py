"""Registered native review stills. Does not save the source scene."""
import bpy,sys,hashlib,json
from pathlib import Path
from mathutils import Vector
D=bpy.data;S=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:];dest=Path(args[0]);mode=args[1]
dest.mkdir(parents=True,exist_ok=True)
source=Path(D.filepath)
with source.open('rb')as f:checksum=hashlib.file_digest(f,'sha256').hexdigest()
CAM={'ground':'Yoshino | under the autumn crown','detail':'Yoshino | settling on grass',
     'wide':'Yoshino | at the garden wall','phone':'Profile | 390 × 844',
     'shoot':'Yoshino | from a single bud'}
S.render.engine='CYCLES';S.cycles.use_denoising=True
S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=0
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.threads_mode='FIXED';S.render.threads=4;S.render.use_persistent_data=True
S.render.resolution_percentage=100
report=[]
extras=args[2:]
if any(p.startswith('patch@')for p in extras):
    lens=D.cameras.new('Temporary original settled-petal study')
    patch=D.objects.new('Temporary original settled-petal study',lens)
    S.collection.objects.link(patch)
    lens.lens=65;lens.clip_start=.004;lens.clip_end=50;lens.dof.use_dof=False
for p in extras:
 k,q=p.split('@');t=float(q);S.frame_set(int(t),subframe=t-int(t))
 if k=='patch':
  assert t in (1447.,1688.)
  C=Vector((.3933374285697937,1.0335798263549805,.036124177277088165));ap=Vector((.35,-.46,.817)).normalized()
  patch.location=C+ap*.29
  patch.rotation_euler=(-ap).to_track_quat('-Z','Y').to_euler();S.camera=patch
 else:S.camera=D.objects[CAM[k]]
 bpy.context.view_layer.update()
 x,y,s=(390,844,6)if k=='phone'else ((410,488,6)if k=='wide'else (500,376,7))
 S.render.resolution_x=x;S.render.resolution_y=y;S.cycles.samples=s
 ca=S.camera.evaluated_get(bpy.context.evaluated_depsgraph_get());d=ca.data
 f=dest/f'{k}-{t:07.2f}.png';S.render.filepath=str(f.resolve())
 assert 'FINISHED'in bpy.ops.render.render(write_still=True)
 report.append(dict(frame=t,shot=k,filename=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),width=x,height=y,samples=s,
    matrix=[list(a)for a in ca.matrix_world],optics=[d.lens,d.sensor_width,d.sensor_height,d.shift_x,d.shift_y,
     d.dof.use_dof,d.dof.focus_distance,d.dof.aperture_fstop]))
 (dest/f'{mode}-{extras[0].replace("@","-")}.json').write_text(json.dumps(dict(initial_body_sha256=checksum,mode=mode,frames=report),indent=2)+'\n')
 print('SMALL NATIVE PETAL PROOF',mode,t,k,flush=True)
