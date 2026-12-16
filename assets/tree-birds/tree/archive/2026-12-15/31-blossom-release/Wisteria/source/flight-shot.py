"""Render the same temporary original-flight optical path in native Blender."""
import bpy,sys,os,json
from pathlib import Path
from mathutils import Quaternion
D=bpy.data;s=bpy.context.scene
v=json.loads(Path(os.environ.get('LENS','flight-lens.json')).read_text());q=v['target']
params=sys.argv[sys.argv.index('--')+1:];out=Path(params[0]);out.mkdir(parents=True,exist_ok=True)
frames=[int(t)for t in params[1:]]if len(params)>1 else v['orders']
a=D.objects[q['attached']];z=D.objects[q['flying']]
p=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
keep={a,z,a.parent}
keep|={o for o in D.objects if o.type=='LIGHT' or o.name.startswith('Sweep ·')
  or o.name.endswith('-station construction tube') or o.name.startswith('Uke · 5 teeth over a 20-sector living cup')
  or o.name.startswith('Hirari · release relief')}
# Show nearby original flowers on the same living stem. The temporary
# close study is intentionally isolated from distant canopy, to make
# the same moving floret legible, not a substitute for the full vine.
for o in a.parent.children:
 if 'Floret' in o and abs(o['Floret']-a['Floret'])<=2:keep.add(o)
for o in list(keep):
 p=o.parent
 while p:
  keep.add(p);p=p.parent
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
g=D.cameras.new('91 · The same flower in the air');g.type='ORTHO';g.ortho_scale=v['optical_width'];g.clip_start=.005
c=D.objects.new(g.name,g);s.collection.objects.link(c);c.rotation_mode='QUATERNION';s.camera=c
s.render.resolution_percentage=100;s.render.resolution_x=v['width'];s.render.resolution_y=v['height']
s.render.use_stamp_filename=False;s.render.use_persistent_data=True
s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=True;s.cycles.samples=12;s.cycles.max_bounces=3
if hasattr(s.cycles,'denoising_quality'):s.cycles.denoising_quality='FAST'
prefix=s.name.split()[0]
for f in frames:
 name=out/('%s-Release-%04d.png'%(prefix,f))
 if name.exists():continue
 s.frame_set(f);x=v['shots'][str(f)]
 c.location=x['eye'];c.rotation_quaternion=Quaternion(x['rotation'])
 if f in (q['launch'],q['launch']+1):
  assert (not a.hide_render)==(f<=q['launch']) and (not z.hide_render)==(f>q['launch'])
 if prefix=='Hirari' and f==q['launch']+1:
  dep=bpy.context.evaluated_depsgraph_get();xyz=z.evaluated_get(dep).delta_location
  from mathutils import Vector
  assert (xyz-Vector(q['first_frame_additive_world_offset'])).length<.000002, 'The temporary view must keep the authored release drivers alive'
 s.render.filepath=str(name.resolve())
 bpy.ops.render.render(write_still=True)
