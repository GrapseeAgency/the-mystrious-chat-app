"""Separate provisional Jacaranda V3.3 gradual dry leaf-cohort decline, native AUTHOR source only.
Requires actual independently verified supported and first-life retimed V3.2 source.
Never write older native masters; no leaf mesh/axis/owner, flower/capsule, or camera edits.
"""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_text())
KERNEL=Path(__file__).with_name('jac_staggered_abscission_kernel.py')
KERNEL_SHA='2a981be16d3152f10e66856811af42697660e37772faec622b1137923c5fbe4b'
assert sha(KERNEL)==KERNEL_SHA
sys.path.insert(0,str(KERNEL.parent))
import jac_staggered_abscission_kernel as L
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==4
OUT=Path(args[0]);master_sha,author_sha,identity_sha=args[1:]
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
assert sha(P)==master_sha and sha(AP)==author_sha and sha(IP)==identity_sha
assert OUT.parent.is_dir()and not OUT.exists()and not OUT.is_symlink()and not OUT.with_suffix('.author.json').exists()
A=read(AP);identity=read(IP)
assert A['sha256']==master_sha and A['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional'in A['status']
assert identity['clean_master_sha256']==master_sha and identity['author_receipt_sha256']==author_sha and identity['actual_private_browser_path_count']==0
assert A['summary']==dict(owned_wood_axis_count=802,real_compound_leaf_count=6128,native_flowering_cohorts=2644,native_persistent_and_green_fruit_actors=320)
assert A['structural_living_junction_revision']['exact_prior_native_master_sha256']=='99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7'
support=A['supported_juvenile_emergence_revision'];crop=A['first_displayed_reproductive_crop_revision']
assert support['actual_organ_native_parent_bindings']==9092 and support['all_existing_native_absolute_wood_key_payloads_byte_identical_count']==31427
assert crop['actual_native_capsule_pairs']==160 and crop['original_prior_unshown_dry_crop_actors_zeroed']==118 and crop['all_existing_green_actor_actions_and_meshes_unchanged'] and crop['all_existing_later_dry_runs_exact']
D=bpy.data;S=bpy.context.scene;entry=S.frame_current
assert not D.libraries and S.camera.name==A['full_profile_camera'] and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
before_objects=set(o.name for o in S.objects)
F=np.asarray(A['physical_pose_frames'],dtype='i4');assert len(F)==55 and all(x in F for w in L.WINDOWS for x in w)
def co(c):
 a=np.empty(len(c.keyframe_points)*2,dtype='f4');c.keyframe_points.foreach_get('co',a);return a.reshape(-1,2)
def action(o):assert o.animation_data and o.animation_data.action;return o.animation_data.action
def fc(o,p,j):
 f=action(o).fcurves.find(p,index=j);assert f is not None,(o.name,p,j);return f
def act_sig(o,except_paths=()):
 rows=[]
 for f in sorted(action(o).fcurves,key=lambda c:(c.data_path,c.array_index)):
  if f.data_path in except_paths:continue
  rows.append((f.data_path,f.array_index,h(co(f).tobytes()),tuple(k.interpolation for k in f.keyframe_points),f.extrapolation,bool(f.mute)))
 return h(json.dumps(rows,ensure_ascii=False).encode())
def mesh_id(o):return (o.data.as_pointer(),o.data.name,len(o.data.vertices),len(o.data.edges),len(o.data.polygons),tuple(m.name for m in o.data.materials if m),o.parent.name if o.parent else None)
def camera_sig():
 rows=[]
 for o in sorted((q for q in S.objects if q.type=='CAMERA'),key=lambda q:q.name):
  vals=[]
  for d in (o,o.data):
   ac=d.animation_data.action if d.animation_data else None
   if ac:
    for f in sorted(ac.fcurves,key=lambda f:(f.data_path,f.array_index)):vals.append((f.data_path,f.array_index,h(co(f).tobytes()),tuple(k.interpolation for k in f.keyframe_points)))
  rows.append((o.name,vals))
 return rows
cams=camera_sig()
nodes={w['id']:D.objects[w['native_object']]for w in A['stable_axis_history']}
assert len(nodes)==802
other={}
for k in ('flower_anchor_witnesses','fruit_anchor_witnesses'):
 for w in A[k]:
  o=D.objects[w['name']];assert o.parent==nodes[w['axis']];other[o.name]=(act_sig(o),mesh_id(o))
assert len(other)==2964
wood={o.name:act_sig(o)for o in nodes.values()}
rows=[];leaves={}
for w in A['leaf_anchor_witnesses']:
 o=D.objects[w['name']];i=w['axis'];assert o.parent==nodes[i] and o.parent_type=='OBJECT'
 assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4')) and o.type=='MESH'and not o.modifiers and not o.constraints
 vals={}
 for path in ('scale','rotation_euler'):
  v=[fc(o,path,j)for j in range(3)]
  assert all(np.array_equal(co(f)[:,0],F)and all(k.interpolation=='LINEAR'for k in f.keyframe_points)for f in v)
  vals[path]=np.column_stack([co(f)[:,1]for f in v])
 gate=co(fc(o,'hide_render',0));assert np.array_equal(gate,co(fc(o,'hide_viewport',0)))
 assert all(k.interpolation=='CONSTANT'for p in ('hide_render','hide_viewport')for k in fc(o,p,0).keyframe_points)
 r=dict(name=o.name,axis=i,station=w['station'],first=w['first'],dates=F,scale=vals['scale'],rotation=vals['rotation_euler'])
 rows.append(r);leaves[o.name]=(w,o,gate,mesh_id(o),act_sig(o,('scale','rotation_euler','hide_render','hide_viewport')))
assert len(rows)==6128==len(leaves)
plan=L.windows_plan(rows);dates=np.arange(1,841,dtype='f8')
oldtotal=np.zeros(len(dates));newtotal=np.zeros(len(dates));oldvis=np.zeros(len(dates),dtype='i4');newvis=np.zeros(len(dates),dtype='i4')
extra=0;gate_changes=0;preserved=0
def replace_curve(o,path,j,points,interpolation):
 ac=action(o);old=fc(o,path,j);group=old.group.name if old.group else '';ex=old.extrapolation;mute=bool(old.mute);assert not mute
 ac.fcurves.remove(old)
 q=ac.fcurves.new(path,index=j,action_group=group);q.extrapolation=ex
 v=np.asarray(points,dtype='f4');q.keyframe_points.add(len(v));q.keyframe_points.foreach_set('co',v.reshape(-1))
 for k in q.keyframe_points:k.interpolation=interpolation
 q.update();assert np.array_equal(co(q),v)
for row in rows:
 w,o,oldgate,msh,old_other=leaves[row['name']]
 d,sc,rotation=L.leaf_trajectory(row,plan[row['name']])
 newgate=L.visibility_points(d,sc,A['stable_axis_history'][w['axis']]['born'],oldgate)
 for i in range(3):
  replace_curve(o,'scale',i,np.column_stack((d,sc[:,i])),'LINEAR')
  replace_curve(o,'rotation_euler',i,np.column_stack((d,rotation[:,i])),'LINEAR')
 if not np.array_equal(np.asarray(newgate,dtype='f4'),oldgate):
  replace_curve(o,'hide_render',0,newgate,'CONSTANT');replace_curve(o,'hide_viewport',0,newgate,'CONSTANT');gate_changes+=1
 assert mesh_id(o)==msh and act_sig(o,('scale','rotation_euler','hide_render','hide_viewport'))==old_other and o.parent==nodes[w['axis']]
 extra+=len(d)-len(F)
 for j,f in enumerate(F):
  if not any(lo<f<hi for lo,hi in L.WINDOWS):
   k=int(np.flatnonzero(d==f)[0]);assert np.array_equal(sc[k],row['scale'][j])and np.array_equal(rotation[k],row['rotation'][j]);preserved+=1
 oldmax=np.max(L.interp_dates(F,row['scale'],dates),axis=1);newmax=np.max(L.interp_dates(d,sc,dates),axis=1)
 oldtotal+=oldmax;newtotal+=newmax;oldvis+=(oldmax>.06);newvis+=(newmax>.06)
assert before_objects==set(o.name for o in S.objects)
for name,old in other.items():
 o=D.objects[name];assert (act_sig(o),mesh_id(o))==old
assert all(act_sig(D.objects[n])==v for n,v in wood.items()) and camera_sig()==cams
comparison={}
for a,b in L.WINDOWS:
 old=oldtotal[a-1:b];new=newtotal[a-1:b];assert old[0]==new[0]and old[-1]==new[-1]
 old_drop=float(np.max(-np.diff(old)));new_drop=float(np.max(-np.diff(new)))
 assert new_drop<old_drop*.70,(a,b,old_drop,new_drop)
 comparison[str(a)+'-'+str(b)]=dict(exact_wet_endpoint_aggregate=float(new[0]),exact_dry_endpoint_aggregate=float(new[-1]),old_max_single_frame_aggregate_decline=old_drop,new_max_single_frame_aggregate_decline=new_drop)
assert oldtotal[473]/oldtotal[450]<.20 and .40<newtotal[473]/newtotal[450]<.85
assert newtotal[509]==oldtotal[509] and newtotal[773]==oldtotal[773]
selected={}
for f in (451,462,474,486,498,510,594,666,714,726,738,750,762,774,822):
 selected[str(f)]=dict(prior_native_local_leaf_aggregate=float(oldtotal[f-1]),new_native_local_leaf_aggregate=float(newtotal[f-1]),prior_leaf_actor_scale_gt_06=int(oldvis[f-1]),new_leaf_actor_scale_gt_06=int(newvis[f-1]))
S.frame_set(entry);bpy.context.view_layer.update()
assert before_objects==set(o.name for o in S.objects)and camera_sig()==cams and sha(P)==master_sha and sha(AP)==author_sha and sha(IP)==identity_sha and sha(KERNEL)==KERNEL_SHA
rev=dict(revision='Provisional Jacaranda V3.3 staggered dry-season leaf cohorts and native local turgor decline',
 exact_supported_first_life_predecessor_master_sha256=master_sha,exact_supported_first_life_predecessor_author_sha256=author_sha,
 exact_neutral_identity_sha256=identity_sha,exact_leaf_decline_kernel_sha256=KERNEL_SHA,existing_actual_leaf_actor_count=6128,
 existing_leaf_native_mesh_ids_and_parent_bindings_unchanged=True,existing_leaf_location_action_signatures_unchanged=True,
 all_existing_native_wood_action_signatures_unchanged_count=802,all_existing_native_flower_and_current_crop_action_mesh_parent_signatures_unchanged_count=2964,
 existing_scene_actor_ids_and_camera_actions_unchanged=True,
 actual_native_local_scale_and_rotation_source_knots_preserved_outside_dry_windows=preserved,new_sparse_individual_leaf_dates=extra,
 actual_modified_leaf_visibility_gate_count=gate_changes,actual_source_decline_window_metrics=comparison,actual_source_selected_frame_local_scale_metrics=selected,
 scope='Exact actual native leaf action source adjustment after actual first-life supported source. Preserve original wet-to-dry endpoint poses, all real local leaf morphology and ownership. Staggered whole-leaf withdrawal and subtle local wilt offsets avoid canopy-wide synchronized collapse; no actual detached leaf/litter physical simulation or changing flowers/capsules. Aggregate max-axis local scale is a source trajectory diagnostic, not optical leaf area. Separate independent native reopen and fixed whole-tree camera native visual slice required.')
A['gradual_dry_leaf_decline_revision']=rev;A['status']+=' V3.3 staggered dry leaf decline';A['master']=OUT.name
D.texts.new('Native staggered dry-season leaf cohort provenance').write(json.dumps(rev,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=False)
A['sha256']=sha(OUT);A['nbytes']=OUT.stat().st_size
with OUT.with_suffix('.author.json').open('x')as f:f.write(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
print('EXACT PROVISIONAL JAC V3.3 LEAF COHORT AUTHOR',A['sha256'],A['nbytes'],json.dumps(rev,ensure_ascii=False),flush=True)
