"""Reopen First Branches. Render real animated geometry; no modifications are saved.
-- <output> <follow|profile|wide> <width> <height> <samples> <frame numbers or start:stop:step>
"""
from pathlib import Path
import bpy,sys,time
folder,kind,w,h,n,*times=sys.argv[sys.argv.index('--')+1:];dest=Path(folder).resolve();dest.mkdir(exist_ok=True,parents=True)
S=bpy.context.scene
S.camera=bpy.data.objects[{'follow':'Yoshino | growing leader','profile':'Profile | 390 × 844','wide':'Yoshino | whole specimen'}[kind]]
S.render.resolution_x=int(w);S.render.resolution_y=int(h);S.render.resolution_percentage=100;S.render.use_persistent_data=True
S.cycles.samples=int(n);S.cycles.use_denoising=True
if kind!='profile':
 S.cycles.max_bounces=2 if int(n)>=6 else 1;S.cycles.diffuse_bounces=1 if int(n)>=6 else 0;S.cycles.glossy_bounces=0
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
for f in [i for arg in times for i in (range(*map(int,arg.split(':'))) if ':'in arg else [int(arg)])]:
 path=dest/f'{kind}-{f:03d}.png'
 if path.exists():continue
 t=time.time();S.frame_set(f);S.render.filepath=str(path);bpy.ops.render.render(write_still=True)
 print('NATIVE',f,round(time.time()-t,2),flush=True)
