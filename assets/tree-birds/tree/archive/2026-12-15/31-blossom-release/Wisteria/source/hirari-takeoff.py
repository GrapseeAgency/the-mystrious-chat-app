"""Continue the held floret's measured drift into its existing free track."""
import bpy,hashlib,json,os
from pathlib import Path
D=bpy.data;s=bpy.context.scene
PRE='0073adb300135603a6650c880cd1eae89317bc802410f1e38221ac01169a21ed'
with Path(D.filepath).open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PRE
assert s.name.startswith('Sawa •')
plan=json.loads(Path(os.environ.get('PLAN','takeoff-plan.json')).read_text());assert plan['parent_sha256']==PRE
dest=Path(os.environ['TARGET']);assert not dest.exists()
group=D.collections.new('09  /  Hirari · departure momentum')
s.collection.children.link(group);group.hide_render=True
roles=[]
for i,q in enumerate(plan['selected_releases']):
 o=D.objects[q['flying']];a=D.objects[q['attached']]
 assert o.parent is None and o.data==a.data and tuple(o.delta_location)==(0.,0.,0.)
 assert not [k for k in o.animation_data.drivers if k.data_path=='delta_location']
 e=D.objects.new('Hirari · release relief %03d'%(i+1),None);group.objects.link(e);e.hide_render=True;e.empty_display_size=.005
 e['Held flower']=a.name;e['Original native flier']=o.name;e['Original launch']=q['launch'];e['Original rejoin of flight']=q['launch']+q['duration_frames']
 action=D.actions.new(e.name+' · continuous takeoff');e.animation_data_create();e.animation_data.action=action
 n=q['duration_frames'];f0=q['launch'];T=(1.-1./n)**3
 for axis,d in enumerate(q['first_frame_additive_world_offset']):
  data=action.fcurves.new(data_path='location',index=axis,action_group='Borrow the held drift')
  data.extrapolation='CONSTANT'
  data.keyframe_points.add(n+1)
  for t,key in enumerate(data.keyframe_points):
   s0=1.-t/n
   p=d*t*s0**3/T
   tng=d*(s0**3-(3.*t/n)*s0*s0)/T
   date=float(f0+t)
   key.co=(date,p);key.interpolation='BEZIER'
   key.handle_left_type='FREE';key.handle_right_type='FREE'
   key.handle_left=(date-1./3.,p-tng/3.);key.handle_right=(date+1./3.,p+tng/3.)
  data.update()
  d0=o.driver_add('delta_location',axis).driver;d0.type='SCRIPTED'
  v=d0.variables.new();v.name='carry';v.type='SINGLE_PROP';v.targets[0].id=e;v.targets[0].data_path='location[%d]'%axis
  d0.expression='carry'
 roles.append({'flier':o.name,'source':a.name,'control':e.name,'first':f0,'rejoins_exact_original_at':f0+n})
assert roles
old0=s.frame_current;s.name='Hirari • Japanese wisteria'
review=next(p for p in D.scenes if p.name.startswith('Hibiki |'))
assert all(q.scene==s for q in review.sequence_editor.sequences)
review['Hibiki · native source']=s.name
s['Hirari · exact parent SHA256']=PRE;s['Hirari · held drift corrections']=len(roles)
s.render.filepath='//renders/Hirari-'
s.frame_set(old0)
T=D.texts.new('00 · Hirari | Carrying the last breath of wind')
T.write('The same Sawa vine and original Aoba flier for every selected blossom. At the first visible free pose it keeps more of the last attached movement. The small native offset gently eases to zero nine frames after release. Launch, spin, shape, all original parent/child mesh data, landing, litter disappearance and the existing camera of the held example stay intact. This is an intentionally limited motion continuity edit, not a new wind simulation.\n')
D.texts.new('Hirari · native departure source').write(Path(__file__).read_text())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
Path('takeoff-controls.json').write_text(json.dumps(dict(exact_parent_sha256=PRE,roles=roles),ensure_ascii=False,indent=2)+'\n')
print('SAVED HIRARI',len(roles),dest.stat().st_size,flush=True)
