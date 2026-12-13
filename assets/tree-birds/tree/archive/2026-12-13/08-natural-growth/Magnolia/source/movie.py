"""Native growth study: W H are fixed; the travelling Years camera is already in the file."""
from pathlib import Path
import bpy,sys,os
D=Path(sys.argv[sys.argv.index('--')+1]).resolve()
D.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
s.camera=next(o for o in s.objects if o.name.startswith('Years •'))
s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=256
s.render.resolution_x=s.render.resolution_y=384;s.render.resolution_percentage=100
s.render.use_persistent_data=True;s.cycles.samples=3;s.cycles.use_denoising=True
s.cycles.denoising_prefilter='FAST'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
# Two views per annual interval, then the same camera at fixed distance.
frames=list(range(1,232,5))
frames.extend([287,317,331,338,344,353,360,378,399,414,455,471,477,482,485,492,501,506,512,517,522,530,536,542,551,596])
(D/'frames.txt').write_text(' '.join(map(str,frames)))
for f in frames:
 target=D/('%03d.png'%f)
 if target.is_file():continue
 s.frame_set(f);s.render.filepath=str(target)
 bpy.ops.render.render(scene=s.name,write_still=True)
