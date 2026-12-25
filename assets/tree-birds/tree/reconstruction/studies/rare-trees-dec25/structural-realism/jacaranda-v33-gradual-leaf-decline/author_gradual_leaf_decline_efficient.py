"""Separate provisional Jacaranda V3.3 exact efficient native AUTHOR variant after actual compressed-save wall timeout.
Actual supported V3.2 first-life native source with both independently passed stock phases and exact native leaf+owner source replay.
Never write earlier masters or failed attempt. Grow original FCurve point collections in place and validate all actual native values. Retain the original compressed native save and unchanged 512 MiB file cap; no leaf mesh/axis/owner, flower/capsule, or camera edits.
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
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==5
OUT=Path(args[0]);leaf_stock_sha,crop_stock_sha=args[1:3];PWC=Path(args[3]);FORE=Path(args[4])
master_sha='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
author_sha='5b69a6c440b57d015897ec11518b4718c798f8bf2fc5799ddc3141cb6e25678b'
identity_sha='3eb5a98f4387407bf01d5874b012cd6a92d11e8a8b997f39e8fe2ad2228b1658'
assert sha(PWC)=='3a28609bf75d76db4e612e9d659b2786311834cc45dcb1d2288f3b84bf368d0e'
assert sha(FORE)=='f9b73e3c1ec4d48ad12d08fa598b48419ccaea02c6f5a6fd8017cf095a21584d'
pure=read(PWC);forecast=read(FORE)
assert pure['exact_new_master_sha256']==master_sha and pure['exact_new_author_sha256']==author_sha
assert pure['actual_exact_all_original_leaf_actions_and_owner_bindings'] and pure['actual_exact_all_original_wood_actions']
assert pure['new_actor_semantic_group_sha256']['leaf']==pure['old_actor_semantic_group_sha256']['leaf']
assert pure['new_actor_semantic_group_sha256']['wood']==pure['old_actor_semantic_group_sha256']['wood']
assert forecast['actual_native_v31_sha256']==pure['exact_old_master_sha256'] and forecast['actual_native_author_sha256']==pure['exact_old_author_sha256']
assert forecast['exact_existing_stagger_kernel_sha256']==KERNEL_SHA and forecast['actual_leaf_actor_count']==6128
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
assert sha(P)==master_sha and sha(AP)==author_sha and sha(IP)==identity_sha
LP=P.parent/'independent-stock-v32-leaf-wood-attempt1/native-v32-leaf-wood-reopen.json'
CP=P.parent/'independent-stock-v32-crop-attempt1/native-v32-crop-reopen.json'
assert sha(LP)==leaf_stock_sha and sha(CP)==crop_stock_sha
leafproof=read(LP);cropproof=read(CP)
for phase,r in [('leaf-wood',leafproof),('crop',cropproof)]:
 assert r['phase']==phase and r['native_master_sha256']==master_sha and r['native_author_sha256']==author_sha and r['neutral_identity_sha256']==identity_sha
 assert r['exact_pure_v31_v32_semantic_comparison_sha256']==sha(PWC) and r['exact_prior_parent_aware_leaf_forecast_sha256']==sha(FORE)
assert leafproof['actual_existing_parent_aware_v33_forecast_input_exact'] and leafproof['actual_native_leaf_actor_count']==6128
assert leafproof['actual_native_leaf_curve_owner_digest_sha256']==pure['new_actor_semantic_group_sha256']['leaf']
assert leafproof['actual_native_wood_curve_owner_digest_sha256']==pure['new_actor_semantic_group_sha256']['wood']
assert cropproof['actual_native_capsule_pairs']==160 and cropproof['actual_prior_unshown_dry_crop_actor_count_hidden_and_zero']==118
assert cropproof['all_new_current_crop_actions_match_actual_pure_source_audit']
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
dates=np.arange(1,841,dtype='f8')
def step(g):
 return g[np.clip(np.searchsorted(g[:,0],dates,side='right')-1,0,len(g)-1),1]<.5
def owner_growth(o):
 a=action(o);fs=[a.fcurves.find('scale',index=i)for i in range(3)]
 if any(fs):
  assert all(fs)and all(np.array_equal(co(f),co(fs[0]))for f in fs)
  assert all(k.interpolation=='LINEAR'for f in fs for k in f.keyframe_points)
  k=co(fs[0]);g=np.interp(dates,k[:,0],k[:,1])
 else:g=np.ones(len(dates))
 q=co(fc(o,'hide_render',0));v=co(fc(o,'hide_viewport',0));assert np.array_equal(q,v)
 assert all(k.interpolation=='CONSTANT'for path in ('hide_render','hide_viewport')for k in fc(o,path,0).keyframe_points)
 return g,step(q)
owner_curves={i:owner_growth(o)for i,o in nodes.items()}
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
plan=L.windows_plan(rows);assert len(plan)==6128
oldtotal=np.zeros(len(dates));newtotal=np.zeros(len(dates));oldvis=np.zeros(len(dates),dtype='i4');newvis=np.zeros(len(dates),dtype='i4')
extra=0;gate_changes=0;preserved=0
# Reuse the extant FCurve instead of deleting/recreating ~46k native curves.
# Original exact points and interpolation are native source; grow only by
# sparse additional knots. Existing FCurve groups, extrapolation and action
# identity survive, and all resulting date/value/enum data are re-read.
enum_read_bulk=None;enum_write_bulk=None
native_updates={'fcurves_retained_and_updated_in_place':0,'new_native_keyframe_points':0,'removed_obsolete_native_gate_points':0,'full_actual_native_written_point_value_checks':0,'actual_native_written_interpolation_checks':0}
def replace_curve(o,path,j,points,interpolation):
 global enum_read_bulk,enum_write_bulk
 q=fc(o,path,j);assert not q.mute and not q.modifiers
 group=q.group.name if q.group else '';ex=q.extrapolation;ptr=q.as_pointer()
 v=np.asarray(points,dtype='f4');kp=q.keyframe_points;n0=len(kp);n=len(v)
 assert n>0 and np.all(np.diff(v[:,0])>0.)and np.isfinite(v).all()
 if n>n0:
  kp.add(n-n0);native_updates['new_native_keyframe_points']+=n-n0
 elif n<n0:
  # Only constant source visibility gates may shed obsolete gate knots.
  assert path in ('hide_render','hide_viewport')and interpolation=='CONSTANT'
  for _ in range(n0-n):kp.remove(kp[-1],fast=True)
  native_updates['removed_obsolete_native_gate_points']+=n0-n
 assert len(kp)==n
 # Blender RNA foreach_set may or may not expose enum-valued interpolation
 # as a bulk numeric property. Probe via the actual RNA values; fall back to
 # setting newly appended points and any existing nonmatching point, never
 # assume that a setter or default interpolation succeeded.
 first_probe=enum_read_bulk is None;probe_modified=False
 if first_probe:
  try:
   e=int(bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items[interpolation].value)
   got=np.empty(n,dtype='i4');kp.foreach_get('interpolation',got);enum_read_bulk=True
  except (TypeError,RuntimeError,ValueError,AttributeError,KeyError):
   enum_read_bulk=False
  enum_write_bulk=False
  if enum_read_bulk:
   try:
    probe_modified=True;want=np.full(n,e,dtype='i4');kp.foreach_set('interpolation',want)
    kp.foreach_get('interpolation',got);enum_write_bulk=bool(np.array_equal(got,want))
   except (TypeError,RuntimeError,ValueError,AttributeError,KeyError):
    enum_write_bulk=False
 if enum_read_bulk or enum_write_bulk:e=int(bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items[interpolation].value)
 if enum_write_bulk:
  kp.foreach_set('interpolation',np.full(n,e,dtype='i4'))
 else:
  # All surviving original knots are LINEAR or CONSTANT, verified during
  # native input extraction. Newly appended knots alone need enum assignment.
  # If the first setter probe may have changed a prefix, inspect that one
  # curve completely. No per-curve exceptions or ignored interpolation.
  indices=range(n)if first_probe and probe_modified else range(n0,n)
  for i in indices:
   k=kp[i]
   if k.interpolation!=interpolation:k.interpolation=interpolation
 kp.foreach_set('co',v.reshape(-1));q.update()
 actual=co(q);assert np.array_equal(actual,v)and len(q.keyframe_points)==n
 if enum_read_bulk:
  got=np.empty(n,dtype='i4');q.keyframe_points.foreach_get('interpolation',got)
  assert np.all(got==e)
 else:assert all(k.interpolation==interpolation for k in q.keyframe_points)
 assert q.as_pointer()==ptr and (q.group.name if q.group else '')==group and q.extrapolation==ex and not q.mute
 native_updates['fcurves_retained_and_updated_in_place']+=1
 native_updates['full_actual_native_written_point_value_checks']+=n
 native_updates['actual_native_written_interpolation_checks']+=n
 return actual
for ordinal,row in enumerate(rows,1):
 w,o,oldgate,msh,old_other=leaves[row['name']]
 d,sc,rotation=L.leaf_trajectory(row,plan[row['name']])
 newgate=L.visibility_points(d,sc,A['stable_axis_history'][w['axis']]['born'],oldgate)
 sc_read=[];rot_read=[]
 for i in range(3):
  sc_read.append(replace_curve(o,'scale',i,np.column_stack((d,sc[:,i])),'LINEAR'))
  rot_read.append(replace_curve(o,'rotation_euler',i,np.column_stack((d,rotation[:,i])),'LINEAR'))
 ng=np.asarray(newgate,dtype='f4')
 if not np.array_equal(ng,oldgate):
  gate_read=replace_curve(o,'hide_render',0,ng,'CONSTANT');gate_view=replace_curve(o,'hide_viewport',0,ng,'CONSTANT');gate_changes+=1
 else:gate_read=co(fc(o,'hide_render',0));gate_view=co(fc(o,'hide_viewport',0))
 assert np.array_equal(gate_read,ng)and np.array_equal(gate_view,ng)
 assert mesh_id(o)==msh and act_sig(o,('scale','rotation_euler','hide_render','hide_viewport'))==old_other and o.parent==nodes[w['axis']]
 extra+=len(d)-len(F)
 for j,f in enumerate(F):
  if not any(lo<f<hi for lo,hi in L.WINDOWS):
   k=int(np.flatnonzero(d==f)[0]);assert np.array_equal(sc[k],row['scale'][j])and np.array_equal(rotation[k],row['rotation'][j]);preserved+=1
 # Use the actual already-re-read native coordinates from each in-place
 # updated curve, not a second redundant RNA traversal or only proposed data.
 assert all(np.array_equal(q[:,0],d)for q in sc_read+rot_read)
 actual_sc=np.column_stack([q[:,1]for q in sc_read]);actual_rot=np.column_stack([q[:,1]for q in rot_read])
 assert np.array_equal(actual_sc,sc)and np.array_equal(actual_rot,rotation)
 g,vg=owner_curves[w['axis']]
 oldmax=np.where(step(oldgate)&vg,np.max(L.interp_dates(F,row['scale'],dates),axis=1)*g,0.)
 newmax=np.where(step(gate_read)&vg,np.max(L.interp_dates(d,actual_sc,dates),axis=1)*g,0.)
 oldtotal+=oldmax;newtotal+=newmax;oldvis+=(oldmax>.06);newvis+=(newmax>.06)
 if ordinal%512==0:print('V33 NATIVE EXACT UPDATED ACTORS',ordinal,flush=True)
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
outside=np.ones(len(dates),dtype=bool)
for lo,hi in L.WINDOWS:outside&=~((dates>lo)&(dates<hi))
assert np.array_equal(oldtotal[outside],newtotal[outside])and np.array_equal(oldvis[outside],newvis[outside])
assert preserved==forecast['actual_unchanged_outside_scale_rotation_source_knots']==281888
assert extra==forecast['additional_sparse_dates']==179297 and gate_changes==forecast['actual_proposed_changed_gate_curves']==5033
for w in forecast['decline_windows']:
 lo,hi=w['window'];d=comparison[str(lo)+'-'+str(hi)]
 assert abs(d['exact_wet_endpoint_aggregate']-w['same_initial_aggregate'])<5.e-6
 assert abs(d['exact_dry_endpoint_aggregate']-w['same_dry_endpoint'])<5.e-6
 assert abs(d['old_max_single_frame_aggregate_decline']-w['old_peak_single_frame_decline'])<5.e-6
 assert abs(d['new_max_single_frame_aggregate_decline']-w['new_peak_single_frame_decline'])<5.e-6
for f,oldq,newq,on,nn in forecast['selected_source_dates']:
 assert abs(float(oldtotal[f-1])-oldq)<5.e-6 and abs(float(newtotal[f-1])-newq)<5.e-6
 assert int(oldvis[f-1])==on and int(newvis[f-1])==nn
selected={}
for f in (451,462,474,486,498,510,594,666,714,726,738,750,762,774,822):
 selected[str(f)]=dict(prior_native_owner_gated_leaf_aggregate=float(oldtotal[f-1]),new_native_owner_gated_leaf_aggregate=float(newtotal[f-1]),prior_leaf_actor_scale_gt_06=int(oldvis[f-1]),new_leaf_actor_scale_gt_06=int(newvis[f-1]))
S.frame_set(entry);bpy.context.view_layer.update()
assert before_objects==set(o.name for o in S.objects)and camera_sig()==cams and sha(P)==master_sha and sha(AP)==author_sha and sha(IP)==identity_sha and sha(KERNEL)==KERNEL_SHA
rev=dict(revision='Provisional Jacaranda V3.3 staggered dry-season leaf cohorts and native local turgor decline',
 exact_supported_first_life_predecessor_master_sha256=master_sha,exact_supported_first_life_predecessor_author_sha256=author_sha,
 exact_neutral_identity_sha256=identity_sha,exact_leaf_decline_kernel_sha256=KERNEL_SHA,existing_actual_leaf_actor_count=6128,
 exact_actual_v32_leaf_wood_stock_sha256=leaf_stock_sha,exact_actual_v32_crop_stock_sha256=crop_stock_sha,
 exact_actual_v31_v32_source_comparison_sha256=sha(PWC),exact_actual_parent_aware_forecast_sha256=sha(FORE),
 actual_owner_aware_forecast_counts_and_dates_reproduced_from_native_written_knots=True,
 all_source_wood_and_leaf_owner_gates_and_outside_window_aggregate_dates_exact=True,
 existing_leaf_native_mesh_ids_and_parent_bindings_unchanged=True,existing_leaf_location_action_signatures_unchanged=True,
 all_existing_native_wood_action_signatures_unchanged_count=802,all_existing_native_flower_and_current_crop_action_mesh_parent_signatures_unchanged_count=2964,
 existing_scene_actor_ids_and_camera_actions_unchanged=True,
 actual_native_local_scale_and_rotation_source_knots_preserved_outside_dry_windows=preserved,new_sparse_individual_leaf_dates=extra,
 actual_modified_leaf_visibility_gate_count=gate_changes,actual_source_decline_window_metrics=comparison,actual_source_selected_frame_owner_gated_leaf_metrics=selected,
 scope='Exact actual native leaf action source adjustment after actual first-life supported source. Preserve original wet-to-dry endpoint poses, all real local leaf morphology and ownership. Staggered whole-leaf withdrawal and subtle local wilt offsets avoid canopy-wide synchronized collapse; no actual detached leaf/litter physical simulation or changing flowers/capsules. Aggregate owner-gated world-growth-times-max-axis local scale is a source trajectory diagnostic, not optical leaf area. Separate independent native reopen and fixed whole-tree camera native visual slice required.')
assert native_updates['fcurves_retained_and_updated_in_place']==6128*6+5033*2
assert native_updates['full_actual_native_written_point_value_checks']==native_updates['actual_native_written_interpolation_checks']
rev['native_curve_write_efficiency_proof']=dict(native_updates,bulk_rna_interpolation_enum_read=bool(enum_read_bulk),bulk_rna_interpolation_enum_write=bool(enum_write_bulk),all_updated_original_native_fcurve_identity_and_settings_preserved=True,source_exact_compressed_attempt1_failed_wall_log_sha256='ef0873c297f1da43b6d34529faabef0c3d7e2fbe04c7afeb64b958086ea3a8ef',separate_fresh_native_compressed_save_under_original_512MiB_file_cap=True)
A['gradual_dry_leaf_decline_revision']=rev;A['status']+=' V3.3 staggered dry leaf decline';A['master']=OUT.name
D.texts.new('Native staggered dry-season leaf cohort provenance').write(json.dumps(rev,ensure_ascii=False,indent=2))
print('V33 EXACT ALL NATIVE FCURVES AND OWNER FORECAST VALIDATED; START FRESH COMPRESSED SAVE',native_updates,flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=False)
with OUT.open('rb')as f:assert f.read(4)==bytes.fromhex('28b52ffd')
assert OUT.stat().st_size<=512*1024**2
print('V33 NATIVE COMPRESSED SAVE COMPLETED',OUT.stat().st_size,flush=True)
A['sha256']=sha(OUT);A['nbytes']=OUT.stat().st_size
with OUT.with_suffix('.author.json').open('x')as f:f.write(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
print('EXACT PROVISIONAL JAC V3.3 EFFICIENT COMPRESSED LEAF COHORT AUTHOR',A['sha256'],A['nbytes'],json.dumps(rev,ensure_ascii=False),flush=True)
