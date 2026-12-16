"""Put a delayed flex field only into selected existing Hirari racemes."""
import bpy,hashlib,json,os,sys,numpy as np
from pathlib import Path
D=bpy.data;s=bpy.context.scene
q=Path(__file__).resolve().parent;sys.path.insert(0,str(q))
from response import PARENT,PARENT_COMMIT,NAME,local_ring_weights
with open(D.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PARENT
assert s.name.startswith('Hirari •')
plan=json.loads(Path(os.environ.get('PLAN','response-plan.json')).read_text())
assert plan['parent_sha256']==PARENT
rows=plan['chosen'];dest=Path(os.environ['TARGET'])
assert rows and not dest.exists()
g=D.collections.new('12 / Yuragi · settled flower movement')
s.collection.children.link(g);g.hide_render=True
def drive(owner,path,ctrl,scalar=1.,i=None):
 c=owner.driver_add(path)if i is None else owner.driver_add(path,i)
 d=c.driver;d.type='SCRIPTED';w=d.variables.new();w.type='SINGLE_PROP';w.name='bend'
 w.targets[0].id=ctrl;w.targets[0].data_path='location[0]'
 d.expression='bend' if scalar==1. else ('bend*%.16g'%scalar)
 return c
records=[]
for i,(name,series) in enumerate(sorted(rows.items()),1):
 o=D.objects[name];B=o.data.shape_keys
 assert 'Trailing breeze'in B.key_blocks and not B.animation_data.drivers
 assert len(o.data.vertices)==65 and o.data.users==1
 visible=list(series['flowers'])
 assert set(visible)=={k.name for k in o.children if 'Floret'in k}
 base,_,field=local_ring_weights(B)
 raw=o.shape_key_add(name='Yuragi | delayed flex below the collar',from_mix=False)
 assert raw.relative_key==B.reference_key
 raw.data.foreach_set('co',np.asarray(base+field,dtype='f').ravel())
 raw.slider_min=-1.0;raw.slider_max=1.0
 e=D.objects.new('Yuragi · raceme load %02d'%i,None);g.objects.link(e)
 e.hide_render=True;e.empty_display_size=.006
 e['Original hanging flower axis']=o.name
 keys=list(series['coefficients'])
 assert keys[0][1]==keys[-1][1]==0 and np.abs([a[1]for a in keys]).max()<=.75
 e['Guarded release frames']=series['native_release_dates']
 a=D.actions.new(e.name+' / delayed lower chain')
 e.animation_data_create();e.animation_data.action=a
 path=a.fcurves.new('location',index=0);path.extrapolation='CONSTANT'
 path.keyframe_points.add(len(keys))
 for j,((t,v),k) in enumerate(zip(keys,path.keyframe_points)):
  n=max(0,j-1);p=min(j+1,len(keys)-1)
  # A true flat guard exists around release, and no overshoot after it.
  dv=(keys[p][1]-keys[n][1])/(keys[p][0]-keys[n][0]) if v else 0.
  k.co=(t,v);k.interpolation='BEZIER'
  k.handle_left_type=k.handle_right_type='FREE'
  k.handle_left=(t-1./3.,v-dv/3.);k.handle_right=(t+1./3.,v+dv/3.)
 path.update()
 drive(raw,'value',e)
 for kid,values in series['flowers'].items():
  k=D.objects[kid]
  assert k.parent==o and not k.animation_data.drivers and tuple(k.delta_location)==(0.,0.,0.)
  for axis,v in enumerate(values['native_child_delta_coefficient']):
   if abs(v)>1.e-8:drive(k,'delta_location',e,v,axis)
 records.append(dict(native_axis=o.name,control=e.name,flower_count=len(visible),release_guards=series['native_release_dates'],motion_peak_frame=series['peak_frame']))
frame=s.frame_current
s.name=NAME+' • Japanese wisteria';s.render.filepath='//renders/'+NAME+'-'
r=next(p for p in D.scenes if p.name.startswith('Hibiki |'))
assert len(D.scenes)==2 and len(r.sequence_editor.sequences)==3 and all(k.scene==s for k in r.sequence_editor.sequences)
r['Hibiki · native source']=s.name
s['Yuragi · exact Hirari source SHA256']=PARENT
s['Yuragi · exact Hirari main commit']=PARENT_COMMIT
s['Yuragi · guarded flowering racemes']=len(rows)
s['Yuragi · rooted flowers']=sum(k['flower_count']for k in records)
D.texts.new('00 · Yuragi | A raceme keeps moving').write("""The same trained Wisteria floribunda. The existing oscillation is still
there. On selected chains the bend is delayed underneath its exact old
collar. The more open the existing flowers, the longer the soft
response to a change in bend. The same pedicel roots ride their own
local position along the hanging axis. The original blossom opening,
full-flight curves, launch/landing frames, pod, leaf, wood and seasonal
timing survive unchanged. It is an authored visual weight cue, not a
wind-tunnel measurement or a new flowering cycle.
""")
for k in ('response.py','yuragi.py'):
 D.texts.new('Yuragi · '+k).write((q/k).read_text())
s.frame_set(frame);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
Path(os.environ.get('AUTHOR','yuragi-controls.json')).write_text(json.dumps(dict(parent_sha256=PARENT,records=records),indent=2,ensure_ascii=False)+'\n')
print('NATIVE YURAGI SAVE',len(records),s['Yuragi · rooted flowers'],dest.stat().st_size,flush=True)
