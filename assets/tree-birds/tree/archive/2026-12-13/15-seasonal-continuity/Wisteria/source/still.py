"""Off-line proofs from the reopened master. All edits are transient."""
import bpy,sys,os,hashlib,math
from math import radians,pi,cos,sin
from pathlib import Path
from mathutils import Vector as V
s=bpy.context.scene;D=bpy.data
s.render.use_stamp_filename=False  # No local working path in published render metadata.
s.cycles.use_auto_tile=True;s.cycles.tile_size=512
s.render.resolution_percentage=100;s.cycles.use_denoising=True;s.render.use_persistent_data=True
s.cycles.use_adaptive_sampling=False;s.cycles.filter_width=1.13
args=sys.argv[sys.argv.index('--')+1:]
if os.environ.get('COMPACT')=='1':
 assert all(int(spec.split(':')[1])==726 for spec in args)
 exec((Path(__file__).parent/'compact.py').read_text())
else:
 archive=next(k for k in D.collections if k.name.startswith('90  /'));assert archive.hide_render
 dormant=list(archive.all_objects)
 if all(v.split(':')[1].isdigit() for v in args) and max(int(v.split(':')[1]) for v in args)<530:
  plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
  for k in plant.children:
   if k.name[:2] in ['04','05','06','11']:
    for o in k.all_objects:
     fc=o.animation_data.action.fcurves.find('hide_render') if o.animation_data and o.animation_data.action else None
     assert not fc or all(p.co.y>.5 for p in fc.keyframe_points if p.co.x<530),o.name
     dormant.append(o)
 D.batch_remove(ids=dormant);D.orphans_purge(do_recursive=True)
floor=next(o for o in s.objects if o.name.startswith('Sweep ·'))
if s.name.startswith('Nebari'):
 # Do not save or move the earlier plant. Match the new lens in memory only.
 stage=next(k for k in D.collections if k.name.startswith('02  /  Photography'))
 def new(n,col,dat):
  o=D.objects.new(n,dat);col.objects.link(o);return o
 exec((Path(__file__).parent/'lenses.py').read_text().split("lens(56,")[0])
for spec in args:
 view,f,samples,pct,tag=spec.split(':');c=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(view+' ·'))
 if f in ('before','after'):f=int(c['Cast frame']) + (0 if f=='before' else 3)
 s.frame_set(int(f));s.camera=c;s.render.resolution_x=c['Width'];s.render.resolution_y=c['Height'];s.render.resolution_percentage=int(pct);s.cycles.samples=int(samples)
 floor.location.z=.018
 s.render.filepath=str(Path(tag+'.png').resolve())
 if tag.endswith("Profile"):s.cycles.filter_width=.83;exec((Path(__file__).parent/'context.py').read_text())
 bpy.ops.render.render(write_still=True)
