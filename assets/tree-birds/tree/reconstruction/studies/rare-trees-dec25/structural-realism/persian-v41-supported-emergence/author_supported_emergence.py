"""Additive Persian V4.1 supported juvenile emergence. Root-reviewed native AUTHOR-only.
Retain every existing wood mesh/absolute KeyBlock, organ mesh/action and camera.
Bind actual existing organs to their real supporting wood object. No render.
"""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
from mathutils import Matrix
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
MASTER='bc5db4765cee193f3cbcd136cdce977d9c70efa31a1890c18152826da1339a28'
AUTHOR='0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe'
IDENTITY='42974c94ad8272a34ee4781075536c3d73300e3d3f2dfed4ebb2ca7fd4565f2b'
KEYS_RECEIPT='8eee0f10a5286fba7bb975a2df1a293a7a2e52bd45478bfb07d63152cbe804d1'
ARRAYS='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a'
PURE='8bbb035f4c1185e6483649436643c65f6e41c13a88558d34d581ac685bcb0eb9'
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==5
OUT=Path(args[0]);PRE=Path(args[1]);PRE_SHA=args[2];CURVES_SHA=args[3];OLD_ARRAYS=Path(args[4])
P=Path(bpy.data.filepath);ap=P.with_suffix('.author.json')
assert sha(P)==MASTER and sha(ap)==AUTHOR
assert sha(P.parent/'neutral-factory-ui-identity-proof.json')==IDENTITY
assert sha(P.parent/'independent-stock-v4-keys-attempt1/native-v4-keys-reopen.json')==KEYS_RECEIPT
assert sha(OLD_ARRAYS)==ARRAYS and sha(PRE)==PRE_SHA
R=read(PRE);ARCHIVE=PRE.parent/'persian-v41-actual-emergence-transform-curves.npz'
assert sha(ARCHIVE)==CURVES_SHA==R['actual_transform_archive_sha256'] and ARCHIVE.stat().st_size==R['actual_transform_archive_bytes']
assert R['source_script_sha256']==PURE and R['prior_master_sha256']==MASTER and R['prior_author_sha256']==AUTHOR and R['prior_exact_corrected_key_archive_sha256']==ARRAYS
assert R['prior_hidden_parent_axisframes']==407 and R['prior_visible_parent_gap_axisframes_over_2mm']==849 and R['prior_premature_nonzero_organ_axisframes']==3439
assert R['corrected_native_object_transform_axes']==569 and R['actual_float32_transform_knots']==51131 and R['age_delay_axis_count']==16
assert R['integer_frame_check']['max_native_axis_seat_gap_m']==0. and not R['integer_frame_check']['unsupported_parent_axes']
assert R['midpoint_frame_check']['max_native_axis_seat_gap_m']<.001 and not R['midpoint_frame_check']['unsupported_parent_axes']
assert R['organ_actors_to_bind_to_actual_wood']==4607 and R['organs_needing_premature_visibility_gate_change']==518
assert R['maximum_pure_organ_world_seat_residual_m']<5.e-7 and R['all_mature_integer_transforms_identity']
assert OUT.parent.is_dir()and not OUT.exists()and not OUT.is_symlink()and not OUT.with_suffix('.author.json').exists()
A=read(ap);assert A['sha256']==MASTER and A['species']=='Albizia julibrissin Durazz.'
D=bpy.data;S=bpy.context.scene;entry=S.frame_current
assert not D.libraries and len(S.objects)==5203 and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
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
camera=camera_signature();assert camera==A['structural_living_junction_revision']['camera_native_action_sha256']
W=A['stable_axis_history'];assert len(W)==576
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
assert total==22731
orgs={v['name']:(v,D.objects[v['name']])for key in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses')for v in A[key]}
assert len(orgs)==4607
for name,(w,o)in orgs.items():
 assert o.type=='MESH'and not o.modifiers and not o.constraints and o.parent is None
 source_meshes[name]=mesh_identity(o);source_actions[name]=action_fingerprint(o,{'hide_render','hide_viewport'})
# Direct original native adult-world before witness before any transform or parent edits.
def adult_pose(f):
 S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 result={}
 for o in list(nodes.values())+[v[1]for v in orgs.values()]:
  e=o.evaluated_get(g);result[o.name]=(np.asarray(e.matrix_world,dtype='f4').reshape(-1),bool(e.hide_render),bool(e.hide_viewport))
 return result
before={f:adult_pose(f)for f in (451,534,738)}
BIRTH={i:w['born']for i,w in enumerate(W)}
planned={row['axis']:row for row in R['axis_curves']};assert len(planned)==569
assert set(planned)=={i for i in nodes if i and 'root toe'not in nodes[i].name}
with np.load(ARCHIVE,allow_pickle=False)as z:
 assert set(z.files)=={k for i in planned for k in ('axis_%04d_dates'%i,'axis_%04d_uniform_scale'%i,'axis_%04d_location'%i)}
 for i,row in planned.items():
  o=nodes[i];w=W[i];assert row['parent']==w['parent']and row['prior_born_frame']==w['born']
  f=z['axis_%04d_dates'%i];g=z['axis_%04d_uniform_scale'%i];v=z['axis_%04d_location'%i]
  assert f.tolist()==row['dates'] and len(f)==len(g)==len(v)
  assert hs(g.tobytes())==row['actual_float32_scales_sha256'] and hs(v.tobytes())==row['actual_float32_locations_sha256']
  b=int(row['supported_zero_size_birth_frame']);assert f[0]==1 and f[1]==b and f[-2]==451 and f[-1]==840
  assert b>=w['born'] and b>BIRTH[w['parent']] and b<=445
  assert np.all(g>=0.)and g[0]==g[1]==0. and g[-2]==g[-1]==1. and np.all(v[-2:]==0.)
  for j in range(3):
   create_fc(o,'location',j,np.column_stack((f,v[:,j])),'LINEAR')
   create_fc(o,'scale',j,np.column_stack((f,g)),'LINEAR')
  old=coords(curve(o,'hide_render',0));assert int(old[-1,0])==w['born']or(w['born']==1 and old[-1,1]==0.)
  replace_gate(o,[(1,1.),(b,0.)])
  BIRTH[i]=b;w['prior_v4_native_born_frame']=w['born'];w['born']=b
  o['First emergence native frame']=b
  assert action_fingerprint(o,{'hide_render','hide_viewport','location','scale'})==source_actions[o.name]
print('EXACT NATIVE BRANCH TRANSFORM KNOTS',len(planned),sum(len(x['dates'])for x in planned.values()),flush=True)
changed=0
assert len(R['organ_parent_and_gate_plan'])==4607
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
assert changed==518
print('ACTUAL NATIVE ORGAN PARENT BINDINGS',len(orgs),changed,flush=True)
# Adult matrices and visibility from actual native evaluation, not merely
# inherited numeric estimates. Identity of retained scene/key mesh/actions
# checked directly before and after native object-level authoring.
worst=0.;exact_world_rows=0
for f,q0 in before.items():
 q=adult_pose(f);assert set(q)==set(q0)
 for n,(m,r,v)in q0.items():
  nmat,nr,nv=q[n];err=float(np.max(np.abs(m.astype('f8')-nmat.astype('f8'))));worst=max(worst,err)
  assert err<3.e-6 and (r,v)==(nr,nv),(f,n,err)
  exact_world_rows+=int(np.array_equal(m,nmat))
assert len(S.objects)==5203 and camera_signature()==camera and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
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
  if o.hide_render:continue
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
  if o.hide_render:continue
  e=o.evaluated_get(g);m=np.asarray(e.matrix_world,dtype='f8')
  if np.max(np.linalg.norm(m[:3,:3],axis=0))<=1.e-10:continue
  i=w['axis'];assert i in rows,(f,n);c,_=rows[i]
  u=w['station']*(len(c)-1);j=min(len(c)-2,int(u));p=c[j]*(1-(u-j))+c[j+1]*(u-j)
  organ_res=max(organ_res,float(np.linalg.norm(m[:3,3]-p)));organ_count+=1
 assert gap_max<.001 and organ_res<5.e-5,(f,gap_max,organ_res)
 return dict(actual_visible_wood_axes_checked=count,actual_world_parent_gap_m=gap_max,actual_nonzero_organ_occurrences=organ_count,actual_world_organ_seat_residual_m=organ_res)
pilot={str(f):actual_pose(f)for f in (30,350,421)}
S.frame_set(entry);bpy.context.view_layer.update()
assert sha(P)==MASTER and sha(ap)==AUTHOR and sha(PRE)==PRE_SHA and sha(ARCHIVE)==CURVES_SHA and sha(OLD_ARRAYS)==ARRAYS
revision=dict(revision='V4.1 Supported juvenile emergence and real organ growth inheritance',exact_prior_v4_master_sha256=MASTER,exact_prior_v4_author_sha256=AUTHOR,
 exact_prior_v4_keys_reopen_sha256=KEYS_RECEIPT,exact_pure_precompute_receipt_sha256=PRE_SHA,exact_transform_archive_sha256=CURVES_SHA,
 all_existing_native_absolute_wood_key_payloads_byte_identical_count=total,all_existing_scene_mesh_actor_identities_retained=True,
 native_actual_support_binding_corrections=len(planned),native_actual_wood_action_knots=51131,delayed_actual_birth_frames_count=16,
 actual_organ_native_parent_bindings=4607,actual_premature_organ_visibility_gate_corrections=changed,
 original_camera_native_action_sha256=camera,actual_adult_matrix_rows_matched=3*(576+4607),actual_adult_float32_exact_matrix_rows=exact_world_rows,
 maximum_actual_adult_world_matrix_difference=worst,actual_juvenile_native_witnesses=pilot,
 scope='Additive native scene author with same absolute wood geometry, updated early native object transforms and real organ parent relationships, no source rebuild or mature clock alteration. Separate independent guarded reopen, full native motion/art visual evidence and new exact render-parent adapter review are required.')
A['supported_juvenile_emergence_revision']=revision;A['status']=A['status']+' '+revision['revision'];A['master']=OUT.name
D.texts.new('Supported juvenile emergence and inherited organ motion').write(json.dumps(revision,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=False)
A['sha256']=sha(OUT);A['nbytes']=OUT.stat().st_size
with OUT.with_suffix('.author.json').open('x')as f:f.write(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
print('EXACT NATIVE PERSIAN V4.1 AUTHOR',A['sha256'],A['nbytes'],json.dumps(revision,ensure_ascii=False),flush=True)
