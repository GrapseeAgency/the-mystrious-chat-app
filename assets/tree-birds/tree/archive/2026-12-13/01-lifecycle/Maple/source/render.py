"""Render genuine frames from the saved file. No image composition or edits."""
import bpy,sys,json
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]).resolve();out.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene;s.render.resolution_x=int(a[1]);s.render.resolution_y=round(int(a[1])*1180/1520)
s.cycles.samples=int(a[2]);s.cycles.use_denoising=True  # official blender.org Blender 4.3.2 ships CPU OpenImageDenoise
for token in a[3:]:
    frame=int(token);s.frame_set(frame)
    s.render.filepath=str(out/f'Maple-{frame:03d}.png')
    bpy.ops.render.render(write_still=True)
