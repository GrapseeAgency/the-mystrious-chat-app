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
 if out=='FixedSummer':
  # This is the last photograph of this process. The ordinary Amber lens
  # follows the raised scar by the added thickness of the active leaf base; the matched plate must instead use
  # the exact position read in Velvet. No change to the saved scene.
  from mathutils import Matrix
  import json
  prior=json.loads((d.parent/'baseline'/'views.json').read_text())['NewLeaf']
  obj=s.camera
  assert obj.parent==None and obj.name==prior['name']
  dg=bpy.context.evaluated_depsgraph_get()
  tracked=obj.evaluated_get(dg).matrix_world.copy()
  target=Matrix(prior['matrix'])
  shift=(target.translation-tracked.translation).length*1000.
  assert shift<.8
  for constraint in list(obj.constraints):obj.constraints.remove(constraint)
  obj.animation_data_clear()
  obj.location=target.translation
  bpy.context.view_layer.update()
 if out in ('NewLeaf','FixedSummer','Twig','Blade','Fork14'):
  import json
  camobj=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
  a=dict(name=camobj.name,lens=camobj.data.lens,stop=camobj.data.dof.aperture_fstop,focus=camobj.data.dof.focus_distance,matrix=[list(k)for k in camobj.matrix_world],width=int(x),samples=int(args[1]),frame=fr)
  if out=='FixedSummer':
   a['native_tracking_offset_mm']=shift
   a['prior_position_in_memory_only']=True
   assert max(abs(x-y)for p,q in zip(a['matrix'],prior['matrix'])for x,y in zip(p,q))<.00001
  dest=d.parent/'optics';dest.mkdir(exist_ok=True);(dest/(out+'.json')).write_text(json.dumps(a,indent=2,ensure_ascii=False)+'\n')
 bpy.ops.render.render(scene=s.name,write_still=True)
 print('FRAME',out,round(time.time()-begin,2),'RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
for spec in args[2:]:shot(*spec.split(':'))




