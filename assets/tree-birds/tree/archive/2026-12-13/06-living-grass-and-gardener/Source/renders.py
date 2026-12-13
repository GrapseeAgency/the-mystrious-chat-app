"""Generate Cycles frames with the saved meshes, lights and materials. No graphics overlays."""
import bpy,sys,time
from pathlib import Path
s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
folder=Path(args[0]).resolve();folder.mkdir(exist_ok=True,parents=True)
s.render.engine='CYCLES';s.cycles.use_denoising=True;s.render.film_transparent=True;s.render.use_persistent_data=True
for job in args[1:]:
    label,f,samples,pct,name=job.split(':')
    c=next(o for o in s.objects if o.type=='CAMERA' and label in o.name)
    s.camera=c;s.frame_set(int(f));s.render.resolution_x=c['Frame W'];s.render.resolution_y=c['Frame H'];s.render.resolution_percentage=int(pct)
    s.cycles.samples=int(samples);s.render.filepath=str(folder/(name+'.png'))
    bpy.ops.render.render(write_still=True)
