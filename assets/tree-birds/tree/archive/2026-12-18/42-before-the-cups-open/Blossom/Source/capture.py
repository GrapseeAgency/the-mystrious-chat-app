"""Capture four fixed native camera comparisons; no temporary camera or preview is saved into the artwork."""
import bpy,sys,json,hashlib,os
from pathlib import Path
D=bpy.data;S=bpy.context.scene
a=sys.argv[sys.argv.index('--')+1:];mode=a[0];dest=Path(a[1]);dest.mkdir(parents=True,exist_ok=False)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
fsha=sha(Path(D.filepath))
if mode=='trial':
 import sys
 sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
 from aperture import author
 author()
cases={'young':('Yoshino | whole specimen',607,430,550,9),
       'orchard':('Yoshino | at the garden wall',1356,480,600,9),
       'orchardpeak':('Yoshino | at the garden wall',1374,480,600,8),
       'cluster':('Yoshino | one corymb',1595,480,390,9),
       'flower':('Yoshino | ivory and rose',1595,500,400,9),
       'return':('Profile | 390 × 844',1598,390,844,8)}
S.render.engine='CYCLES';S.cycles.use_denoising=True;S.cycles.max_bounces=2
S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=0
threads=int(os.environ.get('NATIVE_CAPTURE_THREADS','4'));assert threads in (1,2,4)
S.render.use_persistent_data=False;S.render.threads_mode='FIXED';S.render.threads=threads
S.render.use_simplify=True;S.render.simplify_subdivision_render=0
S.render.resolution_percentage=100;S.render.use_stamp=False
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
rows=[]
for name in a[2:]:
 camera,f,x,y,p=cases[name];S.frame_set(f);S.camera=D.objects[camera]
 S.render.resolution_x=x;S.render.resolution_y=y;S.cycles.samples=p;bpy.context.view_layer.update()
 O=S.camera.evaluated_get(bpy.context.evaluated_depsgraph_get());C=O.data
 file=dest/f'{name}-{f:04d}.png'
 S.render.filepath=str(file.resolve())
 assert 'FINISHED'in bpy.ops.render.render(write_still=True)
 rows.append(dict(stage=name,frame=f,name=file.name,body_sha256=fsha,sha256=sha(file),camera=camera,canvas=[x,y],samples=p,
    render_threads=threads,subdivision_preview_cap=0,world=[list(r)for r in O.matrix_world],optics=[C.type,C.lens,C.sensor_width,C.sensor_height,C.shift_x,C.shift_y,C.clip_start,C.clip_end,
      C.dof.use_dof,C.dof.focus_distance,C.dof.aperture_fstop]))
 print('LAST DRIFT OPTICS',mode,name,f,flush=True)
(dest/'Optics.json').write_text(json.dumps(dict(mode=mode,rows=rows),ensure_ascii=False,indent=2)+'\n')
