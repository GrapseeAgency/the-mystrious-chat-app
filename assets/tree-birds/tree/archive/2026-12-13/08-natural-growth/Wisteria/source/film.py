"""Render actual keyed geometry with the actual sun and Cycles shadows, not screen-space motion or a relit approximation."""
import bpy,os,sys,time
from pathlib import Path
D=bpy.data;s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.mkdir(exist_ok=True)
archive=next(k for k in D.collections if k.name.startswith('90  /'));assert archive.hide_render
D.batch_remove(ids=list(archive.all_objects));D.orphans_purge(do_recursive=True)
# In a disposable pre-flower render pass, avoid loading permanently dormant families.
if max(int(v.split(':')[1]) for v in args[1:])<530:
 plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
 dormant=[o for k in plant.children if k.name[:2] in ['04','05','06','11'] for o in k.all_objects]
 for o in dormant:
  fc=o.animation_data.action.fcurves.find('hide_render') if o.animation_data and o.animation_data.action else None
  assert not fc or all(p.co.y>.5 for p in fc.keyframe_points if p.co.x<530),o.name
 D.batch_remove(ids=dormant);D.orphans_purge(do_recursive=True)
s.camera=next(o for o in s.objects if o.name.startswith('25 ·'))
s.render.resolution_percentage=100;s.render.resolution_x=360;s.render.resolution_y=640
s.cycles.samples=3;s.cycles.use_denoising=True
if hasattr(s.cycles,'denoising_quality'):s.cycles.denoising_quality='FAST'
s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.use_adaptive_sampling=False;s.render.use_persistent_data=True
s.render.image_settings.color_mode='RGB';s.render.filepath=str(out.resolve())+'/Wisteria-'
for spec in args[1:]:
 a,b,c=map(int,spec.split(':'));s.frame_start=a;s.frame_end=b;s.frame_step=c;bpy.ops.render.render(animation=True)
