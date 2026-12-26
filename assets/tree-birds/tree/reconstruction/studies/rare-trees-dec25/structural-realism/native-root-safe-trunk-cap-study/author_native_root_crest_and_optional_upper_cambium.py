"""Future additive native source author. Exact existing root-foot cap and
actual existing root crest geometry, optionally exact V5 upper cambial
source after both independent full integer proofs. No native launch here.
This script is only for a root-reviewed bounded source author slot; no
prior master overwrite, no source topology/parent/clock/scene rebuild.
"""
from pathlib import Path
import bpy,json,hashlib,sys,io,contextlib
import numpy as np
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def cols(c,p,n,d='f4'):
 a=np.empty(len(c)*n,dtype=d);c.foreach_get(p,a);return a.reshape(-1,n)
a=sys.argv[sys.argv.index('--')+1:];assert len(a)==15
prior_args=a[:12];scope,proof_arg,proof_sha=a[12:];assert scope in ('root','combined')
slug=prior_args[0];assert slug in ('jac','silk')
out=Path(prior_args[1]);old=Path(prior_args[2]);base=old.parent.parent.parent
folder=base/'structural-realism/native-root-safe-trunk-cap-study';up=base/'structural-realism/native-upper-cambium-source-study'
prior=folder/'author_native_root_safe_trunk_foot_cap.py'
assert sha(prior)=='9d68099d6bfb012811df832c29264f3824b3dbf9aca2c4324b538bbfd357cd73'
text=prior.read_text();marker='\nroot_before=[];nk=0';assert text.count(marker)==1
# Every actual native parent, old camera, ground/relative key, actor
# reference, organ parent and source path proof from the earlier exact
# root-foot author must pass. Load only its pre-edit prefix.
saved=sys.argv[:];sys.argv=saved[:saved.index('--')+1]+prior_args;E={}
exec(compile(text.split(marker)[0],prior.name,'exec'),E);sys.argv=saved
b=E['b'];P=E['P'];AP=E['AP'];au=E['au'];D=E['D'];S=E['S'];W=E['W'];nodes=E['nodes'];roots=E['roots'];pt=E['pt'];archive=E['archive'];stock_sha=E['stock_sha'];H=E['H'];N=E['N'];g=E['g']
entry=E['entry'];world=E['world'];origcam=E['origcam'];camera=E['camera'];oldscene=E['oldscene'];oldbed=E['oldbed'];gcurve=E['gcurve'];key_sig=E['key_sig'];topology=E['topology']
proof=Path(proof_arg);assert sha(proof)==proof_sha
helper=folder/'seal_actual_root_upper_integer_proof.py'
assert sha(helper)=='685c935670a9bbcdc26f02af3664eacc39f1b3aab1712d9f7dff7592eb0c6156'
# Rebuild the complete actual independent source receipt from actual
# on-disk chunk evidence in the exact native process. An interim/focal
# plan or a claimed proof hash is not eligible.
argv=sys.argv[:];sys.argv=[str(helper),str(base),slug,scope];capture=io.StringIO()
with contextlib.redirect_stdout(capture):exec(compile(helper.read_bytes(),helper.name,'exec'),{})
sys.argv=argv
assert capture.getvalue().encode()==proof.read_bytes()
r=read(proof)
assert r['source_scope']==scope and r['source_species_slug']==slug and r['source_master_sha256']==b['previous']and r['source_author_sha256']==b['author']and r['source_exact_root_foot_patch_sha256']==b['patch']
assert r['actual_all_620_changed_root_integer_checks_passed']and r['actual_original_root_source_1_to_220_unchanged']and r['actual_full_native_author_input_gate_passed']
assert (r['actual_combined_upper_proof']is not None)==(scope=='combined')
crest=folder/'root-crest-readable-plan-and-focal-attempt1'/(slug+'-readable-root-crest-plan.json');assert sha(crest)==r['source_exact_root_crest_plan_sha256']
cl=read(crest);assert cl['source_master_sha256']==b['previous']and cl['source_author_sha256']==b['author']and cl['source_exact_original_ring_archive_sha256']==b['npz']
upplan=None;ul=None;merge=None;mr=None
if scope=='combined':
 ur=r['actual_combined_upper_proof'];assert ur['actual_all_502_changed_upper_integer_checks_passed']and ur['actual_original_upper_age_1_to_338_unchanged'] and ur['actual_independent_changed_region_separation_m']>.05
 upplan=up/'stagger-v5-source-plan-and-focal-attempt1'/(slug+'-readable-source-plan.json');merge=folder/'actual-root-upper-merge-witness-attempt1'/(slug+'-root-upper-merge-witness.json')
 assert sha(upplan)==ur['source_upper_plan_sha256']and sha(merge)==ur['actual_merge_witness_sha256']
 ul=read(upplan);mr=read(merge);assert ul['source_master_sha256']==mr['source_master_sha256']==b['previous']and ul['source_author_sha256']==mr['source_author_sha256']==b['author']
 assert mr['exact_root_crest_plan_sha256']==sha(crest)and mr['exact_foot_plan_sha256']==b['patch']and mr['exact_upper_plan_sha256']==sha(upplan)
 assert mr['actual_all_native_integer_source_frames']==840 and mr['actual_no_shared_changed_vertices_in_all_source_dates']
 assert mr['actual_minimum_lower_upper_changed_triangle_Z_separation_m']==ur['actual_independent_changed_region_separation_m']
# Reconstruct exact eligible target arrays from old actual archive before
# changing a single native key. The source geometry remains independently
# verified, with no actor additions, no changed base mesh or source clock.
low_axes=[0]+[q['axis']for q in cl['actual_root_source_patch_axes']]
upper_axes=[q['axis']for q in ul['actual_patch_axes']]if ul else []
ids=sorted(set(low_axes)|set(upper_axes));assert low_axes==list(range(7))
with np.load(archive,allow_pickle=False)as z:
 original={i:(z['axis_%04d_dates'%i],z['axis_%04d_rings'%i])for i in ids}
 low={i:original[i][1].copy()for i in low_axes};high={i:original[i][1].copy()for i in upper_axes}
 ds,src=original[0];assert hd(src[:,0])==pt['actual_original_native_first_ring_payload_sha256']
 for q in pt['actual_source_patch_rows']:
  j=q['source_stored_native_key_index'];assert int(ds[j])==q['source_stored_frame']and hd(src[j,0])==q['exact_original_native_first_ring_float32_sha256'];low[0][j,0,:,2]=np.array(q['actual_target_new_Z_m'],dtype='f4');assert hd(low[0][j,0])==q['exact_target_native_first_ring_float32_sha256']
 assert hd(low[0][:,0])==pt['actual_target_native_first_ring_payload_sha256']and np.array_equal(low[0][:,1:],src[:,1:])and np.array_equal(low[0][:,:,:,:2],src[:,:,:,:2])
 for q in cl['actual_root_source_patch_axes']:
  i=q['axis'];ds,src=original[i];assert nodes[i].name==q['exact_existing_native_actor']and hd(src)==q['actual_original_root_stored_payload_sha256']
  mask=np.asarray(q['exact_stable_original_upper_sector_mask'],dtype=bool)
  for x in q['actual_changed_root_keys']:
   j=x['source_stored_native_key_index'];assert int(ds[j])==x['source_stored_frame']and hd(src[j])==x['old_native_full_key_sha256']
   for k,v in zip(x['actual_changed_ring_ids'],x['exact_target_Z_m']):assert 3<=k<=8;low[i][j,k,:,2]=np.asarray(v,dtype='f4')
   assert hd(low[i][j])==x['target_native_full_key_sha256']
  assert hd(low[i])==q['actual_target_root_stored_payload_sha256'] and np.array_equal(low[i][:,:3],src[:,:3])and np.array_equal(low[i][:,9:],src[:,9:])and np.array_equal(low[i][ds<=220],src[ds<=220])and np.array_equal(low[i][:,:,:,:2],src[:,:,:,:2])and np.array_equal(low[i][:,:,:,2][:,~mask],src[:,:,:,2][:,~mask])
 if ul:
  for q in ul['actual_patch_axes']:
   i=q['axis'];ds,src=original[i];assert nodes[i].name==q['exact_existing_native_actor']and hd(src)==q['original_full_stored_key_payload_sha256']
   for x in q['exact_readable_source_patch_rows']:
    j=x['source_key_index'];assert int(ds[j])==x['source_stored_frame']and hd(src[j])==x['actual_old_full_key_sha256']
    for k,v in zip(x['changed_ring_ids'],x['exact_target_float32_xyz_m']):assert k in q['eligible_ring_ids'];high[i][j,k]=np.asarray(v,dtype='f4')
    assert hd(high[i][j])==x['actual_target_full_key_sha256']
   assert hd(high[i])==q['candidate_full_stored_key_payload_sha256'] and np.array_equal(high[i][ds<=338],src[ds<=338])
 targets={};target_rows=[]
 for i in ids:
  ds,src=original[i];l=low.get(i,src);u0=high.get(i,src)
  ml=np.any(l!=src,axis=3);mu=np.any(u0!=src,axis=3);assert not np.any(ml&mu)
  want=src.copy();want[ml]=l[ml];want[mu]=u0[mu];targets[i]=want
  assert np.array_equal(want[0],src[0]) # original native basis unchanged
  rr=dict(axis=i,source_native_stored_keys=len(ds),old_full_key_payload_sha256=hd(src),actual_low_source_key_payload_sha256=hd(l),actual_upper_source_key_payload_sha256=hd(u0),combined_full_native_key_payload_sha256=hd(want),actual_combined_changed_keys=int(np.count_nonzero(np.any(ml|mu,axis=(1,2)))),actual_shared_changed_vertices=0)
  if mr:assert rr==next(x for x in mr['actual_combined_source_axis_rows']if x['axis']==i)
  target_rows.append(rr)
 # Independent complete native source key body readback before edit. All
 # 22731/31427 actual original coordinates, names, dates, base meshes.
 nk=0;key_signatures={}
 for i,w in enumerate(W):
  o=nodes[i];assert o.parent is None and not o.modifiers and not o.constraints
  ds=z['axis_%04d_dates'%i];src=z['axis_%04d_rings'%i];k=o.data.shape_keys
  assert k and not k.use_relative and len(k.key_blocks)==len(ds)
  xy,sig=key_sig(k);assert np.array_equal(xy[:,0],ds)and np.max(np.abs(xy[:,1]-[bb.frame for bb in k.key_blocks]))<.0001
  if i in ids:key_signatures[i]=(xy.copy(),sig)
  for j,bb in enumerate(k.key_blocks):
   ff=int(ds[j]);assert j==0 or bb.interpolation=='KEY_LINEAR'
   assert bb.name=='Persistent topology • seed frame'if j==0 else (bb.name.startswith('Native continuity | ')and int(bb.name.rsplit(' ',1)[-1])==ff)
   assert np.array_equal(cols(bb.data,'co',3).reshape(src.shape[1:]),src[j]),(i,j)
   nk+=1
  assert np.array_equal(cols(o.data.vertices,'co',3),src[0].reshape(-1,3))
 assert nk==b['keys']
 # Current actual topology for every edited owner must retain its exact
 # native polygon payload. Existing pure all-wood closure pin preserved.
 top=up/(('jacaranda-v33'if slug=='jac'else'persian-v42')+'-actual-all-wood-topology.json')
 assert sha(top)==('7114b3ff5f75fc2ac8e777d45c41264d2b7d64fbc5a2a96cc7e29ce9167e53c7'if slug=='jac'else'9eb04381698ae9d77e3b241c13f561ec4a3150abf37616cb672593e6ee857b4b')
 t=read(top);assert t['source_master_sha256']==b['previous']
 edited=0
 for i in ids:
  ds,src=original[i];want=targets[i];o=nodes[i];n,k=src.shape[1:3];q=t['actual_native_topology_shape_groups'][f'{n}x{k}'];assert topology(o.data)==[q['actual_corner_sha256'],q['actual_offsets_sha256']]
  key=o.data.shape_keys
  for j,bb in enumerate(key.key_blocks):
   if np.array_equal(want[j],src[j]):continue
   bb.data.foreach_set('co',np.ascontiguousarray(want[j]).reshape(-1));assert np.array_equal(cols(bb.data,'co',3).reshape(want[j].shape),want[j]);edited+=1
  o.data.update()
 assert edited==sum(x['actual_combined_changed_keys']for x in target_rows)
 after=0
 for i,w in enumerate(W):
  o=nodes[i];src=z['axis_%04d_rings'%i];want=targets.get(i,src);key=o.data.shape_keys
  for j,bb in enumerate(key.key_blocks):
   assert np.array_equal(cols(bb.data,'co',3).reshape(want.shape[1:]),want[j]),(i,j);after+=1
  assert np.array_equal(cols(o.data.vertices,'co',3),src[0].reshape(-1,3))
  if i in key_signatures:
   xy,sig=key_sig(key);a0,b0=key_signatures[i];assert np.array_equal(xy,a0)and sig==b0
 assert after==nk
assert oldscene=={o.name:H['obj_sig'](o)for o in S.objects}
assert S.world==world and S.camera==origcam and S.frame_current==entry and N['cam_sha'](S)==camera
assert E['same_shape'](g)==oldbed and H['curves'](g.data.shape_keys,5)[1]==gcurve
assert sha(P)==b['actual_parent']and sha(AP)==b['actual_author']and sha(old)==b['previous']and sha(proof)==proof_sha
assert sha(crest)==r['source_exact_root_crest_plan_sha256']
if ul:assert sha(upplan)==r['actual_combined_upper_proof']['source_upper_plan_sha256']and sha(merge)==r['actual_combined_upper_proof']['actual_merge_witness_sha256']
report=dict(scope='Actual additive native existing root-foot and root crest source, optional independently fully proven V5 upper cambial study. Existing prior tree, native organ owners, source dates, soil, cameras and world unchanged. Authentic native source edit only, no rendered or production-quality claim.',actual_author_scope=scope,species=b['species'],actual_parent_master_sha256=b['actual_parent'],actual_parent_author_sha256=b['actual_author'],original_source_master_sha256=b['previous'],original_source_author_sha256=b['author'],exact_original_wood_archive_sha256=b['npz'],exact_source_stock_receipt_sha256=stock_sha,exact_complete_pure_author_input_sha256=proof_sha,exact_root_foot_patch_sha256=b['patch'],exact_root_crest_plan_sha256=sha(crest),exact_upper_source_plan_sha256=sha(upplan)if ul else None,exact_independent_source_merge_witness_sha256=sha(merge)if mr else None,actual_modified_native_stored_key_count=edited,actual_all_native_wood_key_payloads_before_and_after=nk,actual_native_target_axis_rows=target_rows,actual_original_base_meshes_and_native_topology_exact=True,actual_original_actor_refs_and_organ_owner_count=E['organ_count'],actual_original_camera_native_action_sha256=camera,actual_original_shape_clocks_and_actor_refs_exact=True,actual_original_relative_soil_key_and_pressure_action_exact=True,actual_original_scene_object_count=len(S.objects),actual_no_render=True)
assert 'local_root_crest_and_optional_upper_cambial_study'not in au
au['local_root_crest_and_optional_upper_cambial_study']=report;au['master']=out.name;au['status']+=' Separate root crest'+(' and upper cambial support study'if ul else' study')
D.texts.new('Separate exact native root crest and optional upper cambial study').write(json.dumps(report,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
au['sha256']=sha(out);au['nbytes']=out.stat().st_size
with out.with_suffix('.author.json').open('x',encoding='utf-8')as f:f.write(json.dumps(au,ensure_ascii=False,indent=2)+'\n')
print('EXACT ACTUAL NATIVE ROOT CREST OPTIONAL UPPER SOURCE',slug,scope,au['sha256'],au['nbytes'],flush=True)
