"""Native Cycles frame output for the master. Usage: see README.md."""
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
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('Jade • blade from' if cam=='Jade' else cam))
 fr=float(f);s.frame_set(int(fr),subframe=fr-int(fr));s.render.filepath=str((d/(out+'.png')).resolve())
 if group=='04' and cam=='Seedbed' and fr>=9617:
  bpy.context.view_layer.update()
  s.frame_set(int(fr),subframe=fr-int(fr))
  runpy.run_path(str(Path(__file__).with_name('seating.py')))['fit'](s)
 if cam=='Embers' or cam=='Pearl' and fr>=524:lenses['fruit'](s,fr)
 if out in ('Back','Under','Loupe','AutumnUnder','Network','Bower','Ripple','Yoke','Jade','Bridle') and d.name=='renders':
  import json
  camobj=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
  a=dict(name=camobj.name,sensor_mm=camobj.data.sensor_width,dof=camobj.data.dof.use_dof,lens=camobj.data.lens,stop=camobj.data.dof.aperture_fstop,focus=camobj.data.dof.focus_distance,matrix=[list(k)for k in camobj.matrix_world],width=int(x),samples=int(args[1]),frame=fr)
  dest=d.parent/'optics';dest.mkdir(exist_ok=True);(dest/(out+'.json')).write_text(json.dumps(a,indent=2,ensure_ascii=False)+'\n')
 bpy.ops.render.render(scene=s.name,write_still=True)
 print('FRAME',out,round(time.time()-begin,2),'RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
for spec in args[2:]:shot(*spec.split(':'))






