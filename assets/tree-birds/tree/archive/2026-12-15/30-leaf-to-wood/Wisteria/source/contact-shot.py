"""Same transient macro lens and visible original tissues on both masters."""
import bpy,os,sys,json,math
from pathlib import Path
from mathutils import Matrix,Quaternion
D=bpy.data;s=bpy.context.scene
q=json.loads(Path(os.environ.get('LENS','detail-lens.json')).read_text())
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.mkdir(exist_ok=True,parents=True);frames=[int(f)for f in args[1:]]
assert frames and s.name.startswith(('Uke •','Sawa •'))
leaf=D.objects[q['leaf']];wood=D.objects[q['wood']]
keep={leaf,wood}|{D.objects[n] for n in q.get('nearby_wood',[])}
keep|={o for o in s.objects if o.type=='LIGHT' or o.name.startswith('Sweep ·') or o.name.startswith('Sawa · living contact')}
for o in list(keep):
 p=o.parent
 while p:
  keep.add(p);p=p.parent
 for c in o.constraints:
  t=getattr(c,'target',None)
  if t:keep.add(t)
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
cd=D.cameras.new('90 · A leaf beside its older cane');cd.type='ORTHO';cd.ortho_scale=q['ortho_width'];cd.clip_start=.005;cd.clip_end=30.
c=D.objects.new(cd.name,cd);s.collection.objects.link(c);c.location=q['eye'];c.rotation_mode='QUATERNION';c.rotation_quaternion=Quaternion(q['quaternion'])
s.camera=c
s.render.resolution_percentage=100;s.render.resolution_x=680;s.render.resolution_y=560
s.render.use_stamp_filename=False;s.render.use_persistent_data=True
s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=True;s.cycles.samples=20;s.cycles.max_bounces=3
prefix=s.name.split(' ')[0]
for f in frames:
 record=out/('%s-Brush-%04d.png'%(prefix,f))
 if record.exists():continue
 s.frame_set(f)
 assert not leaf.hide_render and not wood.hide_render,(f,leaf.name,wood.name)
 s.render.filepath=str(record.resolve())
 bpy.ops.render.render(write_still=True)
