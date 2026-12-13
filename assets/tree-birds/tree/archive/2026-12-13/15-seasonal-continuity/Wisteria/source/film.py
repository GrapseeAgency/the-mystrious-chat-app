"""Direct Cycles time-lapse. Native lighting, DOF and all render modifiers."""
import bpy,os,sys
from pathlib import Path
D=bpy.data;s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.mkdir(exist_ok=True,parents=True)
archive=next(k for k in D.collections if k.name.startswith('90  /'));assert archive.hide_render
# Close lens only: preserve all moving leaves, including every cast leaf.
# The high pendant floral and pod collections are out of the field here.
assert all(int(k.split(':')[0])==55 for k in args[1:])
dormant=list(archive.all_objects);plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
for k in plant.children:
 if k.name[:2] in ['04','05','06','11']:dormant.extend(k.all_objects)
D.batch_remove(ids=dormant);D.orphans_purge(do_recursive=True)
s.render.use_stamp_filename=False
s.render.resolution_percentage=100;s.render.resolution_x=608;s.render.resolution_y=448
s.cycles.use_denoising=True;s.render.use_overwrite=False
if hasattr(s.cycles,'denoising_quality'):s.cycles.denoising_quality='FAST'
s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.use_adaptive_sampling=False;s.render.use_persistent_data=True
s.render.image_settings.color_mode='RGB';s.cycles.filter_width=1.071;s.render.filepath=str(out.resolve())+'/Hikari-'
floor=next(o for o in s.objects if o.name.startswith('Sweep ·'))
for spec in args[1:]:
 lens,a,b,c,samples=map(int,spec.split(':'))
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(str(lens)+' ·'))
 floor.location.z=.018
 s.cycles.samples=samples;s.frame_start=a;s.frame_end=b;s.frame_step=c
 bpy.ops.render.render(animation=True)
