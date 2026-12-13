"""Reopen the saved file and make native Cycles photographs."""
import bpy,sys,json,collections
from pathlib import Path
s=bpy.context.scene;p=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
if len(args)<4:raise ValueError('OUTPUT SIZE SAMPLES FRAME[:CAMERA-PREFIX] [...]')
dest=Path(args[0]).resolve();dest.mkdir(parents=True,exist_ok=True)
s.render.resolution_x=s.render.resolution_y=int(args[1]);s.cycles.samples=int(args[2]);s.render.resolution_percentage=100
if "--oidn" in args: s.cycles.use_denoising=True;s.cycles.denoiser="OPENIMAGEDENOISE";args.remove("--oidn")
for spec in args[3:]:
    frame,_,camera=spec.partition(':');camera=camera or 'Portrait'
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(camera));s.frame_set(int(frame))
    deps=bpy.context.evaluated_depsgraph_get();n=collections.Counter()
    for i in deps.object_instances:
        if i.is_instance:n[i.object.name.split()[0]]+=1
    print('CHECK',spec,dict(n),s.camera.name,flush=True)
    s.render.filepath=str(dest/(frame.zfill(3)+'-'+camera+'.png'));bpy.ops.render.render(write_still=True)
