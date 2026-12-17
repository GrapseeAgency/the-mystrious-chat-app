"""Reopen the stored candidate and independently measure exact rest, trajectory and dependent-seat guards."""
from pathlib import Path
import json,sys,hashlib,numpy as np,bpy
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from in_its_own_time import NS,BASE,PARENT,IDS,PROTECTED,sha,digest,frozen,visible
D=bpy.data;W=bpy.context.window;P=Path(D.filepath);R=Path(sys.argv[-1]);assert not R.exists()
A=json.loads(D.texts[NS+'Native growth supplement'].as_string());assert A['parent_sha256']==BASE and A['parent_commit']==PARENT
assert not bpy.utils.blend_paths(absolute=False,packed=False)
S=D.scenes['Maple | Between the Lobes'];U=D.scenes.new('Unsaved juvenile extension evaluation');W.scene=U
roles={};world={}
def mk(o,old,with_support):
 q=o.copy();q.name=('Quiet'if old else'Softer')+(' under breeze 'if with_support else' tissue ')+o.name;U.collection.objects.link(q)
 if old:
  q.data=o.data.copy();K=q.data.shape_keys;K.animation_data.action=K.animation_data.action.copy()
  for f in K.animation_data.action.fcurves:
   if NS in f.data_path:f.mute=True
  for k in K.key_blocks:
   if NS in k.name:k.value=0.
 if q.animation_data and q.animation_data.action:
  act=q.animation_data.action.copy();q.animation_data.action=act
  for f in tuple(act.fcurves):
   if f.data_path in ('hide_viewport','hide_render'):act.fcurves.remove(f)
 q.hide_viewport=False;q.hide_render=False
 for m in tuple(q.modifiers):
  if not with_support:q.modifiers.remove(m)
  elif m.type=='LATTICE' and m.object and m.object.name not in U.objects:U.collection.objects.link(m.object)
 return q
for x in A['edited_axes']:
 o=S.objects[x['actor']];K=o.data.shape_keys;k=K.key_blocks[x['key']];g=K.animation_data.action
 assert digest(frozen(g))==x['old_action_sha256'] and len([f for f in g.fcurves if NS in f.data_path])==1
 assert any(m.type=='LATTICE'for m in o.modifiers)and o.parent is None
 s,t,e=(x[q] for q in ('birth','old_full','new_full'))
 for n in x['protected_branch_owners']:
  assert not any(visible(S.objects[n],f)for f in np.linspace(s,e,83)),(x['actor'],n)
 roles[x['organ_id']]=[mk(o,j,False)for j in (True,False)];world[x['organ_id']]=[mk(o,j,True)for j in (True,False)]
assert set(roles)==set(IDS)
def evaluate(q,DG):
 o=q.evaluated_get(DG);m=o.to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);o.to_mesh_clear()
 T=np.asarray(o.matrix_world,dtype='d');return v.reshape(-1,3).astype('d')@T[:3,:3].T+T[:3,3]
def diameter(p):
 v=p.reshape(-1,16,3).mean(1);return float(np.linalg.norm(v[-1]-v[0])*1000.)
report={};samples=0;peak_delta=0.;optics=None
for x in A['edited_axes']:
 k=x['organ_id'];a,b,c=(x[q] for q in ('birth','old_full','new_full'));g=roles[k];wp=world[k];hist=[];peak=0;anchor=0;close=[]
 times=sorted(set([a-1.,a,b,c,c+.05,c+.35,*PROTECTED,*[a+(c-a)*i/100 for i in range(101)]]))
 for f in times:
  U.frame_set(int(f),subframe=f-int(f));DG=bpy.context.evaluated_depsgraph_get()
  p,q=[evaluate(o,DG)for o in g];P0,Q0=[evaluate(o,DG)for o in wp];samples+=2*len(p)
  assert p.shape==q.shape==P0.shape==Q0.shape and len(p)%16==0 and np.isfinite(Q0).all()
  d=np.linalg.norm(Q0-P0,axis=1)*1000.;r=float(d[:16].max());anchor=max(anchor,r)
  assert r==0. and np.array_equal(p[:16],q[:16]),(x['actor'],f,r)
  delta=float(d.max());peak=max(peak,delta)
  if not a+.0002<f<c-.0002:
   assert np.array_equal(p,q)and np.array_equal(P0,Q0),(x['actor'],f,delta)
  if a<=f<=c:hist.append((f,diameter(p),diameter(q),delta))
  if a+.1<f<c-.1 and k==IDS[0]:
   P1=P0.reshape(-1,16,3).mean(1);Q1=Q0.reshape(-1,16,3).mean(1)
   close.append(dict(frame=f,baseline_tip=P1[-1].tolist(),eased_tip=Q1[-1].tolist(),root=P1[0].tolist(),tip_delta_mm=float(np.linalg.norm(P1[-1]-Q1[-1])*1000.)))
 mid=np.array([z for z in hist if not z[0] in (a,b,c)],'d');speed0=np.diff(mid[:,1])/np.diff(mid[:,0]);speed1=np.diff(mid[:,2])/np.diff(mid[:,0]);
 assert max(speed0)>22. and max(speed1)<.865*max(speed0)and peak>13.,(x['actor'],max(speed0),max(speed1),peak)
 assert diameter(p)>0. or len(mid)>20
 result=dict(source_parent=x['source_parent'],birth=a,old_full=b,new_full=c,terminal_growth_before_mm_per_source_frame=float(max(speed0)),terminal_growth_after_mm_per_source_frame=float(max(speed1)),
    maximum_after_minus_before_geometry_mm=peak,first_ring_max_delta_mm=anchor,dependency_names_unchanged=x['protected_branch_owners'],exact_controls_count=len(PROTECTED),
    branch_vertices=len(p),full_contact_samples=len(times),interpolated_sampled_growth=hist)
 report[k]=result;peak_delta=max(peak_delta,peak)
 if close:
  best=max(close,key=lambda p:p['tip_delta_mm']);best['actor']=x['actor'];optics=best
 print('REOPENED JUVENILE',k,round(max(speed0),4),round(max(speed1),4),round(peak,4),r,flush=True)
assert optics and optics['tip_delta_mm']>=13.0 and 4.<=optics['frame']<=3120
Q=dict(parent_commit=PARENT,parent_sha256=BASE,editable_sha256=sha(bpy.data.filepath),native_comparison_scope='The same nodes and wood basis under source wind, plus an in-memory quiet reference with just the new additive key muted. Velocity samples use the neutral tissue centerline to exclude unrelated gusts. These are compressed scene-frame distances, not measured growth rates.',
       all_prior_object_visibility_and_shape_action_curves_exact=True,no_new_spatial_root_motion=True,protected_existing_poses=list(PROTECTED),corrected_axes=report,peak_world_position_difference_mm=peak_delta,
       actual_native_target_for_review=optics,verified_wood_vertex_samples=samples)
with R.open('x')as f:json.dump(Q,f,indent=2,ensure_ascii=False);f.write('\n')
print('JUVENILE NATIVE COMPLETE',len(report),samples,peak_delta,optics,flush=True)
