"""Independent actual stock native reopen for future root crest/upper
author. Does not trust author in-memory proof; reads all saved native
wood key payloads against exact old archive and independent readable
target hashes, plus actual owner/camera/soil data. No render or save.
"""
from pathlib import Path
import bpy,sys,json,hashlib
import numpy as np
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def cols(c,k,w,d='f4'):
 a=np.empty(len(c)*w,dtype=d);c.foreach_get(k,a);return a.reshape(-1,w)
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==9
slug,scope,M,A,proof_arg,proof_sha,stock_arg,stock_sha,out_arg=args
assert slug in ('jac','silk')and scope in ('root','combined')
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');proof=Path(proof_arg);stock=Path(stock_arg);out=Path(out_arg)
assert sha(P)==M and sha(AP)==A and sha(proof)==proof_sha and sha(stock)==stock_sha and not out.exists()and not out.is_symlink()and out.parent.is_dir()
base=P.parent.parent.parent;folder=base/'structural-realism/native-root-safe-trunk-cap-study';up=base/'structural-realism/native-upper-cambium-source-study';root=base/'structural-realism'
old_author=folder/'author_native_root_safe_trunk_foot_cap.py'
assert sha(old_author)=='9d68099d6bfb012811df832c29264f3824b3dbf9aca2c4324b538bbfd357cd73'
s=old_author.read_text();mark="\nargs=sys.argv[sys.argv.index('--')+1:];assert len(args)==12";assert s.count(mark)==1
E={};exec(compile(s.split(mark)[0],old_author.name,'exec'),E)
b=E['BASE'][slug];au=read(AP);ar=au['local_root_crest_and_optional_upper_cambial_study'];pr=read(proof);st=read(stock)
assert au['sha256']==M and au['nbytes']==P.stat().st_size and ar['actual_author_scope']==scope and ar['actual_parent_master_sha256']==b['actual_parent']and ar['actual_parent_author_sha256']==b['actual_author']
assert ar['exact_complete_pure_author_input_sha256']==proof_sha and ar['exact_source_stock_receipt_sha256']==stock_sha and ar['original_source_master_sha256']==b['previous']
assert pr['source_scope']==scope and pr['source_master_sha256']==b['previous']and pr['source_author_sha256']==b['author']and pr['actual_all_620_changed_root_integer_checks_passed']and pr['actual_full_native_author_input_gate_passed']
assert (pr['actual_combined_upper_proof']is not None)==(scope=='combined')
if slug=='jac':
 assert stock_sha=='1e7e8e4ddd3062a7d451666eb21a68de6df217c9bc1b225835a78ee4bb0a8c60'and st['native_master_sha256']==b['actual_parent']and st['actual_native_scene_objects']==9915
 parent=base/'cerrado-jacaranda-study/v33-opaque-continued-bed-rna-v2-author-attempt2/cerrado-jacaranda-native-v33-opaque-continued-bed-study.author.json'
 original=base/'cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.author.json'
 archive=root/'persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz'
 bedq=root/'jacaranda-v33-opaque-continued-bed-study/jacaranda-v33-actual-opaque-bed-candidate-proof.json';prefix='jacaranda-v33'
else:
 assert stock_sha=='a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4'and st['master_sha256']==b['previous']and st['actual_reopened_wood_key_payloads_exact_byte_equal']==22731
 parent=original=base/'persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.author.json'
 archive=root/'persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz'
 bedq=root/'jacaranda-v33-opaque-continued-bed-study/persian-v42-actual-bed-and-camera-limit-proof.json';prefix='persian-v42'
assert sha(parent)==b['actual_author']and sha(original)==b['author']and sha(archive)==b['npz']and sha(bedq)==b['bed']
old=read(parent);orig=read(original)
for k in ('stable_axis_history','leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses','life_camera_rows','supported_juvenile_emergence_revision','structural_living_junction_revision'):
 assert au[k]==old[k]==orig[k],k
if slug=='jac':
 for k in ('gradual_dry_leaf_decline_revision','first_displayed_reproductive_crop_revision'):assert au[k]==old[k]==orig[k]
 assert au['local_opaque_continued_ground_study']==old['local_opaque_continued_ground_study']
foot=folder/(prefix+'-root-safe-trunk-cap-readable-patch.json');crest=folder/'root-crest-readable-plan-and-focal-attempt1'/(slug+'-readable-root-crest-plan.json')
assert sha(foot)==b['patch']and sha(crest)==pr['source_exact_root_crest_plan_sha256']==ar['exact_root_crest_plan_sha256']
f=read(foot);cl=read(crest);mr=None
if scope=='combined':
 q=pr['actual_combined_upper_proof'];merge=folder/'actual-root-upper-merge-witness-attempt1'/(slug+'-root-upper-merge-witness.json');assert sha(merge)==q['actual_merge_witness_sha256']==ar['exact_independent_source_merge_witness_sha256']
 mr=read(merge);assert mr['actual_no_shared_changed_vertices_in_all_source_dates']and mr['actual_minimum_lower_upper_changed_triangle_Z_separation_m']>.05
 expected={x['axis']:x['combined_full_native_key_payload_sha256']for x in mr['actual_combined_source_axis_rows']}
else:
 expected={x['axis']:x['actual_target_root_stored_payload_sha256']for x in cl['actual_root_source_patch_axes']}
 with np.load(archive,allow_pickle=False)as z:
  ds=z['axis_0000_dates'];a=z['axis_0000_rings'];target=a.copy()
  assert hd(a[:,0])==f['actual_original_native_first_ring_payload_sha256']
  for w in f['actual_source_patch_rows']:
   j=w['source_stored_native_key_index'];assert int(ds[j])==w['source_stored_frame']and hd(a[j,0])==w['exact_original_native_first_ring_float32_sha256']
   target[j,0,:,2]=np.array(w['actual_target_new_Z_m'],dtype='f4');assert hd(target[j,0])==w['exact_target_native_first_ring_float32_sha256']
  assert hd(target[:,0])==f['actual_target_native_first_ring_payload_sha256'];expected[0]=hd(target)
assert expected=={x['axis']:x['combined_full_native_key_payload_sha256']for x in ar['actual_native_target_axis_rows']}
S=bpy.context.scene;D=bpy.data;assert not D.libraries and len(S.objects)==b['actors']and(S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera.name==old['full_profile_camera']
W=au['stable_axis_history'];nodes={w['id']:D.objects[w['native_object']]for w in W};assert len(nodes)==b['axes']
hpath=root/'jacaranda-v32-first-real-crop/verify_jac_v32_independent_stock.py';apath=root/'jacaranda-v33-opaque-continued-bed-study/author_jac_v33_opaque_continued_bed_study_rna_v2.py'
H=E['prelude'](apath,E['AH'],"\nargs=sys.argv[sys.argv.index('--')+1:];assert len(args)==3");N=E['prelude'](hpath,E['STOCK_HELPER'],"\nargs=sys.argv[sys.argv.index('--')+1:];assert len(args)==5")
camera=N['cam_sha'](S);assert camera==ar['actual_original_camera_native_action_sha256']==au['supported_juvenile_emergence_revision']['original_camera_native_action_sha256']
topfile=up/(prefix+'-actual-all-wood-topology.json');assert sha(topfile)==('7114b3ff5f75fc2ac8e777d45c41264d2b7d64fbc5a2a96cc7e29ce9167e53c7'if slug=='jac'else'9eb04381698ae9d77e3b241c13f561ec4a3150abf37616cb672593e6ee857b4b')
top=read(topfile);key_count=0;payloads={};wood={}
with np.load(archive,allow_pickle=False)as z:
 for i,w in enumerate(W):
  o=nodes[i];ds=z['axis_%04d_dates'%i];src=z['axis_%04d_rings'%i];key=o.data.shape_keys
  assert o.parent is None and not o.modifiers and not o.constraints and key and not key.use_relative and len(key.key_blocks)==len(ds)
  n,k=src.shape[1:3];q=top['actual_native_topology_shape_groups'][f'{n}x{k}'];assert E['topology'](o.data)==[q['actual_corner_sha256'],q['actual_offsets_sha256']]
  xy,sig=E['key_sig'](key);assert np.array_equal(xy[:,0],ds)and np.max(np.abs(xy[:,1]-[bb.frame for bb in key.key_blocks]))<.0001
  group=hashlib.sha256()
  for j,bb in enumerate(key.key_blocks):
   assert j==0 or bb.interpolation=='KEY_LINEAR';assert bb.name=='Persistent topology • seed frame'if j==0 else (bb.name.startswith('Native continuity | ')and int(bb.name.rsplit(' ',1)[-1])==int(ds[j]))
   v=cols(bb.data,'co',3).reshape(src.shape[1:]);group.update(v.tobytes())
   if i not in expected:assert np.array_equal(v,src[j]),(i,j)
   key_count+=1
  if i in expected:assert group.hexdigest()==expected[i],(i,group.hexdigest(),expected[i]);payloads[i]=group.hexdigest()
  assert np.array_equal(cols(o.data.vertices,'co',3),src[0].reshape(-1,3))
  if slug=='jac':wood[o.name]=N['rec'](o,N['channels'](o))
assert key_count==b['keys']and payloads==expected
organ_count=0;actor_groups={};donor_groups={}
if slug=='jac':
 actor_groups['wood']=N['digest_rows'](wood)
 for kind,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
  vals={};donors={}
  for w in au[key]:
   o=D.objects[w['name']];assert o.parent==nodes[w['axis']]and o.parent_type=='OBJECT' and not o.constraints and not o.modifiers
   assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4'))
   vals[o.name]=N['rec'](o,N['channels'](o))
   if o.data.name not in donors:donors[o.data.name]=N['geom'](o.data)
   organ_count+=1
  actor_groups[kind]=N['digest_rows'](vals);donor_groups[kind]=N['digest_rows'](donors)
 assert actor_groups==st['actual_original_all_9894_native_actor_and_organ_curve_groups_exact']and donor_groups==st['actual_original_shared_organ_geometry_groups_exact']
else:
 # Exact real supported transform and organ gate plan, independently
 # reopened from actual V42 source. Mesh donor signatures newly measured
 # only for Jac, which has a prior exact full donor group witness.
 pp=root/'persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-receipt.json';tp=pp.with_name('persian-v41-actual-emergence-transform-curves.npz')
 v=au['supported_juvenile_emergence_revision'];assert sha(pp)==v['exact_pure_precompute_receipt_sha256']and sha(tp)==v['exact_transform_archive_sha256']
 plan=read(pp);ows={q['axis']:q for q in plan['axis_curves']};ogs={q['name']:q for q in plan['organ_parent_and_gate_plan']};assert len(ows)==569 and len(ogs)==4607
 def fc(o,path,i):
  return o.animation_data.action.fcurves.find(path,index=i)
 def check(o,path,i,array,interp):
  c=fc(o,path,i);assert c and np.array_equal(cols(c.keyframe_points,'co',2),np.asarray(array,dtype='f4'))and all(q.interpolation==interp for q in c.keyframe_points)
 with np.load(tp,allow_pickle=False)as z:
  for i in ows:
   o=nodes[i];d=z['axis_%04d_dates'%i];g=z['axis_%04d_uniform_scale'%i];l=z['axis_%04d_location'%i]
   for j in range(3):check(o,'location',j,np.column_stack((d,l[:,j])),'LINEAR');check(o,'scale',j,np.column_stack((d,g)),'LINEAR')
   for k in ('hide_render','hide_viewport'):check(o,k,0,[(1,1.),(W[i]['born'],0.)],'CONSTANT')
 for kind,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
  for w in au[key]:
   o=D.objects[w['name']];q=ogs[o.name];assert q['axis']==w['axis'] and q['kind']==kind and o.parent==nodes[w['axis']]and o.parent_type=='OBJECT'and not o.constraints and not o.modifiers
   assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4'))
   gate=q['replacement_constant_hide_knots']
   for k in ('hide_render','hide_viewport'):
    if gate:check(o,k,0,gate,'CONSTANT')
    else:assert hd(cols(fc(o,k,0).keyframe_points,'co',2))==q['old_render_visibility_key_sha256']
   organ_count+=1
assert organ_count==b['organs']
gq=read(bedq);ground=D.objects[gq['actual_source_ground_actor']];assert ground.data.name==gq['actual_source_ground_mesh']
assert E['same_shape'](ground)==[x['positions_sha256']for x in gq['actual_source_native_relative_soil_shape_proof']['source_native_relative_shape_key_rows']]
pc,_=H['curves'](ground.data.shape_keys,5);assert hd(next(iter(pc.values())))==gq['actual_source_native_relative_soil_shape_proof']['source_native_pressure_curve_5_key_handle_coordinate_sha256']
if slug=='jac':
 rs=root/'jacaranda-v33-opaque-bed-actual-readback/verify_actual_jac_opaque_bed_stock.py';assert sha(rs)=='8f561849a9b86e2237310c6999b867d43959de07ede51d9c31f93b7cdeb4a86f'
 n={'__name__':'exact_native_ground_readback_definitions'};exec(compile(rs.read_bytes(),rs.name,'exec'),n)
 kp=root/'jacaranda-v33-opaque-continued-bed-study/opaque_continued_bed_kernel.py';assert sha(kp)=='1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798';K={};exec(compile(kp.read_bytes(),kp.name,'exec'),K)
 fixed=original.parent/'actual-matched-fixed-profile-first-decline-attempt1/actual-matched-fixed-profile-plan.json';assert sha(fixed)=='f98517f3c2ec68f1035cae77b42eec41c2dce755cbc6ffd939d61a89e567b981'
 gp=n['ground'](S,D,au,gq,K,H,read(fixed));assert gp==st['actual_native_ground_geometry_and_material_proof']
else:gp=None
assert sha(P)==M and sha(AP)==A and sha(proof)==proof_sha and len(S.objects)==b['actors']
res=dict(scope='Independent actual stock reopen of exact authored root crest and optionally upper cambial source, every native wood key payload byte checked against preserved exact original and independent readable source target. Parent/camera/soil source verified, no render/save or production claim.',native_master_sha256=M,native_author_sha256=A,native_stock=bpy.app.version_string,actual_author_scope=scope,exact_complete_pure_input_proof_sha256=proof_sha,exact_prior_native_stock_sha256=stock_sha,actual_scene_objects=len(S.objects),actual_native_wood_key_payloads_checked=key_count,actual_native_target_axis_payload_sha256={str(i):h for i,h in sorted(payloads.items())},actual_all_other_wood_key_payloads_and_native_base_meshes_exact=True,actual_all_native_topology_and_absolute_shape_key_date_clocks_exact=True,actual_native_organ_parent_actors=organ_count,actual_native_original_camera_action_sha256=camera,actual_native_original_relative_soil_and_pressure_action_exact=True,actual_jac_original_actor_and_organ_curve_groups_exact=actor_groups,actual_jac_original_shared_native_organ_mesh_groups_exact=donor_groups,actual_jac_original_opaque_ground_native_proof_exact=gp,actual_silk_supported_owner_and_original_organ_gate_knots_exact=slug=='silk',actual_no_render_and_no_source_save=True)
with out.open('x',encoding='utf-8')as f:f.write(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print('EXACT ACTUAL NATIVE ROOT CREST STOCK REOPEN',slug,scope,sha(out),flush=True)
