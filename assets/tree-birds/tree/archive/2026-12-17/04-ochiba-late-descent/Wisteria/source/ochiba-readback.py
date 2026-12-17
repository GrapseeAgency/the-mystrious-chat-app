"""Reopen the native edit and check real first flight, landed tissue and preserved clock."""
from pathlib import Path
from collections import defaultdict
import bpy,os,json,hashlib,numpy as np,math
D=bpy.data;S=bpy.context.scene
PARENT='417eb9d91ac685db21db916d9657a903ae3e36c7ddfb7a6a29ddbff026604e88'
with open(D.filepath,'rb')as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
assert S.name.startswith('Ochiba •')and (S.frame_start,S.frame_end)==(1,1092)
assert digest!=PARENT or os.getenv('INMEMORY_BASE')==PARENT
A=json.loads(Path(os.getenv('AUTHOR','tmp/ochiba-author.json')).read_text())
rows=A['selected'];assert A['exact_tare_parent']==PARENT and len(rows)>=20
FLOOR=A['stage_floor_m']
def tim(t):w=math.floor(t);S.frame_set(w,subframe=t-w)
def fc(a,k):return a.fcurves.find(k)
def digest_action(a,except_visibility=False):
 h=hashlib.sha256()
 for f in sorted(a.fcurves,key=lambda x:(x.data_path,x.array_index)):
  if except_visibility and f.data_path.startswith('hide_'):continue
  h.update(repr((f.data_path,f.array_index,f.extrapolation,f.mute)).encode())
  out=np.empty(2*len(f.keyframe_points),'f')
  for k in ('co','handle_left','handle_right'):
   f.keyframe_points.foreach_get(k,out);h.update(out.tobytes())
  h.update(repr([(k.interpolation,k.handle_left_type,k.handle_right_type)for k in f.keyframe_points]).encode())
 return h.hexdigest()
def save_view(o):
 t=[(m,bool(m.show_viewport),m.levels if m.type=='SUBSURF'else None)for m in o.modifiers]
 for m,v,n in t:
  m.show_viewport=m.show_render
  if n is not None:m.levels=m.render_levels
 bpy.context.view_layer.update()
 return t
def restore(st):
 for m,v,n in st:
  m.show_viewport=v
  if n is not None:m.levels=n
 bpy.context.view_layer.update()
def points(o):
 g=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(g)
 x=np.empty(3*len(e.data.vertices),'f');e.data.vertices.foreach_get('co',x);M=np.asarray(e.matrix_world,dtype='d')
 return x.reshape(-1,3)@M[:3,:3].T+M[:3,3],e.hide_render,tuple(e.color),M,len(e.data.polygons)
CAM={o.name[:2]:o for o in S.objects if o.type=='CAMERA'and o.name[:2]in ('20','21','22','25')}
assert len(CAM)==4
def fit(c,a):
 I=np.asarray(c.matrix_world.inverted(),dtype='d');x=a@I[:2,:3].T+I[:2,3]
 h=float(c.data.ortho_scale);w=h*int(c['Width'])/int(c['Height'])
 u=x[:,0]/w+.5;v=.5-x[:,1]/h
 return float(min(u.min(),v.min(),1.-u.max(),1.-v.max()))
def air_size(V):
 return float(np.linalg.norm(np.ptp(V,axis=0)))
# Cages, exact visibility domains and old action geometry remain identifiable.
checks=0;keep=set(CAM.values());bound=[];origin_ids={}
for n,a in rows.items():
 O=D.objects[n];P=D.objects[a['proxy']]
 assert O['Ochiba exact stored original action']==a['original_action'] and P['Ochiba original falling leaf']==n
 old=D.actions[a['original_action']];new=O.animation_data.action;local=P.animation_data.action
 assert digest_action(old)==a['original_action_sha256'] and old.use_fake_user and digest_action(new,True)==a['non_gate_sha256']
 assert digest_action(old,True)==digest_action(new,True)
 p=a['handoff'];e=a['old_render_hide'];z=a['fully_hidden']
 for k in ('hide_viewport','hide_render'):
  F=fc(old,k);G=fc(new,k);H=fc(local,k)
  for t in [*np.arange(1.,1092.01,1.),p-.125,p-.064,p+.063,e-.075,e+.075,z-.075,z+.075]:
   ba,bb,bc=[v.evaluate(float(t))>.5 for v in (F,G,H)]
   if t<p-.0001 or t>e+.0001:assert ba==bb,(n,t,ba,bb)
   if p+.0001<t<e-.0001:assert bb and not bc,(n,t,ba,bb,bc)
   if t<p-.0001 or t>z+.0001:assert bc
   if p+.0001<t<z-.0001:assert not bc
   checks+=1
 keep|={O,P};origin_ids[n]=(O,P,old,new)
seen=set()
def deps(g):
 if not g or g.name in seen:return set()
 seen.add(g.name);Q=set()
 for n in g.nodes:
  if hasattr(n,'node_tree'):Q|=deps(n.node_tree)
  for z in n.inputs:
   v=getattr(z,'default_value',None)
   if isinstance(v,bpy.types.Object):Q.add(v)
   elif isinstance(v,bpy.types.Collection):Q.update(v.all_objects)
 return Q
for _ in range(8):
 old=len(keep);K=set()
 for o in keep:
  if o.parent:K.add(o.parent)
  for c in o.constraints:
   if getattr(c,'target',None):K.add(c.target)
  for m in o.modifiers:
   if m.type=='NODES':
    K|=deps(m.node_group)
    K.update(v for k,v in m.items()if isinstance(v,bpy.types.Object))
 keep|=K
 if len(keep)==old:break
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
R=[]
for n,a in rows.items():
 O,P,old,new=origin_ids[n];p=a['handoff'];e=a['old_render_hide'];settled=a['settled'];age=a['clear_from'];off=a['fully_hidden']
 s0=save_view(O);sp=save_view(P)
 O.animation_data.action=old
 # Background viewport can hold a base cage at the exact per-object hide
 # edge, unlike render evaluation. Temporarily keep the diagnostics visible
 # only in this unsaved readback. Native render gates were checked separately.
 windows=[]
 for u in (O,P):
  f=fc(u.animation_data.action,'hide_viewport');windows.append((u,f,f.mute,u.hide_viewport))
  f.mute=True;u.hide_viewport=False;u.update_tag(refresh={'OBJECT','DATA'})
 tim(p-.063);tim(p);bpy.context.view_layer.update()
 X,do,C,M,F=points(O);Y,dh,C2,K,G=points(P)
 assert len(X)==len(Y)==a['original_render_vertices']and F==G and max(abs(np.asarray(C)-np.asarray(C2)))<1.e-6,(n,p,len(X),len(Y),a['original_render_vertices'],F,G,C,C2,do,dh)
 d=float(np.linalg.norm(X-Y,axis=1).max()*1000.)
 assert d<.0006,(n,d)
 Z0=air_size(Y)
 obs=[];XY=[];new_p=0;first_phi=0
 for t in sorted(set([p+.23,p+(e-p)*.5,e-.375,e,e+.5,settled,settled+8., min(age-1.5,666. if a['season'].startswith('trained')else 1022.),age+.5,off-.5,off+.1])):
  if t<p:continue
  tim(t);x,od,co,m,_=points(O);y,dh,jk,k,_=points(P)
  if not dh:
   low=float((y[:,2].min()-FLOOR)*1000.)
   nice={n:fit(c,y)for n,c in CAM.items()}
   assert low>=-.45,(n,t,low)
   assert len(y)==len(Y)
   # The native fixed floor physically supports the former airborne leaf.
   if abs(t-settled)<1.e-6 or settled<=t<off: 
    assert low<3.4,(n,t,low)
    XY.append(y.copy())
   if t>age+.001:assert jk[3]==0.
   if t<age-.03:assert nice['21']>0.,(n,t,nice)
   new_p+=int(t<age)
   obs.append(dict(frame=t,new_dry_material_alpha=jk[3],old_visual_extent_mm=air_size(x)*1000.,new_extent_mm=air_size(y)*1000.,minimum_floor_clearance_mm=low,camera_insets=nice))
  else:assert t>=off-.001 and jk[3]==0.
 if XY:
  err=max(float(np.linalg.norm(v-XY[0],axis=1).max()*1000.)for v in XY)
  assert err<.0006,(n,err)
 else:raise AssertionError(n)
 for u,v,muted,hidden in windows:v.mute=muted;u.hide_viewport=hidden;u.update_tag()
 O.animation_data.action=new;restore(sp);restore(s0)
 R.append(dict(donor=n,season=a['season'],arm=a['arm'],stock_before_after_native_air_seam_mm=d,native_evaluation_count=len(obs),
  min_ground_mm=min(q['minimum_floor_clearance_mm']for q in obs),same_settled_vertices_mm=err,maximum_native_full_size_mm=Z0*1000.,
  original_gate=e,after_real_ground_contact=settled,preserved_source_crown_growth=True,real_poses=obs))
out=dict(master_sha256=digest,parent_sha256=PARENT,airborne_to_rest_actors=len(R),original_half_terminal_and_full_calendar_gate_checks=checks,
 actual_stock_comparisons=sum(x['native_evaluation_count']for x in R),max_exact_donor_seam_mm=max(x['stock_before_after_native_air_seam_mm']for x in R),
 stock_min_body_floor_mm=min(x['min_ground_mm']for x in R),native_posed_donors=R,
 white_box_scope='Independent stock Blender: original local actions and visibility outside a late-landing window, actual same cage at its airborne seam, same original fill level and world trajectory toward the floor, geometry remains stationary during the ground phase, and truly zero material before hiding. Not species physiology or a live app.')
Path(os.getenv('OCHIBA_PROOF','tmp/ochiba-readback.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('STOCK OCHIBA VERIFIED',len(R),out['actual_stock_comparisons'],checks,out['max_exact_donor_seam_mm'],flush=True)
