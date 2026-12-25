"""Future provisional Jacaranda V3.1 independent stock native support readback; exact actual prior V3 and completed pure support proposal. One phase, no save/render. Root supplies actual new native clean master/author/identity only after real native author."""
from pathlib import Path
import hashlib,json,sys
import bpy,numpy as np
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hs(a):return hashlib.sha256(a).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def cols(c,p,n):
 a=np.empty(len(c)*n,dtype='f4');c.foreach_get(p,a);return a.reshape(len(c),n)
def co(fc):return cols(fc.keyframe_points,'co',2)
def fc(o,path,j):
 assert o.animation_data and o.animation_data.action
 return o.animation_data.action.fcurves.find(path,index=j)
def check_fc(o,path,j,expected,interpolation):
 c=fc(o,path,j);assert c is not None,(o.name,path,j)
 assert np.array_equal(co(c),np.asarray(expected,dtype='f4')) and all(k.interpolation==interpolation for k in c.keyframe_points)
def sample(key,f):
 t,v=key;j=int(np.searchsorted(t,f,side='right'))
 if j==0:return v[0].astype('f8')
 if j>=len(t):return v[-1].astype('f8')
 u=(f-t[j-1])/float(t[j]-t[j-1]);return v[j-1].astype('f8')*(1-u)+v[j].astype('f8')*u
def at(x,t):
 u=t*(len(x)-1);j=min(len(x)-2,int(u));return x[j]*(1-(u-j))+x[j+1]*(u-j)
MASTER0='ffccd2e16132754516d596684e26619b93ca3931b4434980eb7c567f0c10255f'
AUTHOR0='965c6144f57c91de20395476b50e6e3a07f470dcbe6ba601ec972a36c0ca1220'
PURE='44f51eb5928616b30caafd4b8ea46c127c931833ba62917a39463a3edae55638'
OLDNPZ='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==10
phase,out_arg,master_sha,author_sha,identity_sha,pre_arg,pre_sha,curves_sha,old_array_arg,old_author_arg=args
assert phase in ('keys','young','emergence','season')
P=Path(bpy.data.filepath);ap=P.with_suffix('.author.json');identity=P.parent/'neutral-factory-ui-identity-proof.json'
PRE=Path(pre_arg);NPZ=PRE.parent/'jacaranda-v31-actual-emergence-transform-curves.npz';OLD=Path(old_array_arg);OLD_A=Path(old_author_arg);out=Path(out_arg)
assert out.parent.is_dir()and not out.exists()and not out.is_symlink()
assert sha(P)==master_sha and sha(ap)==author_sha and sha(identity)==identity_sha
clean=read(identity);assert clean['clean_master_sha256']==master_sha and clean['author_receipt_sha256']==author_sha and clean['actual_private_browser_path_count']==0
assert sha(PRE)==pre_sha=='35bb3618ff67414ee7f360b8ef86c33091c00d2e18e4c8d7bcc401a98e860d7b' and sha(NPZ)==curves_sha=='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b' and sha(OLD)==OLDNPZ and sha(OLD_A)==AUTHOR0
R=read(PRE);assert R['prior_master_sha256']==MASTER0 and R['prior_author_sha256']==AUTHOR0 and R['source_script_sha256']==PURE
assert R['actual_transform_archive_sha256']==curves_sha and R['prior_exact_corrected_key_archive_sha256']==OLDNPZ
assert R['actual_float32_transform_knots']==84161 and R['corrected_native_object_transform_axes']==795 and R['organs_needing_premature_visibility_gate_change']==1355 and R['age_delay_axis_count']==40
A=read(ap);prior=read(OLD_A);v=A['supported_juvenile_emergence_revision']
assert A['sha256']==master_sha and A['nbytes']==P.stat().st_size and A['species']==prior['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional'in A['status']
assert v['exact_prior_v3_master_sha256']==MASTER0 and v['exact_pure_precompute_receipt_sha256']==pre_sha and v['exact_transform_archive_sha256']==curves_sha
assert v['revision']=='V3.1 Provisional Jacaranda supported juvenile emergence and dependency-graph-correct native audit'
assert v['actual_adult_float32_exact_matrix_rows']==29682 and v['maximum_actual_adult_world_matrix_difference']==0. and v['maximum_actual_adult_visible_depsgraph_matrix_difference']<3.e-6 and v['maximum_actual_adult_forced_hidden_depsgraph_matrix_difference']<3.e-6
assert set(v['actual_adult_native_action_and_depsgraph_witnesses'])=={'474','510','774'}
assert all(x['matched_all_native_action_world_rows']==9894 and x['matched_forced_hidden_native_rows']>0 for x in v['actual_adult_native_action_and_depsgraph_witnesses'].values())
D=bpy.data;S=bpy.context.scene;entry=S.frame_current
assert not D.libraries and len(S.objects)==9914 and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
assert S.camera.name==A['full_profile_camera']==prior['full_profile_camera']
assert A['summary']==prior['summary'] and A['physical_pose_frames']==prior['physical_pose_frames']
F=np.asarray(A['physical_pose_frames'],dtype='i4')
old_W=prior['stable_axis_history'];W=A['stable_axis_history'];assert len(W)==len(old_W)==802
def cam_sha():
 rows=[]
 for o in sorted((q for q in S.objects if q.type=='CAMERA'),key=lambda q:q.name):
  vals=[]
  for d in (o,o.data):
   ac=d.animation_data.action if d.animation_data else None
   if ac:
    for q in sorted(ac.fcurves,key=lambda q:(q.data_path,q.array_index)):
     vals.append((q.data_path,q.array_index,co(q).tobytes().hex(),tuple(k.interpolation for k in q.keyframe_points)))
  rows.append((o.name,o.data.name,tuple(vals)))
 return hs(json.dumps(rows,ensure_ascii=False).encode())
camera=cam_sha();assert camera==v['original_camera_native_action_sha256']==prior['structural_living_junction_revision']['camera_native_action_sha256']
nodes={};depth={};keys={};curves={};born={};total=0
plan={row['axis']:row for row in R['axis_curves']};assert len(plan)==795
with np.load(OLD,allow_pickle=False)as z,np.load(NPZ,allow_pickle=False)as t:
 for i,(w,old)in enumerate(zip(W,old_W)):
  for k in ('id','parent','parent_station','native_object'):assert w[k]==old[k]
  o=D.objects[w['native_object']];assert w['id']==i and o.parent is None and o.type=='MESH' and not o.modifiers and not o.constraints
  depth[i]=0 if i==0 else depth[w['parent']]+1
  assert int(o['Parent axis ID'])==(w['parent']if i else -1)
  assert abs(float(o['Fixed parent material station'])-w['parent_station'])<2.e-7
  f=z['axis_%04d_dates'%i];r=z['axis_%04d_rings'%i];key=o.data.shape_keys
  assert key and not key.use_relative and len(key.key_blocks)==len(f)
  assert np.array_equal(co(key.animation_data.action.fcurves.find('eval_time'))[:,0],f)
  if phase=='keys':
   for j,b in enumerate(key.key_blocks):assert cols(b.data,'co',3).tobytes()==r[j].tobytes()
   assert cols(o.data.vertices,'co',3).tobytes()==r[0].tobytes()
  total+=len(f);keys[i]=(f,r);nodes[i]=o;born[i]=w['born']
  if i in plan:
   row=plan[i];assert w['prior_v3_native_born_frame']==old['born']==row['prior_born_frame'] and w['born']==row['supported_zero_size_birth_frame']
   assert w['born']>born[w['parent']]
   d=t['axis_%04d_dates'%i];g=t['axis_%04d_uniform_scale'%i];l=t['axis_%04d_location'%i]
   assert d.tolist()==row['dates'] and hs(g.tobytes())==row['actual_float32_scales_sha256'] and hs(l.tobytes())==row['actual_float32_locations_sha256']
   for j in range(3):check_fc(o,'location',j,np.column_stack((d,l[:,j])),'LINEAR');check_fc(o,'scale',j,np.column_stack((d,g)),'LINEAR')
   for path in ('hide_render','hide_viewport'):check_fc(o,path,0,[(1,1.),(w['born'],0.)],'CONSTANT')
   assert g[0]==g[1]==0. and g[-2]==g[-1]==1. and np.all(l[-2:]==0.)
   curves[i]=(d,g,l)
  else:
   assert i==0 or 'root toe'in o.name
   assert born[i]==old['born']==1 and all(fc(o,p,j)is None for p in ('location','scale')for j in range(3))
assert total==31427 and len(curves)==795
org={};ogate={r['name']:r for r in R['organ_parent_and_gate_plan']}
assert len(ogate)==9092
for k,ar in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
 assert A[ar]==prior[ar]
 for w in A[ar]:
  o=D.objects[w['name']];row=ogate[o.name];i=w['axis']
  assert row['axis']==i and row['kind']==k and o.parent==nodes[i] and o.parent_type=='OBJECT'
  assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4')) and not o.constraints and not o.modifiers
  gate=row['replacement_constant_hide_knots']
  if gate:
   for path in ('hide_render','hide_viewport'):check_fc(o,path,0,gate,'CONSTANT')
  else:
   for path in ('hide_render','hide_viewport'):assert hs(co(fc(o,path,0)).tobytes())==row['old_render_visibility_key_sha256']
  org[o.name]=(k,w,o)
assert len(org)==9092
tracked=list(nodes.values())+[x[2]for x in org.values()]
assert len(tracked)==9894
for o in tracked:
 assert o.rotation_mode=='XYZ' and np.array_equal(np.asarray(o.delta_location),[0.,0.,0.])
 assert np.array_equal(np.asarray(o.delta_scale),[1.,1.,1.]) and np.array_equal(np.asarray(o.delta_rotation_euler),[0.,0.,0.])
 assert np.array_equal(np.asarray(o.delta_rotation_quaternion),[1.,0.,0.,0.])
 assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4'))
def native_gate(o,f):
 r=fc(o,'hide_render',0);v=fc(o,'hide_viewport',0)
 assert r is not None and v is not None and not r.mute and not v.mute
 a=(r.evaluate(float(f))>=.5,v.evaluate(float(f))>=.5)
 assert a[0]==a[1],(f,o.name)
 return a
def actual_channel(o,p,j,f,fallback):
 c=fc(o,p,j)
 if c is None:return float(fallback)
 assert not c.mute and c.is_valid and c.driver is None
 return float(c.evaluate(float(f)))
def local_action_matrix(o,f):
 loc=[actual_channel(o,'location',j,f,o.location[j])for j in range(3)]
 rot=[actual_channel(o,'rotation_euler',j,f,o.rotation_euler[j])for j in range(3)]
 sc=[actual_channel(o,'scale',j,f,o.scale[j])for j in range(3)]
 assert np.isfinite([loc,rot,sc]).all()
 return Matrix.Translation(Vector(loc)) @ Euler(rot,'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((*sc,1.))
def all_authored_world(f):
 local={o.name:local_action_matrix(o,f)for o in tracked};data={}
 for o in tracked:
  m=local[o.name]
  if o.parent is not None:
   assert o.parent.parent is None and o.parent_type=='OBJECT'
   m=local[o.parent.name] @ o.matrix_parent_inverse @ m
  mat=np.asarray(m,dtype='f8');gate=native_gate(o,f)
  data[o.name]=(mat,gate)
 return data
def force_actual_hidden_sentinels(f,authored):
 # Independent stock native proof after reopen; do not accept the stale
 # excluded viewport graph as the actual source-frame pose. Only a few
 # genuine zero-scale actors forced into viewport evaluation at adult dates.
 hidden=[n for n,(m,gate)in authored.items()if gate[1]and n in org]
 sent=[]
 for kind in ('leaf','flower','fruit'):
  q=[n for n in hidden if org[n][0]==kind]
  if q:sent.extend((q[0],q[-1])if len(q)>1 else q)
 failed='Bloom 0000 • axis 009 attached'
 if failed in hidden:sent.append(failed)
 sent=list(dict.fromkeys(sent));saved=[];maxerr=0.
 try:
  for n in sent:
   o=D.objects[n];q=fc(o,'hide_viewport',0);assert q and not q.mute and q.evaluate(float(f))>=.5
   assert authored[n][1]==(True,True)and np.max(np.abs(authored[n][0][:3,:3]))<1.e-10
   saved.append((o,q,bool(q.mute)));q.mute=True;o.hide_viewport=False;o.update_tag(refresh={'OBJECT'})
  S.frame_set(int(f)-1);S.frame_set(int(f));bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
  for n in sent:
   e=D.objects[n].evaluated_get(g);err=float(np.max(np.abs(np.asarray(e.matrix_world,dtype='f8')-authored[n][0])))
   maxerr=max(maxerr,err);assert err<3.e-6 and bool(e.hide_render) and not bool(e.hide_viewport),(f,n,err)
 finally:
  for o,q,old_mute in saved:
   o.hide_viewport=True;q.mute=old_mute;o.update_tag(refresh={'OBJECT'})
  S.frame_set(int(f)-1);S.frame_set(int(f));bpy.context.view_layer.update()
  for o,q,old_mute in saved:
   assert bool(q.mute)==old_mute and native_gate(o,f)==(True,True)and bool(o.hide_viewport)and bool(o.hide_render)
 return dict(actual_independently_forced_hidden_zero_scale_native_actor_count=len(sent),max_native_matrix_to_authored_error_mixed_units=maxerr,original_render_and_viewport_gates_restored=True)
result=dict(phase=phase,native_master_sha256=master_sha,native_author_sha256=author_sha,neutral_identity_sha256=identity_sha,
 exact_pure_recipe_sha256=pre_sha,exact_transform_archive_sha256=curves_sha,exact_prior_v3_key_archive_sha256=OLDNPZ,
 native_stock=bpy.app.version_string,camera_native_action_sha256=camera,source_object_count=len(S.objects),native_wood_axes=802,
 original_absolute_wood_key_count=total,actual_new_transform_axes=len(curves),actual_native_organ_parents=len(org),
 scope='Independent stock readback of actual new provisional Jac V3.1 retained wood keys and native action support transforms. Hidden FCurve state is evaluated at exact native date; excluded source actors must be genuinely zero world size, never compare stale viewport matrices. All actually visible native actor matrices and selected forced hidden sentinels independently checked. Pure whole-frame/midpoint checks separate. No source save, render, photoreal or full collision claim.')
if phase=='keys':
 C={i:np.asarray([sample(k,int(f)).mean(axis=1)for f in F])for i,k in keys.items()};max_loc=0.
 for _,w,o in org.values():
  q=np.column_stack([co(fc(o,'location',i))[:,1]for i in range(3)])
  for i in range(3):
   c=fc(o,'location',i);assert np.array_equal(co(c)[:,0],F)and all(k.interpolation=='LINEAR'for k in c.keyframe_points)
  want=np.array([at(c,w['station'])for c in C[w['axis']]])
  max_loc=max(max_loc,float(np.max(np.linalg.norm(q-want,axis=1))))
 assert max_loc<2.5e-6 and len(F)==55
 result.update(actual_all_31427_reopened_stored_wood_key_payloads_byte_equal=True,
  actual_transform_action_knots=84161,actual_organ_local_location_knots=9092*len(F)*3,
  actual_local_organ_source_station_max_residual_m=max_loc,
  actual_premature_visibility_gate_count=sum(bool(x['replacement_constant_hide_knots'])for x in ogate.values()))
 assert result['actual_premature_visibility_gate_count']==1355
else:
 dates={'young':(1,30,175,350,352.5),'emergence':(380,401,421,450,474),'season':(510,594,702,774,822)}[phase]
 rows={}
 for f in dates:
  S.frame_set(int(f),subframe=float(f-int(f)));bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
  authored=all_authored_world(f);visible={};max_local=0.;max_matrix=0.;max_gap=0.;max_org=0.;org_count=0;hidden_wood_zero=0;hidden_org_zero=0;visible_org_zero=0;native_org_matrix_max=0.
  for i,o in nodes.items():
   expected,gate=authored[o.name]
   if gate[0]:
    assert gate[1] and f<born[i] and i in curves and np.max(np.abs(expected[:3,:3]))<1.e-10,(f,i)
    hidden_wood_zero+=1;continue
   e=o.evaluated_get(g);assert not e.hide_render and not e.hide_viewport and f>=born[i]
   n=13 if depth[i]<=2 else 9;k=11 if depth[i]<=1 else 7
   r=cols(e.data.vertices,'co',3).reshape(n,k,3).astype('f8')
   local_gap=float(np.max(np.abs(r-sample(keys[i],f))));max_local=max(max_local,local_gap)
   assert local_gap<4.e-5,(f,i,local_gap)
   m=np.asarray(e.matrix_world,dtype='f8');want=np.eye(4)
   if i in curves:
    d,scale,loc=curves[i];q=float(np.interp(f,d,scale));want[:3,:3]*=q;want[:3,3]=[np.interp(f,d,loc[:,j])for j in range(3)]
   err=float(np.max(np.abs(m-want)));max_matrix=max(max_matrix,err);assert err<4.e-5 and float(np.max(np.abs(m-expected)))<3.e-6,(f,i,err)
   world=r@m[:3,:3].T+m[:3,3];c=world.mean(axis=1);rr=np.sqrt(np.mean(np.sum((world-c[:,None,:])**2,axis=2),axis=1))
   visible[i]=(c,rr,world)
  for i,(c,r,_)in visible.items():
   if not i:continue
   q=W[i]['parent'];assert q in visible,(f,i,q)
   p,pr,_=visible[q];t=0. if 'root toe'in nodes[i].name else W[i]['parent_station']
   gap=max(0.,float(np.linalg.norm(c[0]-at(p,t)))-float(at(pr,t)));max_gap=max(max_gap,gap)
  for kind,w,o in org.values():
   expected,gate=authored[o.name]
   if gate[0]:
    assert gate[1] and np.max(np.abs(expected[:3,:3]))<1.e-10,(f,o.name)
    hidden_org_zero+=1;continue
   e=o.evaluated_get(g);assert not e.hide_render and not e.hide_viewport
   m=np.asarray(e.matrix_world,dtype='f8');err=float(np.max(np.abs(m-expected)))
   native_org_matrix_max=max(native_org_matrix_max,err);assert err<3.e-6,(f,o.name,err)
   if np.max(np.linalg.norm(m[:3,:3],axis=0))<=1.e-10:visible_org_zero+=1;continue
   i=w['axis'];assert i in visible,(f,o.name)
   c,r,_=visible[i];err=float(np.linalg.norm(m[:3,3]-at(c,w['station'])));max_org=max(max_org,err);org_count+=1
  assert max_gap<(.0015 if f%1 else .001)and max_org<5.e-5,(f,max_gap,max_org)
  q=dict(visible_wood_axes=len(visible),actual_native_local_ring_max_coordinate_residual_m=max_local,actual_native_world_transform_max_residual=max_matrix,
   actual_supported_wood_max_gap_m=max_gap,actual_nonzero_organ_world_support_count=org_count,actual_organ_world_station_max_residual_m=max_org,actual_hidden_wood_zero_size_source_fcurve_count=hidden_wood_zero,actual_hidden_organ_zero_size_source_fcurve_count=hidden_org_zero,actual_visible_zero_size_organ_count=visible_org_zero,actual_visible_organ_matrix_to_authored_native_max_error=native_org_matrix_max)
  assert hidden_wood_zero+len(visible)==802 and hidden_org_zero+visible_org_zero+org_count==9092
  if f in (474,774):q['independent_hidden_sentinel_native_reopen']=force_actual_hidden_sentinels(f,authored)
  if f>=474:assert max_matrix<3.e-6
  if f==510:
   b=D.objects['Jacaranda V2 • seamless planted bed'];e=b.evaluated_get(g);tree=BVHTree.FromObject(b,g);inv=e.matrix_world.inverted()
   def soil(x):
    p=inv@Vector((float(x[0]),float(x[1]),3.));v=(inv.to_3x3()@Vector((0,0,-1))).normalized();hit,_,_,_=tree.ray_cast(p,v,10.)
    assert hit is not None;return float((e.matrix_world@hit).z)
   center=visible[0][0][0];bury=soil(center)-center[2];toes=[]
   for i,o in nodes.items():
    if 'root toe'not in o.name:continue
    r=visible[i][2];top=r[np.arange(len(r)),np.argmax(r[:,:,2],axis=1)]
    clear=[float(x[2])-soil(x)for x in top]
    toes.append(dict(axis=i,midroot_top_clearance_m=max(clear[2:-3]),distal_top_clearance_m=clear[-1]))
   assert len(toes)==6 and bury>.01
   assert sum(t['midroot_top_clearance_m']>.002 for t in toes)>=4 and sum(t['distal_top_clearance_m']<-.006 for t in toes)>=5
   q.update(actual_native_root_soil=dict(foot_center_burial_m=bury,actual_root_toes=toes))
  rows[str(f)]=q;print('ACTUAL JAC V3.1 NATIVE SUPPORT POSE',f,json.dumps(q),flush=True)
 result['actual_reopened_native_pose_checks']=rows
S.frame_set(entry);bpy.context.view_layer.update()
assert sha(P)==master_sha and sha(ap)==author_sha and sha(identity)==identity_sha and sha(PRE)==pre_sha and sha(NPZ)==curves_sha and sha(OLD)==OLDNPZ and cam_sha()==camera
with out.open('x')as p:p.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('INDEPENDENT PROVISIONAL JAC V3.1 NATIVE PASS',phase,out.name,flush=True)
