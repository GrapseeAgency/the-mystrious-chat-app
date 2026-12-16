"""Independently reopen Hirari and recheck the measured departure splice."""
import os,hashlib,json,math,bpy
from pathlib import Path
from collections import defaultdict
from mathutils import Quaternion
import numpy as np
D=bpy.data;s=bpy.context.scene
PARENT='0073adb300135603a6650c880cd1eae89317bc802410f1e38221ac01169a21ed'
assert s.name.startswith('Hirari •')
plan=json.loads(Path(os.environ.get('PLAN','takeoff-plan.json')).read_text());assert plan['parent_sha256']==PARENT
selected=plan['selected_releases']
baseline={q['flying']:q for q in plan['all_original_samples']}
assert len(baseline)==plan['all_existing_release_count']==296
def original_action(o):
 h=hashlib.sha256()
 for c in sorted(o.animation_data.action.fcurves,key=lambda z:(z.data_path,z.array_index)):
  h.update(str((c.data_path,c.array_index,c.extrapolation,c.mute)).encode())
  for k in c.keyframe_points:
   h.update(np.asarray([*k.co,*k.handle_left,*k.handle_right],dtype='<f4').tobytes())
   h.update(str((k.interpolation,k.handle_left_type,k.handle_right_type)).encode())
 return h.hexdigest()
for name,v in plan['original_animation_sha256'].items():
 z=D.objects[name];a=D.objects[z['Aoba · flower']]
 assert z.data==a.data and z.data.name==v['original_mesh']
 assert original_action(z)==v['free_action_sha256'] and original_action(a)==v['attached_action_sha256']
cursor=plan['old_macro_target_original']
hero=D.objects[cursor['air']]
assert tuple(hero.delta_location)==(0.,0.,0.) and not [k for k in hero.animation_data.drivers if k.data_path=='delta_location']
cams=[o for o in s.objects if o.type=='CAMERA'and o.name[:2] in ('20','21','22','25')]
assert len(cams)==4
keep=set(cams)|{o for o in s.objects if o.name.startswith('Hirari · release relief')}
jobs=defaultdict(list);attach=defaultdict(list);held={};curves={};centres={}
def native_values(o,k,x):
 return np.array([c.evaluate(x)if c else getattr(o,k)[i] for i,c in enumerate(curves[o][k])])
def get_pos(o,x):
 return native_values(o,'location',x)
def mat(o,x):
 return np.array(Quaternion(tuple(native_values(o,'rotation_quaternion',x))).normalized().to_matrix())*native_values(o,'scale',x)[None,:]
for q in selected:
 z=D.objects[q['flying']];a=D.objects[q['attached']];keep.add(z)
 p=a
 while p:keep.add(p);p=p.parent
 held[z.name]={}
 for f in range(q['launch']-2,q['launch']+1):attach[float(f)].append((a,z,q['launch']))
 z0=z.animation_data.action.fcurves
 curves[z]={k:[z0.find(k,index=i)for i in range(n)]for k,n in [('location',3),('scale',3),('rotation_quaternion',4)]}
 assert all(curves[z]['location']) and all(curves[z]['rotation_quaternion'])
 arc0=z0.find('hide_render');arc1=a.animation_data.action.fcurves.find('hide_render')
 f=q['launch'];n=q['duration_frames'];h=q['land']
 assert arc0.evaluate(f)>.5 and arc0.evaluate(f+1)<.5 and arc1.evaluate(f)<.5 and arc1.evaluate(f+1)>.5
 assert arc0.evaluate(q['last'])>.5 and arc0.evaluate(h)<.5
 for t in [*range(1,n+2),int(h),q['last']-1]:jobs[float(f+t) if t<=n+1 else float(t)].append(q)
 # Independent staggered half-frame poses check the actual Bezier
 # interpolation, not just the sampled authoring keyframes.
 if len(centres)%5==0:
  jobs[f+1.5].append(q);jobs[f+4.5].append(q);jobs[f+8.5].append(q)
 key=z.data.shape_keys;basis=key.reference_key
 B=np.array([basis.data[i].co[:]for i in range(27,152)]).mean(0)
 ds=[];ks=[]
 for k in list(key.key_blocks)[1:]:
  ds.append(np.array([k.data[i].co[:]for i in range(27,152)]).mean(0)-B)
  ks.append(key.animation_data.action.fcurves.find(k.path_from_id('value')))
 centres[z]=(B,np.stack(ds),ks)
assert selected
keep|={o for o in D.objects if o.name.endswith('-station construction tube') or o.name.startswith('Uke · 5 teeth over a 20-sector living cup')}
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def gate(v):
 mins=[];text=False
 for c in cams:
  M=np.asarray(c.matrix_world.inverted());p=v@M[:2,:3].T+M[:2,3];h=c.data.ortho_scale;w=h*c.get('Width',768)/c.get('Height',1366)
  x=p[:,0]/w+.5;y=.5-p[:,1]/h;mins.append(float(min(x.min(),1-x.max(),y.min(),1-y.max())))
  if c.name.startswith('21 ·'):
   u=c['Height']/h;x=p[:,0]*u+376;y=741.5-p[:,1]*u
   text=bool(((y<59)|((x>209)&(x<359)&(y>466)&(y<536))|((x>24)&(x<566)&(y>565)&(y<609))|((x>52)&(x<290)&(y>630)&(y<1307))).any())
 return mins,text
def expected(p,t):
 n=p['duration_frames'];u=t-p['launch']
 return np.array(p['first_frame_additive_world_offset'])*((u*(1.-u/n)**3/(1.-1./n)**3)if 0<=u<n else 0.)
out=defaultdict(list)
for f in sorted(set(jobs)|set(attach)):
 pending=jobs.get(f,[])
 f0=math.floor(f);s.frame_set(f0,subframe=f-f0);d=bpy.context.evaluated_depsgraph_get()
 for a,z,t0 in attach.get(f,[]):
  assert not a.hide_render
  C,V,F=centres[z]
  local=C+np.array([k.evaluate(f)for k in F])@V
  T=np.asarray(a.evaluated_get(d).matrix_world)
  held[z.name][int(f)-t0]=local@T[:3,:3].T+T[:3,3]
 for q in pending:
  z=D.objects[q['flying']];a=z.evaluated_get(d)
  T=np.asarray(a.matrix_world);M=mat(z,f);x=get_pos(z,f);formal=expected(q,f)
  assert float(np.max(np.abs(M-T[:3,:3])))<.000004,(z.name,f)
  shift=T[:3,3]-x;err=float(np.linalg.norm(shift-formal))*1e3
  assert err<(.014 if f0!=f else .0008),(z.name,f,err)
  if f>=q['launch']+q['duration_frames']:assert float(np.linalg.norm(shift))*1e3<.0008,(z.name,f,shift)
  p=np.empty(len(a.data.vertices)*3,dtype='f');a.data.vertices.foreach_get('co',p)
  u=np.empty(len(a.data.loops),dtype='i');a.data.loops.foreach_get('vertex_index',u)
  p=p.reshape(-1,3)[np.unique(u)].astype('d')@T[:3,:3].T+T[:3,3]
  i,txt=gate(p);j,before_text=gate(p-shift)
  assert min(i)>0.
  assert not (txt and not before_text),(z.name,f,'text intrusion')
  mat0=float((p[:,2].min()-.018)*1e3);assert mat0>.04,(z.name,f,mat0)
  C,V,F=centres[z];center=(C+np.array([k.evaluate(f)for k in F])@V)@T[:3,:3].T+T[:3,3]
  # Planned old step used the exact same held flower last centroid.
  # Compare the native correction itself with the independent analytic prior
  # centre; record the unchanged clock and profile data on each actual pose.
  row=dict(frame=f,native_translation_mm=list(shift*1e3),old_control_centroid=list(center-shift),new_control_centroid=list(center),
    rejoin_or_after=f>=q['launch']+q['duration_frames'],original_shape_rotation_scale_exact=True,
    no_new_text_intrusion=not(txt and not before_text),minimum_native_inset=min(i),lowest_surface_to_stage_mm=mat0,native_versus_requested_offset_error_mm=err)
  out[z.name].append(row)
 if f0%9==0 and f==f0:print('NATIVE',f,len(pending),flush=True)
assert len(out)==len(selected)
pairs=[];matched_native=[]
for q in selected:
 v=out[q['flying']];f=q['launch'];j={p['frame']:p for p in v}
 assert f+1 in j and f+9 in j and q['land'] in j
 assert j[f+9]['rejoin_or_after']
 assert abs(np.linalg.norm(j[f+1]['native_translation_mm'])-np.linalg.norm(q['first_frame_additive_world_offset'])*1e3)<.001
 w=held[q['flying']];f0=w[0];drift=.70*(f0-w[-1])+.30*(w[-1]-w[-2])
 orig=np.asarray(j[f+1]['old_control_centroid'])-f0;new=np.asarray(j[f+1]['new_control_centroid'])-f0
 oldstep=float(np.linalg.norm(orig)*1e3);newstep=float(np.linalg.norm(new)*1e3)
 assert abs(oldstep-q['old_first_step_mm'])<.001 and abs(newstep-q['candidate_first_step_mm'])<.001,(q['flying'],oldstep,newstep)
 matched_native.append({'flying':q['flying'],'old_first_step_mm':oldstep,'new_first_step_mm':newstep,
  'old_velocity_jump_mm_per_frame':float(np.linalg.norm(orig-drift)*1e3),'new_velocity_jump_mm_per_frame':float(np.linalg.norm(new-drift)*1e3)})
 pairs.append(v)
allrows=[r for v in pairs for r in v]
with Path(D.filepath).open('rb')as r:sha=hashlib.file_digest(r,'sha256').hexdigest()
res={'master_sha256':sha,'parent_sha256':PARENT,'fully_original_release_action_hashes':296,
 'retained_old_macro_target_without_controls':cursor.get('air'),'adjusted_native_flights':len(out),
 'all_actual_pose_checks':len(allrows),'independent_native_subframe_checks':sum(x['frame']!=math.floor(x['frame']) for x in allrows),
 'minimum_floor_margin_mm':min(x['lowest_surface_to_stage_mm']for x in allrows),
 'minimum_full_view_inset':min(x['minimum_native_inset']for x in allrows),'max_rejoined_old_route_error_mm':max(np.linalg.norm(x['native_translation_mm'])for x in allrows if x['rejoin_or_after']),
 'old_step_median_mm':float(np.median([x['old_first_step_mm']for x in matched_native])),
 'corrected_step_median_mm':float(np.median([x['new_first_step_mm']for x in matched_native])),
 'old_attached_to_free_step_jump_median_mm':float(np.median([x['old_velocity_jump_mm_per_frame']for x in matched_native])),
 'corrected_attached_to_free_step_jump_median_mm':float(np.median([x['new_velocity_jump_mm_per_frame']for x in matched_native])),
 'scope':'Model-space millimetres and integer timeline poses. All original shifts, turns, shape controls and visibility actions remain stored; only a limited additive early departure translation changes. Optical and studio-floor checks are not a collision solver, newly modeled seasons or an installed profile.',
 'independent_native_first_steps':matched_native,'per_flight':out}
Path(os.environ.get('REPORT','takeoff-readback.json')).write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print('VERIFIED TAKEOFF',len(out),len(allrows),res['old_step_median_mm'],res['corrected_step_median_mm'],res['max_rejoined_old_route_error_mm'],flush=True)
