"""Usage Blender 4.3.2 -b Magnolia-Rings.blend -P render.py -- output-dir spp scene:cameraNamePrefix:frame:width:height:output-basename [...]"""
import bpy,sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];D=Path(args[0]).resolve();D.mkdir(exist_ok=True,parents=True)
for spec in args[2:]:
 id_,name,k,w,h,out=spec.split(':')
 s=next(a for a in bpy.data.scenes if a.name.startswith(id_))
 bpy.context.window.scene=s
 s.cycles.samples=int(args[1]);s.cycles.use_denoising=True;s.render.use_persistent_data=True
 s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=256
 s.cycles.use_auto_tile=True;s.cycles.tile_size=384
 if id_=="04":
  s.cycles.use_denoising=True;s.render.use_persistent_data=False;s.cycles.use_auto_tile=True;s.cycles.tile_size=512
 s.camera=next(c for c in s.objects if c.type=='CAMERA' and c.name.startswith(name))
 s.frame_set(int(k));s.render.resolution_x=int(w);s.render.resolution_y=int(h);s.render.resolution_percentage=100
 s.render.filepath=str(D/(out+'.png'));bpy.ops.render.render(scene=s.name,write_still=True)
