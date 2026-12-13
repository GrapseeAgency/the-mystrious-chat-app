"""Time-compressed preview: every output frame is a new native Cycles render."""
from pathlib import Path
import bpy,sys,time
root=Path(sys.argv[sys.argv.index('--')+1]).resolve()
root.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
s.camera=bpy.data.objects['Follow the young crown']
s.render.resolution_x=280;s.render.resolution_y=584;s.render.resolution_percentage=100
s.render.use_persistent_data=True;s.cycles.samples=3;s.cycles.use_denoising=True
s.cycles.max_bounces=1;s.cycles.diffuse_bounces=0;s.cycles.glossy_bounces=0
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
frames=list(range(1,761,3))
for i,f in enumerate(frames):
 out=root/f'{i:04d}.png'
 if out.exists():continue
 s.frame_set(f);s.render.filepath=str(out)
 t=time.time();bpy.ops.render.render(write_still=True)
 print('RENDERED',i,f,round(time.time()-t,3),flush=True)
