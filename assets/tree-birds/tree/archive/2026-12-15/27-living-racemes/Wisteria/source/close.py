"""Direct Cycles time-lapse. Native lighting, DOF and all render modifiers."""
import bpy,os,sys
from pathlib import Path
D=bpy.data;s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.mkdir(exist_ok=True,parents=True)
archive=next(k for k in D.collections if k.name.startswith('90  /'));assert archive.hide_render
# Study the original branch, wood, hanging flowers and release at native
# animation times. The first batch needs no dormant flowering objects.
dormant=list(archive.all_objects)
if max(int(k.split(':')[2])for k in args[1:])<530:
 dormant.extend([o for o in s.objects if 'Grain · mother' in o or 'Grain · husk' in o])
 plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
 for k in plant.children:
  if k.name[:2] in ['04','05','06','11']:
   for o in k.all_objects:
    fc=o.animation_data.action.fcurves.find('hide_render') if o.animation_data and o.animation_data.action else None
    assert not fc or all(p.co.y>.5 for p in fc.keyframe_points if p.co.x<530),o.name
    dormant.append(o)
if min(int(k.split(':')[1])for k in args[1:])>=808:
 slots=[float(f)for spec in args[1:]for x,y,z in [map(int,spec.split(':')[1:4])]for f in range(x,y+1,z)]
 plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
 for k in plant.children:
  if k.name[:2] in ('04','05','11','21'):
   for o in k.all_objects:
    fc=o.animation_data.action.fcurves.find('hide_render') if o.animation_data and o.animation_data.action else None
    if fc and all(fc.evaluate(f)>.5 for f in slots):dormant.append(o)
D.batch_remove(ids=dormant);D.orphans_purge(do_recursive=True)
s.render.use_stamp_filename=False
s.render.resolution_percentage=100;s.render.resolution_x=512;s.render.resolution_y=442
s.cycles.use_denoising=True;s.render.use_overwrite=False
if hasattr(s.cycles,'denoising_quality'):s.cycles.denoising_quality='FAST'
s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.use_adaptive_sampling=False;s.render.use_persistent_data=all(int(shot.split(':')[2])<650 for shot in args[1:])
s.render.image_settings.color_mode='RGB';s.cycles.filter_width=1.071;s.render.filepath=str(out.resolve())+'/Musubi-'
floor=next(o for o in s.objects if o.name.startswith('Sweep ·'))
for spec in args[1:]:
 lens,a,b,c,samples=map(int,spec.split(':'))
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(str(lens)+' ·'))
 floor.location.z=.018
 s.cycles.samples=samples;s.frame_start=a;s.frame_end=b;s.frame_step=c
 bpy.ops.render.render(animation=True)
