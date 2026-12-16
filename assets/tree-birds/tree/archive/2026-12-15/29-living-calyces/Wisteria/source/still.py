"""Off-line proofs from the reopened master. All edits are transient."""
import bpy,sys,os,hashlib,math
from math import radians,pi,cos,sin
from pathlib import Path
from mathutils import Vector as V
s=bpy.context.scene;D=bpy.data
s.render.use_stamp_filename=False  # No local working path in published render metadata.
s.cycles.use_auto_tile=True;s.cycles.tile_size=2048
s.render.resolution_percentage=100;s.cycles.use_denoising=True;s.render.use_persistent_data=False
s.cycles.use_adaptive_sampling=False;s.cycles.filter_width=1.13
args=sys.argv[sys.argv.index('--')+1:]
# Keep the original control and first-pass macro tile schedule on paired optics.
# For whole-plant and profile views a single tile avoids repeated BVH transfer.
if any(v.split(':')[-1].split('-')[-1]in ('Velour','Before','Curl','Dry','Seam','Slender','Older','Gold','Down','Wood','Flowers')for v in args):
    s.cycles.tile_size=512
else:
    s.cycles.max_bounces=3
    if hasattr(s.cycles,'denoising_quality'):s.cycles.denoising_quality='FAST'
# The older master does not have the new camera. Append only that
# camera to the unsaved comparison pass. No other object is added.
if os.environ.get('MATCH')=='1':
    source=Path(os.environ['TARGET']).resolve()
    assert s.name.startswith('Sprig') and source!=Path(D.filepath).resolve()
    required={spec.split(':')[0]for spec in args if int(spec.split(':')[0])>=76}
    with D.libraries.load(str(source),link=False)as (incoming,selected):
        selected.objects=[a for a in incoming.objects if any(a.startswith(v+' ·')for v in required)]
    assert len(selected.objects)==len(required)
    for camera in selected.objects:
        assert camera.type=='CAMERA' and not camera.parent and not camera.constraints
        s.collection.objects.link(camera)
    assert not len(D.libraries)
# Reuse the transient stem graph in lower-memory, pre-flowering stills only.
if all(k.split(':')[1].isdigit() for k in args) and max(int(k.split(':')[1]) for k in args)<640:
 s.render.use_persistent_data=True
if os.environ.get('UKE_PROFILE_LOD')=='1':
    exec((Path(__file__).parent/'profile-lod.py').read_text())
if os.environ.get('COMPACT')=='1':
 assert all(int(spec.split(':')[1])==726 for spec in args)
 exec((Path(__file__).parent/'compact.py').read_text())
else:
 archive=next(k for k in D.collections if k.name.startswith('90  /'));assert archive.hide_render
 dormant=list(archive.all_objects)
 if all(v.split(':')[1].isdigit() for v in args) and max(int(v.split(':')[1]) for v in args)<530:
  dormant.extend([o for o in s.objects if 'Grain · mother' in o or 'Grain · husk' in o])
  plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
  for k in plant.children:
   if k.name[:2] in ['04','05','06','11']:
    for o in k.all_objects:
     fc=o.animation_data.action.fcurves.find('hide_render') if o.animation_data and o.animation_data.action else None
     assert not fc or all(p.co.y>.5 for p in fc.keyframe_points if p.co.x<530),o.name
     dormant.append(o)
 if min(int(k.split(':')[1])for k in args)>=808:
  # By this point all decorative flowers have dropped. Leave any
  # potentially visible member intact. The same raw cuts are kept in controls.
  plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
  for k in plant.children:
   if k.name[:2] in ('04','05','11','21'):
    for o in k.all_objects:
      fc=o.animation_data.action.fcurves.find('hide_render') if o.animation_data and o.animation_data.action else None
      if fc and all(fc.evaluate(float(spec.split(':')[1]))>.5 for spec in args):dormant.append(o)
 if os.environ.get('UKE_PADDED_STILL')=='1':
  lens,f0,n0,_,_=args[0].split(':')
  assert len(args)==1
  c=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(lens+' ·'))
  s.render.resolution_x=c['Width'];s.render.resolution_y=c['Height']
  exec((Path(__file__).parent/'macro-cull.py').read_text(),globals())
  plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
  dormant=set(dormant)|macro_cull(s,plant,[(int(lens),int(f0),int(f0),1,int(n0))])
 D.batch_remove(ids=dormant);D.orphans_purge(do_recursive=True)
floor=next(o for o in s.objects if o.name.startswith('Sweep ·'))
profile_installed=False
for spec in args:
 view,f,samples,pct,tag=spec.split(':')
 if os.environ.get('GRAIN_RESUME')=='1' and Path(tag+'.png').exists():continue
 c=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(view+' ·'))
 if f in ('before','after'):f=int(c['Cast frame']) + (0 if f=='before' else 3)
 s.frame_set(int(f));s.camera=c;s.render.resolution_x=c['Width'];s.render.resolution_y=c['Height'];s.render.resolution_percentage=int(pct);s.cycles.samples=int(samples)
 floor.location.z=.018
 if os.environ.get('GRAIN_QUICK'):
    s.render.resolution_percentage=100;s.render.resolution_x=320;s.render.resolution_y=294
    s.cycles.samples=2;s.cycles.max_bounces=2
    if hasattr(s.cycles,'denoising_quality'):s.cycles.denoising_quality='FAST'
 s.render.filepath=str(Path(tag+'.png').resolve())
 if tag.endswith("Profile"):
    s.cycles.filter_width=.83
    if not profile_installed:
        exec((Path(__file__).parent/'context.py').read_text())
        profile_installed=True
 bpy.ops.render.render(write_still=True)
