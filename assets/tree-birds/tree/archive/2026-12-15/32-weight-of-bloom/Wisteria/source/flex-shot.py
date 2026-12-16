"""Paired clip of the same connected hanging flower axis, never saved as a scene edit."""
import bpy,sys,os,json,math
from pathlib import Path
from mathutils import Quaternion
D=bpy.data;s=bpy.context.scene
j=json.loads(Path(os.environ['LENS']).read_text());case=j['case']
a=D.objects[case['axis']]
select=[o for o in a.children if 'Floret'in o]
keeps=set(select)|{a}
keeps|={o for o in D.objects if o.type=='LIGHT' or o.name.startswith(('Sweep ·','Yuragi · raceme load','Uke · 5 teeth over a 20-sector living cup'))
 or o.name.endswith('-station construction tube')}
if 'Musubi · wood seat'in a:keeps.add(D.objects[a['Musubi · wood seat']])
for o in list(keeps):
 p=o.parent
 while p:keeps.add(p);p=p.parent
D.batch_remove(ids=[o for o in D.objects if o not in keeps]);D.orphans_purge(do_recursive=True)
cam=D.cameras.new('Original raceme / static comparison path');cam.type='ORTHO';cam.ortho_scale=j['lens']['ortho_vertical'];cam.clip_start=.003
c=D.objects.new(cam.name,cam);s.collection.objects.link(c);c.rotation_mode='QUATERNION';s.camera=c
c.rotation_quaternion=Quaternion(j['lens']['quaternion']);c.location=j['lens']['position']
s.render.resolution_percentage=100;s.render.resolution_x=j['width'];s.render.resolution_y=j['height']
s.render.use_stamp_filename=False;s.render.use_persistent_data=True
s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False;s.cycles.samples=12;s.cycles.max_bounces=3
if hasattr(s.cycles,'denoising_quality'):s.cycles.denoising_quality='FAST'
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]);out.mkdir(parents=True,exist_ok=True)
frames=[int(f)for f in args[1:]]if len(args)>1 else case['frames']
tag=s.name.split()[0]
for f in frames:
 s.frame_set(f);assert not a.hide_render
 if tag=='Yuragi':
  k=a.data.shape_keys
  value=k.key_blocks['Yuragi | delayed flex below the collar'].value
  assert abs(value-float(case['expected_weights'][str(f)]))<.000002,(value,f,case)
 s.render.filepath=str((out/('%s-Flex-%04d.png'%(tag,f))).resolve());bpy.ops.render.render(write_still=True)
