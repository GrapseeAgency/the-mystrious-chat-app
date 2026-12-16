"""Measure the original blossom drift and fit a bounded additive release ease.
The parent file is not saved. The room uses 30 fps; offsets are a continuity
choice, not a fit to measured Wisteria wind, drag or abscission physics.
"""
from pathlib import Path
from collections import defaultdict
import bpy,json,hashlib,numpy as np,math
D=bpy.data;s=bpy.context.scene
PRE='0073adb300135603a6650c880cd1eae89317bc802410f1e38221ac01169a21ed'
with Path(D.filepath).open('rb')as r:assert hashlib.file_digest(r,'sha256').hexdigest()==PRE
assert s.name.startswith('Sawa •')
roster=json.loads(Path('release-roster.json').read_text())
assert roster['parent_sha256']==PRE and len(roster['event_roster'])==296
rows=roster['event_roster'];cam=roster.get('existing_release_lens')or{}
qcam=[p for p in s.objects if p.type=='CAMERA'and p.name[:2] in ('20','21','22','25')]
assert len(qcam)==4
keep=set(qcam);tasks=defaultdict(list);bases={};native0={}
def original_action(o):
 h=hashlib.sha256()
 for c in sorted(o.animation_data.action.fcurves,key=lambda z:(z.data_path,z.array_index)):
  h.update(str((c.data_path,c.array_index,c.extrapolation,c.mute)).encode())
  for k in c.keyframe_points:
   h.update(np.asarray([*k.co,*k.handle_left,*k.handle_right],dtype='<f4').tobytes())
   h.update(str((k.interpolation,k.handle_left_type,k.handle_right_type)).encode())
 return h.hexdigest()
def cubic(f):
 p=[]
 for k in range(len(f)):
  base=f[k].relative_key
  p.append(np.array([f[k].data[i].co[:]for i in range(27,152)]).mean(0)-np.array([base.data[i].co[:]for i in range(27,152)]).mean(0))
 return np.stack(p)
for q in rows:
 a=D.objects[q['attached']];z=D.objects[q['flying']]
 assert not z.parent and z.data==a.data and tuple(z.delta_location)==(0.,0.,0.)
 assert not [d for d in z.animation_data.drivers if d.data_path=='delta_location']
 if z.data not in bases:
  key=z.data.shape_keys;k=key.reference_key;cs=list(key.key_blocks)[1:]
  p=np.array([k.data[i].co[:]for i in range(27,152)]).mean(0)
  fcs=[key.animation_data.action.fcurves.find(t.path_from_id('value'))for t in cs]
  assert all(fcs)
  bases[z.data]=(p,cubic(cs),fcs)
 for o in (a,z):
  hold=o
  while hold: keep.add(hold);hold=hold.parent
 native0[z.name]={'attached_action_sha256':original_action(a),'free_action_sha256':original_action(z),'original_mesh':z.data.name}
 for f in range(q['launch']-2,q['launch']+1):tasks[f].append((a,q['flying'],f-q['launch']))
 for f in range(q['launch']+1,q['launch']+10):tasks[f].append((z,q['flying'],f-q['launch']))
# Native fold groups in this file are linked between original and free twin.
# Preserve any non-plant construction controls conservatively in the unsaved read.
keep|={o for o in D.objects if any(x in o.name for x in ('construction profiles','construction tube','Uke · 5 teeth'))}
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def body(o,d):
 q=o.evaluated_get(d);m=q.data;T=np.array(q.matrix_world)
 p=np.empty(3*len(m.vertices),dtype='f');m.vertices.foreach_get('co',p)
 r=np.empty(len(m.loops),dtype='i');m.loops.foreach_get('vertex_index',r)
 p=p.reshape(-1,3)[np.unique(r)].astype('d')
 return p@T[:3,:3].T+T[:3,3],T
cache=defaultdict(dict);look={}
for f,pend in sorted(tasks.items()):
 s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get()
 for ob,n,time in pend:
  assert not ob.hide_render,(ob.name,f,time)
  V,T=body(ob,dep)
  c,d,curves=bases[ob.data];x=c+np.array([k.evaluate(f)for k in curves])@d
  Q=x@T[:3,:3].T+T[:3,3]
  cache[n][time]=(Q,V if time>0 else None)
 if f%5==0:print('MEASURE',f,len(pend),flush=True)
def screen(y,c):
 M=np.array(c.matrix_world.inverted());xy=y@M[:2,:3].T+M[:2,3];h=c.data.ortho_scale
 w=h*c.get('Width',768)/c.get('Height',1366)
 x=xy[:,0]/w+.5;y=.5-xy[:,1]/h
 inset=min(x.min(),y.min(),1.-x.max(),1.-y.max())
 camx=xy[:,0]/(h/c.get('Height',1366))+376;camy=741.5-xy[:,1]/(h/c.get('Height',1366))
 text=((camy<59)|((camx>209)&(camx<359)&(camy>466)&(camy<536))|((camx>24)&(camx<566)&(camy>565)&(camy<609))|((camx>52)&(camx<290)&(camy>630)&(camy<1307))).any()
 return float(inset),bool(text) if c.name.startswith('21 ·')else False
chosen=[];left=[];all_read=[];duration=9
weights=[t*(1.-t/duration)**3/(1.-1/duration)**3 for t in range(duration+1)]
for q in rows:
 n=q['flying'];v=cache[n]
 x=v[0][0];u=v[-1][0];w=v[-2][0]
 graft=.70*(x-u)+.30*(u-w);step=v[1][0]-x;target=graft+np.array([0.,0.,-.0047])
 excess=np.linalg.norm(step-graft)
 drive=target-step
 length=np.linalg.norm(drive);limit=min(1,.089/max(.001,length*max(weights)))
 correction=drive*limit
 after=step+correction
 d={ 'old_first_step_mm':float(np.linalg.norm(step)*1e3), 'last_attached_drift_mm_per_frame':float(np.linalg.norm(graft)*1e3),
   'old_first_velocity_discontinuity_mm_per_frame':float(excess*1e3),
   'candidate_first_step_mm':float(np.linalg.norm(after)*1e3),
   'candidate_first_velocity_discontinuity_mm_per_frame':float(np.linalg.norm(after-graft)*1e3),
   'maximum_native_offset_mm':float(np.linalg.norm(correction)*max(weights)*1e3)}
 all_read.append({'flying':n,'launch':q['launch'],**d})
 if n==cam.get('air'):
  left.append({'flying':n,'why':'Keep the existing dedicated macro camera and its subject exact'});continue
 if excess<.023 or np.linalg.norm(step)<.027 or np.linalg.norm(after)>np.linalg.norm(step)+.0003:
  left.append({'flying':n,'why':'Inherited release is not abrupt enough to warrant changing it'});continue
 ok=True;inset=1.
 for t in range(1,duration+1):
  a0=v[t][1];a=a0+weights[t]*correction
  if a[:,2].min()<=.019:
   ok=False;break
  for c in qcam:
   i,o=screen(a,c);_,before=screen(a0,c)
   inset=min(inset,i)
   if i<=0 or (o and not before):
    ok=False;break
  if not ok:break
 if not ok:
  left.append({'flying':n,'why':'Avoid changing the established early airborne frame inset, floor or old text-zone overlap'});continue
 chosen.append({'attached':q['attached'],'flying':n,'launch':q['launch'],'land':q['land'],'last':q['last'],'existing_cluster':q['original_cluster'],
  'first_frame_additive_world_offset':correction.tolist(),'duration_frames':duration,'minimum_early_gate':inset,**d})
assert chosen
out={'parent_sha256':PRE,'all_existing_release_count':296,'blend':'t * (1 - t/9)^3, normalized to t=1; bounded maximum displacement. Exact f0 and f+9 join.',
   'original_animation_sha256':native0,'all_original_samples':all_read,'selected_releases':chosen,'left_as_original':left,'old_macro_target_original':cam,
   'scope':'Native world centroid of the original petals and real evaluated airborne surfaces. A limited first-step continuity correction, not a universal aerodynamic/contact solver.'}
Path('takeoff-plan.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print('RELEASE PLAN',len(chosen),'of 296','median original-to-planned step',float(np.median([d['old_first_step_mm']for d in chosen])),float(np.median([d['candidate_first_step_mm']for d in chosen])),flush=True)
