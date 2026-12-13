"""Render only native time samples. Encode using the command in README.md."""
import bpy,sys,time
from pathlib import Path
S=bpy.context.scene
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.mkdir(exist_ok=True,parents=True)
S.camera=bpy.data.objects['Yoshino | growing leader']
S.render.resolution_x=380;S.render.resolution_y=456;S.render.resolution_percentage=100;S.render.use_persistent_data=True
S.cycles.samples=4;S.cycles.use_denoising=True;S.cycles.max_bounces=1;S.cycles.diffuse_bounces=0;S.cycles.glossy_bounces=0
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
for i,fr in enumerate(range(1,761,3)):
 p=out/f'{i:04d}.png'
 if p.exists():continue
 t=time.time()
 S.frame_set(fr);S.render.filepath=str(p);bpy.ops.render.render(write_still=True)
 print('NATIVE',i,fr,round(time.time()-t,2),flush=True)
