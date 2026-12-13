"""Generate raw, uncropped full-profile proofs from the saved timeline. Uses native camera and film settings."""
import bpy,sys
from pathlib import Path
dst=Path(bpy.data.filepath).parent/'Portraits';dst.mkdir(exist_ok=True)
s=bpy.context.scene
s.camera=bpy.data.objects['Yoshino • full profile'];s.render.use_persistent_data=True
s.cycles.use_denoising=True;s.cycles.samples=9;s.render.resolution_percentage=100
jobs=[(440,360,640),(440,390,844),(440,430,932),(514,390,844),(580,390,844),(625,390,844),(681,390,844),(111,390,844)]
for frame,x,y in jobs:
 out=dst/f'{frame:03d}-{x}x{y}.png'
 s.render.resolution_x=x;s.render.resolution_y=y;s.frame_set(frame)
 s.render.filepath=str(out)
 bpy.ops.render.render(write_still=True)
