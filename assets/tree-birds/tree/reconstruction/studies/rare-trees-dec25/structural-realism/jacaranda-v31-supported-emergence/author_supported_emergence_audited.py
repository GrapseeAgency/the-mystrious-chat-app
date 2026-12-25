"""Additive provisional Jacaranda V3.1 supported juvenile emergence.
Apply only the eventual verified actual pure V3.1 branch-transform/owner plan to
the exact actual stock-reopened V3. Keep unchanged native KeyBlock payloads, original
organ local actions/meshes, camera/clock, true adult FCurve/depsgraph matrices.
No render, no source overwrite. Root separately reviews actual pure output pins.
"""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
from mathutils import Matrix,Vector,Euler
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def hs(a):return hashlib.sha256(a).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def cols(seq,attr,n):
 a=np.empty(len(seq)*n,dtype='f4');seq.foreach_get(attr,a);return a.reshape(len(seq),n)
def coords(fc):return cols(fc.keyframe_points,'co',2)
def act(o):assert o.animation_data and o.animation_data.action;return o.animation_data.action
def curve(o,path,idx):return act(o).fcurves.find(path,index=idx)
def action_fingerprint(o,excluded):
 rows=[]
 for fc in sorted(act(o).fcurves,key=lambda x:(x.data_path,x.array_index)):
  if fc.data_path in excluded:continue
  rows.append((fc.data_path,fc.array_index,coords(fc).tobytes().hex(),tuple(k.interpolation for k in fc.keyframe_points)))
 return hs(json.dumps(rows,ensure_ascii=False).encode())
def mesh_identity(o):
 return (o.data.as_pointer(),o.data.name,len(o.data.vertices),len(o.data.edges),len(o.data.polygons),tuple(m.name for m in o.data.materials if m))
def create_fc(o,path,idx,points,interp):
 ac=act(o);assert ac.fcurves.find(path,index=idx)is None
 fc=ac.fcurves.new(path,index=idx);fc.keyframe_points.add(len(points))
 data=np.asarray(points,dtype='f4');assert data.shape==(len(points),2)and np.isfinite(data).all()
 fc.keyframe_points.foreach_set('co',data.reshape(-1))
 for k in fc.keyframe_points:k.interpolation=interp
 fc.update();assert np.array_equal(coords(fc),data)
 return fc
def replace_gate(o,points):
 assert len(points)>=1 and int(points[0][0])==1
 for path in ('hide_render','hide_viewport'):
  ac=act(o);old=ac.fcurves.find(path,index=0);assert old is not None
  ac.fcurves.remove(old);create_fc(o,path,0,points,'CONSTANT')
MASTER='ffccd2e16132754516d596684e26619b93ca3931b4434980eb7c567f0c10255f'
AUTHOR='965c6144f57c91de20395476b50e6e3a07f470dcbe6ba601ec972a36c0ca1220'
IDENTITY='822877b23f4b56f35e5c51e393ab6e5a0b1621804045b443920964a34a8f806b'
KEYS_RECEIPT='a74fe73854e3dbe470a8a0e1bdf0d6930a952d50b08dcb09a3fbd72d935d93e6'
ARRAYS='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'
PURE='44f51eb5928616b30caafd4b8ea46c127c931833ba62917a39463a3edae55638'
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==5
OUT=Path(args[0]);PRE=Path(args[1]);PRE_SHA=args[2];CURVES_SHA=args[3];OLD_ARRAYS=Path(args[4])
P=Path(bpy.data.filepath);ap=P.with_suffix('.author.json')
assert sha(P)==MASTER and sha(ap)==AUTHOR
assert sha(P.parent/'neutral-factory-ui-identity-proof.json')==IDENTITY
assert sha(P.parent/'independent-stock-v3-keys-attempt1/native-v3-keys-reopen.json')==KEYS_RECEIPT
assert sha(OLD_ARRAYS)==ARRAYS and sha(PRE)==PRE_SHA
R=read(PRE);ARCHIVE=PRE.parent/'jacaranda-v31-actual-emergence-transform-curves.npz'
assert sha(ARCHIVE)==CURVES_SHA==R['actual_transform_archive_sha256'] and ARCHIVE.stat().st_size==R['actual_transform_archive_bytes']
assert R['source_script_sha256']==PURE and R['prior_master_sha256']==MASTER and R['prior_author_sha256']==AUTHOR and R['prior_exact_corrected_key_archive_sha256']==ARRAYS
assert R['prior_exact_structural_precompute_sha256']=='a6bc4f3fa039b6a07222d037288b82edcb20cbf16b9f4e4ffca3c9ed9a74acf9'
assert R['prior_exact_clean_identity_sha256']==IDENTITY and R['prior_hidden_parent_axisframes']==577
assert R['species_specific_exact_mature_handoff_frame']==474
assert R['corrected_native_object_transform_axes']==795 and len(R['axis_curves'])==795
assert R['actual_float32_transform_knots']==sum(len(x['dates'])for x in R['axis_curves'])
assert R['age_delay_axis_count']==sum(x['supported_zero_size_birth_frame']>x['prior_born_frame']for x in R['axis_curves'])
assert R['integer_frame_check']['max_native_axis_seat_gap_m']<.001 and not R['integer_frame_check']['unsupported_parent_axes']
assert R['midpoint_frame_check']['max_native_axis_seat_gap_m']<.004 and not R['midpoint_frame_check']['unsupported_parent_axes']
assert R['organ_actors_to_bind_to_actual_wood']==9092 and len(R['organ_parent_and_gate_plan'])==9092
assert R['organs_needing_premature_visibility_gate_change']==sum(bool(x['replacement_constant_hide_knots'])for x in R['organ_parent_and_gate_plan'])
assert R['maximum_pure_organ_world_seat_residual_m']<5.e-5 and R['all_mature_integer_transforms_identity'] and R['all_prior_native_shape_keys_retained']==31427
assert R['all_native_local_organ_meshes_and_action_location_scale_retained']
assert OUT.parent.is_dir()and not OUT.exists()and not OUT.is_symlink()and not OUT.with_suffix('.author.json').exists()
A=read(ap);assert A['sha256']==MASTER and A['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional'in A['status']
D=bpy.data;S=bpy.context.scene;entry=S.frame_current;original_scene_names=set(o.name for o in S.objects)
assert not D.libraries and len(S.objects)==9914 and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
assert S.camera.name==A['full_profile_camera']
def camera_signature():
 rows=[]
 for o in sorted((x for x in S.objects if x.type=='CAMERA'),key=lambda q:q.name):
  vals=[]
  for d in (o,o.data):
   ac=d.animation_data.action if d.animation_data else None
   if ac:
    for f in sorted(ac.fcurves,key=lambda f:(f.data_path,f.array_index)):
     vals.append((f.data_path,f.array_index,coords(f).tobytes().hex(),tuple(k.interpolation for k in f.keyframe_points)))
  rows.append((o.name,o.data.name,tuple(vals)))
 assert len(rows)==6
 return hs(json.dumps(rows,ensure_ascii=False).encode())
camera=camera_signature();assert camera==A['structural_living_junction_revision']['camera_native_action_sha256']=='b453ee755c3f10fee1b7e2466aeb6d9c606587a8d092da0f00fe2faf05ce4f6b'
W=A['stable_axis_history'];assert len(W)==802
nodes={};depth={};total=0;retained_keys={};source_meshes={};source_actions={}
with np.load(OLD_ARRAYS,allow_pickle=False)as z:
 for i,w in enumerate(W):
  assert w['id']==i;depth[i]=0 if i==0 else depth[w['parent']]+1
  o=D.objects[w['native_object']];assert o.type=='MESH'and o.parent is None and not o.modifiers and not o.constraints
  assert o.data.shape_keys and not o.data.shape_keys.use_relative
  assert int(o['Parent axis ID'])==(w['parent'] if i else -1) and abs(float(o['Fixed parent material station'])-w['parent_station'])<2.e-7
  a=z['axis_%04d_dates'%i];v=z['axis_%04d_rings'%i];kb=o.data.shape_keys.key_blocks
  assert len(kb)==len(a) and len(o.data.vertices)==v.shape[1]*v.shape[2]
  for j,k in enumerate(kb):
   assert cols(k.data,'co',3).tobytes()==v[j].tobytes()
  assert cols(o.data.vertices,'co',3).tobytes()==v[0].tobytes()
  fc=o.data.shape_keys.animation_data.action.fcurves.find('eval_time')
  assert np.array_equal(coords(fc)[:,0],a) and all(k.interpolation=='LINEAR'for k in fc.keyframe_points)
  retained_keys[i]=dict(shape_name=o.data.shape_keys.name,action_name=o.data.shape_keys.animation_data.action.name,
   blocks=[(k.name,hs(cols(k.data,'co',3).tobytes()))for k in kb],eval_time_knots_sha256=hs(coords(fc).tobytes()))
  source_meshes[o.name]=mesh_identity(o);source_actions[o.name]=action_fingerprint(o,{'hide_render','hide_viewport','location','scale'})
  assert action_fingerprint(o,set()) and all(curve(o,transform,j)is None for transform in ('location','scale','rotation_euler')for j in range(3))
  assert np.max(np.abs(np.asarray(o.matrix_world,dtype='f8')-np.eye(4)))<1.e-6
  nodes[i]=o;total+=len(kb)
assert total==31427
orgs={v['name']:(v,D.objects[v['name']])for key in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses')for v in A[key]}
assert len(orgs)==9092
for name,(w,o)in orgs.items():
 assert o.type=='MESH'and not o.modifiers and not o.constraints and o.parent is None
 source_meshes[name]=mesh_identity(o);source_actions[name]=action_fingerprint(o,{'hide_render','hide_viewport'})
# Exact actual native action-derived matrix at the requested source date.
# Blender can leave excluded (hide_viewport) Object transforms stale; compare
# real FCurve-authored poses for EVERY actor, including zero-size hidden
# organs. All visible matrices additionally compared directly in depsgraph.
# Pure source proof and actual native source require tracked wood and organ actors XYZ Euler,
# identity delta transforms and parent inverse. Recheck in actual native.
tracked=list(nodes.values())+[v[1]for v in orgs.values()]
kind_of={x['name']:kind for kind,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]for x in A[key]}
for o in tracked:
 assert o.rotation_mode=='XYZ' and np.array_equal(np.asarray(o.delta_location),[0.,0.,0.])
 assert np.array_equal(np.asarray(o.delta_scale),[1.,1.,1.]) and np.array_equal(np.asarray(o.delta_rotation_euler),[0.,0.,0.])
 assert np.array_equal(np.asarray(o.delta_rotation_quaternion),[1.,0.,0.,0.])
 assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4'))
def fvalue(o,path,j,f,fallback):
 c=curve(o,path,j)
 if c is None:return float(fallback)
 assert not c.mute and c.is_valid and c.driver is None
 return float(c.evaluate(float(f)))
def local_from_native_action(o,f):
 p=[fvalue(o,'location',j,f,o.location[j])for j in range(3)]
 r=[fvalue(o,'rotation_euler',j,f,o.rotation_euler[j])for j in range(3)]
 g=[fvalue(o,'scale',j,f,o.scale[j])for j in range(3)]
 assert all(np.isfinite(p))and all(np.isfinite(r))and all(np.isfinite(g))
 return Matrix.Translation(Vector(p)) @ Euler(r,'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((*g,1.))
def current_visibility(o,f):
 r=curve(o,'hide_render',0);v=curve(o,'hide_viewport',0)
 assert r is not None and v is not None and not r.mute and not v.mute
 a=(r.evaluate(float(f))>=.5,v.evaluate(float(f))>=.5)
 assert a[0]==a[1],o.name
 return a
def authored_worlds(f):
 local={o.name:local_from_native_action(o,f)for o in tracked};out={}
 for o in tracked:
  m=local[o.name]
  if o.parent is not None:
   assert o.parent.parent is None and o.parent_type=='OBJECT'
   m=local[o.parent.name] @ o.matrix_parent_inverse @ m
  a=np.asarray(m,dtype='f4').reshape(-1);r,v=current_visibility(o,f)
  out[o.name]=(a,bool(r),bool(v))
 return out
def maxdiff(a,b):return float(np.max(np.abs(np.asarray(a,dtype='f8')-np.asarray(b,dtype='f8'))))
def hidden_sentinel_native_check(f,expected,hidden_names):
 # All hidden actor matrices were derived from their actual authored native
 # action channels and all must be zero-size. Force actual viewport transform
 # evaluation of a stratified small sentinel set (including the exact failed
 # flower) without touching render visibility, geometry, or original FCurves.
 sent=[]
 for k in ('leaf','flower','fruit'):
  group=[n for n in hidden_names if kind_of.get(n)==k]
  if group:sent.extend((group[0],group[-1])if len(group)>1 else group)
 witness_name='Bloom 0000 • axis 009 attached'
 if witness_name in hidden_names:sent.append(witness_name)
 sent=list(dict.fromkeys(sent))
 if not sent:return {},0.
 saved=[];actual={};worst=0.
 try:
  for n in sent:
   o=D.objects[n];q=curve(o,'hide_viewport',0)
   assert q and not q.mute and q.evaluate(float(f))>=.5
   assert expected[n][1] and expected[n][2]
   saved.append((o,q,bool(q.mute)))
   q.mute=True;o.hide_viewport=False;o.update_tag(refresh={'OBJECT'})
  # Change source date and return, forcing native evaluation of the temporarily
  # viewport-included sentinels. Render hide channels stay untouched.
  S.frame_set(int(f)-1);S.frame_set(int(f));bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
  for n in sent:
   o=D.objects[n];e=o.evaluated_get(g)
   mat=np.asarray(e.matrix_world,dtype='f4').reshape(-1);err=maxdiff(mat,expected[n][0]);worst=max(worst,err)
   assert err<3.e-6 and bool(e.hide_render) is True and bool(e.hide_viewport) is False,(f,n,err)
   actual[n]=mat
 finally:
  for o,q,old_mute in saved:
   o.hide_viewport=True;q.mute=old_mute;o.update_tag(refresh={'OBJECT'})
  S.frame_set(int(f)-1);S.frame_set(int(f));bpy.context.view_layer.update()
  for o,q,old_mute in saved:
   assert bool(q.mute)==old_mute and current_visibility(o,f)==(True,True) and bool(o.hide_viewport) and bool(o.hide_render),o.name
 return actual,worst
def adult_pose(f):
 S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 expected=authored_worlds(f);evaluated={};hidden=[];native_err=0.
 for o in tracked:
  m,r,v=expected[o.name]
  if v:
   # Genuine hidden native pose is zero world scale at every adult audit date;
   # never excuse a finite hidden geometry or compare a stale matrix cache.
   assert r and np.max(np.abs(m.reshape(4,4)[:3,:3]))<1.e-10,(f,o.name)
   hidden.append(o.name);continue
  e=o.evaluated_get(g);actual=np.asarray(e.matrix_world,dtype='f4').reshape(-1)
  err=maxdiff(actual,m);native_err=max(native_err,err)
  assert err<3.e-6 and (bool(e.hide_render),bool(e.hide_viewport))==(r,v),(f,o.name,err)
  evaluated[o.name]=actual
 sent,serr=hidden_sentinel_native_check(f,expected,hidden)
 print('ACTUAL ADULT ACTION AND VIEWPORT SENTINEL GATE',f,len(evaluated),len(hidden),len(sent),native_err,serr,flush=True)
 return expected,evaluated,sent,dict(visible_native_matrices=len(evaluated),hidden_zero_scale_authored_native_matrices=len(hidden),forced_hidden_native_matrices=len(sent),max_visible_depsgraph_to_native_action_error=native_err,max_forced_hidden_depsgraph_to_native_action_error=serr)
before={f:adult_pose(f)for f in (474,510,774)}
BIRTH={i:w['born']for i,w in enumerate(W)}
planned={row['axis']:row for row in R['axis_curves']};assert len(planned)==795
assert set(planned)=={i for i in nodes if i and 'root toe'not in nodes[i].name}
with np.load(ARCHIVE,allow_pickle=False)as z:
 assert set(z.files)=={k for i in planned for k in ('axis_%04d_dates'%i,'axis_%04d_uniform_scale'%i,'axis_%04d_location'%i)}
 for i,row in planned.items():
  o=nodes[i];w=W[i];assert row['parent']==w['parent']and row['prior_born_frame']==w['born']
  f=z['axis_%04d_dates'%i];g=z['axis_%04d_uniform_scale'%i];v=z['axis_%04d_location'%i]
  assert f.tolist()==row['dates'] and len(f)==len(g)==len(v)
  assert hs(g.tobytes())==row['actual_float32_scales_sha256'] and hs(v.tobytes())==row['actual_float32_locations_sha256']
  b=int(row['supported_zero_size_birth_frame']);assert f[0]==1 and f[1]==b and f[-2]==474 and f[-1]==840
  assert b>=w['born'] and b>BIRTH[w['parent']] and b<=468
  assert np.all(g>=0.)and g[0]==g[1]==0. and g[-2]==g[-1]==1. and np.all(v[-2:]==0.)
  for j in range(3):
   create_fc(o,'location',j,np.column_stack((f,v[:,j])),'LINEAR')
   create_fc(o,'scale',j,np.column_stack((f,g)),'LINEAR')
  old=coords(curve(o,'hide_render',0));assert int(old[-1,0])==w['born']or(w['born']==1 and old[-1,1]==0.)
  replace_gate(o,[(1,1.),(b,0.)])
  BIRTH[i]=b;w['prior_v3_native_born_frame']=w['born'];w['born']=b
  o['First emergence native frame']=b
  assert action_fingerprint(o,{'hide_render','hide_viewport','location','scale'})==source_actions[o.name]
print('EXACT NATIVE BRANCH TRANSFORM KNOTS',len(planned),sum(len(x['dates'])for x in planned.values()),flush=True)
changed=0
assert len(R['organ_parent_and_gate_plan'])==9092
assert set(x['name']for x in R['organ_parent_and_gate_plan'])==set(orgs)
for row in R['organ_parent_and_gate_plan']:
 w,o=orgs[row['name']];i=row['axis'];assert i==w['axis'] and o.parent is None
 old=coords(curve(o,'hide_render',0));assert hs(old.tobytes())==row['old_render_visibility_key_sha256']
 assert np.array_equal(old,coords(curve(o,'hide_viewport',0)))
 # Native parenting of this existing exact local actor to its real fixed
 # material axis; no parenting to an invented mesh/rig. Uniform parent
 # scale grows the existing organ world geometry from zero with wood.
 o.parent=nodes[i];o.parent_type='OBJECT';o.matrix_parent_inverse=Matrix.Identity(4)
 gate=row['replacement_constant_hide_knots']
 if gate:replace_gate(o,gate);changed+=1
 assert o.parent==nodes[i] and np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4'))
 assert source_meshes[o.name]==mesh_identity(o) and source_actions[o.name]==action_fingerprint(o,{'hide_render','hide_viewport'})
assert changed==R['organs_needing_premature_visibility_gate_change']
assert all(row['kind']==kind_of[row['name']]for row in R['organ_parent_and_gate_plan'])
print('ACTUAL NATIVE ORGAN PARENT BINDINGS',len(orgs),changed,flush=True)
# Adult matrices and visibility from actual native evaluation, not merely
# inherited numeric estimates. Identity of retained scene/key mesh/actions
# checked directly before and after native object-level authoring.
worst=0.;exact_world_rows=0;actual_visible_worst=0.;actual_hidden_forced_worst=0.;adult_witness={}
for f,(q0,ev0,hs0,detail0)in before.items():
 q,ev,hs1,detail=adult_pose(f);assert set(q)==set(q0)and set(ev)==set(ev0)and set(hs1)==set(hs0)
 for n,(m,r,v)in q0.items():
  nmat,nr,nv=q[n];err=maxdiff(m,nmat);worst=max(worst,err)
  assert err<3.e-6 and (r,v)==(nr,nv),(f,n,err)
  exact_world_rows+=int(np.array_equal(m,nmat))
 for n,m in ev0.items():
  err=maxdiff(m,ev[n]);actual_visible_worst=max(actual_visible_worst,err);assert err<3.e-6,(f,n,err)
 for n,m in hs0.items():
  err=maxdiff(m,hs1[n]);actual_hidden_forced_worst=max(actual_hidden_forced_worst,err);assert err<3.e-6,(f,n,err)
 adult_witness[str(f)]=dict(before=detail0,after=detail,matched_visible_native_rows=len(ev),matched_forced_hidden_native_rows=len(hs1),matched_all_native_action_world_rows=len(q))
assert set(o.name for o in S.objects)==original_scene_names and len(S.objects)==9914 and camera_signature()==camera and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
assert exact_world_rows==3*(802+9092) and worst==0.
for i,o in nodes.items():
 m=retained_keys[i];kb=o.data.shape_keys.key_blocks
 assert (o.data.shape_keys.name,o.data.shape_keys.animation_data.action.name)==(m['shape_name'],m['action_name'])
 assert [(k.name,hs(cols(k.data,'co',3).tobytes()))for k in kb]==m['blocks']
 assert hs(coords(o.data.shape_keys.animation_data.action.fcurves.find('eval_time')).tobytes())==m['eval_time_knots_sha256']
 assert mesh_identity(o)==source_meshes[o.name]
# One native actual juvenile date pair checked against true evaluated world
# rings. The full integer/midpoint independent native reread is separate.
def actual_pose(f):
 S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 rows={}
 for i,o in nodes.items():
  e=o.evaluated_get(g)
  if current_visibility(o,f)[0]:continue
  assert not e.hide_render and not e.hide_viewport
  n=13 if depth[i]<=2 else 9;k=11 if depth[i]<=1 else 7
  r=cols(e.data.vertices,'co',3).reshape(n,k,3).astype('f8')
  m=np.asarray(e.matrix_world,dtype='f8');r=r@m[:3,:3].T+m[:3,3]
  c=r.mean(axis=1);rr=np.sqrt(np.mean(np.sum((r-c[:,None,:])**2,axis=2),axis=1));rows[i]=(c,rr)
 gap_max=0.;count=0
 for i,(c,rr)in rows.items():
  if i==0:continue
  w=W[i];q=w['parent'];assert q in rows
  c1,r1=rows[q];t=0. if 'root toe'in nodes[i].name else w['parent_station']
  u=t*(len(c1)-1);j=min(len(c1)-2,int(u));p=c1[j]*(1-(u-j))+c1[j+1]*(u-j);pr=r1[j]*(1-(u-j))+r1[j+1]*(u-j)
  gap=max(0.,float(np.linalg.norm(c[0]-p))-float(pr));gap_max=max(gap_max,gap);count+=1
 organ_count=0;organ_res=0.
 for n,(w,o)in orgs.items():
  if current_visibility(o,f)[0]:continue
  e=o.evaluated_get(g);assert not e.hide_render and not e.hide_viewport;m=np.asarray(e.matrix_world,dtype='f8')
  if np.max(np.linalg.norm(m[:3,:3],axis=0))<=1.e-10:continue
  i=w['axis'];assert i in rows,(f,n);c,_=rows[i]
  u=w['station']*(len(c)-1);j=min(len(c)-2,int(u));p=c[j]*(1-(u-j))+c[j+1]*(u-j)
  organ_res=max(organ_res,float(np.linalg.norm(m[:3,3]-p)));organ_count+=1
 assert gap_max<.001 and organ_res<5.e-5,(f,gap_max,organ_res)
 return dict(actual_visible_wood_axes_checked=count,actual_world_parent_gap_m=gap_max,actual_nonzero_organ_occurrences=organ_count,actual_world_organ_seat_residual_m=organ_res)
pilot={str(f):actual_pose(f)for f in (30,350,421)}
S.frame_set(entry);bpy.context.view_layer.update()
assert sha(P)==MASTER and sha(ap)==AUTHOR and sha(PRE)==PRE_SHA and sha(ARCHIVE)==CURVES_SHA and sha(OLD_ARRAYS)==ARRAYS
revision=dict(revision='V3.1 Provisional Jacaranda supported juvenile emergence and dependency-graph-correct native audit',exact_prior_v3_master_sha256=MASTER,exact_prior_v3_author_sha256=AUTHOR,
 exact_prior_v3_keys_reopen_sha256=KEYS_RECEIPT,exact_pure_precompute_receipt_sha256=PRE_SHA,exact_transform_archive_sha256=CURVES_SHA,
 all_existing_native_absolute_wood_key_payloads_byte_identical_count=total,all_existing_scene_mesh_actor_identities_retained=True,
 species_specific_exact_mature_handoff_frame=474,native_actual_support_binding_corrections=len(planned),native_actual_wood_action_knots=R['actual_float32_transform_knots'],delayed_actual_birth_frames_count=R['age_delay_axis_count'],
 actual_organ_native_parent_bindings=9092,actual_premature_organ_visibility_gate_corrections=changed,
 original_camera_native_action_sha256=camera,actual_adult_matrix_rows_matched=3*(802+9092),actual_adult_float32_exact_matrix_rows=exact_world_rows,
 maximum_actual_adult_world_matrix_difference=worst,maximum_actual_adult_visible_depsgraph_matrix_difference=actual_visible_worst,maximum_actual_adult_forced_hidden_depsgraph_matrix_difference=actual_hidden_forced_worst,actual_adult_native_action_and_depsgraph_witnesses=adult_witness,actual_juvenile_native_witnesses=pilot,
 original_all_organ_local_meshes_and_nonvisibility_actions_preserved=True,all_existing_scene_object_names_preserved=True,
 scope='Additive native scene author with same absolute wood geometry, updated early native object transforms and real organ parent relationships, same exact actual pure V3.1 proposal. All adult authored native action matrices and visibility compared at correct source dates, visible actual depsgraph matrices and forced hidden sentinel actual native matrices compared unchanged at original strict threshold. No source rebuild or mature clock alteration. Separate independent guarded reopen, full native motion/art visual evidence and new exact render-parent adapter review are required.')
A['supported_juvenile_emergence_revision']=revision;A['status']=A['status']+' '+revision['revision'];A['master']=OUT.name
D.texts.new('Supported juvenile emergence and inherited organ motion').write(json.dumps(revision,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=False)
A['sha256']=sha(OUT);A['nbytes']=OUT.stat().st_size
with OUT.with_suffix('.author.json').open('x')as f:f.write(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
print('EXACT NATIVE PROVISIONAL JAC V3.1 AUTHOR',A['sha256'],A['nbytes'],json.dumps(revision,ensure_ascii=False),flush=True)
