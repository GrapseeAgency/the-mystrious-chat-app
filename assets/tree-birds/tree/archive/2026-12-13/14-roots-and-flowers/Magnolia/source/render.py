"""Native Cycles frame output for the master. Usage: see REPRODUCE.md."""
import bpy,sys,resource,time
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];d=Path(args[0]).resolve();d.mkdir(parents=True,exist_ok=True)
import runpy
lenses=runpy.run_path(str(Path(__file__).resolve().with_name('lenses.py')))
if any(':Trace ' in a for a in args[2:]):
 lenses['inspect'](bpy.context.scene,moving=False)
begin=time.time()
def shot(group,cam,f,x,y,out):
 s=next(q for q in bpy.data.scenes if q.name.startswith(group))
 if bpy.context.window.scene!=s:bpy.context.window.scene=s
 s.render.resolution_percentage=100;s.render.resolution_x=int(x);s.render.resolution_y=int(y)
 s.cycles.samples=int(args[1]);s.cycles.use_denoising=True;s.cycles.denoising_prefilter='FAST' if int(args[1])<6 else 'ACCURATE'
 s.render.use_persistent_data=group=='01';s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=256
 s.cycles.use_auto_tile=False
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA' if group=='04' else 'RGB'
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(cam))
 fr=float(f);s.frame_set(int(fr),subframe=fr-int(fr));s.render.filepath=str((d/(out+'.png')).resolve())
 if cam=='Embers' or cam=='Pearl' and fr>=524:lenses['fruit'](s,fr)
 bpy.ops.render.render(scene=s.name,write_still=True)
 print('FRAME',out,round(time.time()-begin,2),'RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
for spec in args[2:]:shot(*spec.split(':'))



