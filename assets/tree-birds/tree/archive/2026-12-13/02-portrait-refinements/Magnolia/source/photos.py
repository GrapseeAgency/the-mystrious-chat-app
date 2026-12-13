import bpy,sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];D=Path(args[0]).resolve();D.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene;s.cycles.samples=int(args[1]);s.render.use_persistent_data=True;s.render.resolution_percentage=int(args[2])
for spec in args[3:]:
    frame,w=map(int,spec.split(':'));camera=next(c for c in s.objects if c.type=='CAMERA' and c.get('profile width')==w);s.camera=camera
    s.frame_set(frame);s.render.resolution_x=w;s.render.resolution_y=camera['profile height']
    s.render.filepath=str(D/f'{frame:03}-{w}.png');bpy.ops.render.render(write_still=True)
