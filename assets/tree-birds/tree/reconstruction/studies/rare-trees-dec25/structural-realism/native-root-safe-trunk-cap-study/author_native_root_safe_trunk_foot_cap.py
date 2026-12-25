"""Separate trunk-foot cap seating native study (Persian Silk and provisional
Jacaranda). Actual all-840 pure root-safe candidates, exact archive, existing
absolute keys only. No added roots, no rebuild, no source overwrite/render.
Jacaranda variant requires the actual opaque-bed independent native receipt
before applying the previously proven cap patch onto that same lineage.
"""
from pathlib import Path
import bpy,json,hashlib,sys
import numpy as np
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def cols(c,k,w,d='f4'):
 a=np.empty(len(c)*w,dtype=d);c.foreach_get(k,a);return a.reshape(-1,w)
def digest_rows(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
BASE={
 'silk':dict(previous='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',author='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',identity='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4',actual_parent='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',actual_author='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',patch='36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666',initial='5d52654b5488345defd0e1409e6b07135292ecb72b54db3c354b33cefe45ed23',final='bfc0e48ff8bb2e0c1c4201c78eec4d6b72c49653e64868736906643f728a2973',npz='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a',bed='a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad',actors=5203,axes=576,keys=22731,organs=4607,species='Albizia julibrissin Durazz.'),
 'jac':dict(previous='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369',author='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f',identity='e6b1ae41a5511a1fafea5f6e7497a782f92fd452719c91d265d4080e91d99a85',actual_parent='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f',actual_author='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf',patch='4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c',initial='6d06c859beeb40767707b8232be375e6bc92ac951a2ae60c7d4074386ae5015f',final='6d06c859beeb40767707b8232be375e6bc92ac951a2ae60c7d4074386ae5015f',npz='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849',bed='b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4',actors=9915,axes=802,keys=31427,organs=9092,species='Jacaranda cuspidifolia Mart.')}
STOCK_HELPER='ef5d0910cfeca8982cf84284ac745290a3d12361d64c8163d80138d2d5105453'
AH='05e4906f082cee31898b9f0b40cdae11fe5a863e851f5157140902ff16aa0a0b'
def prelude(p,pin,sep):
 assert sha(p)==pin;t=p.read_text();assert t.count(sep)==1
 n={'__name__':'exact_reviewed_prior_helper_definitions'}
 exec(compile(t.split(sep)[0],p.name,'exec'),n);return n
def key_sig(key):
 f=key.animation_data.action.fcurves.find('eval_time');assert f and not f.mute and not f.modifiers
 xy=cols(f.keyframe_points,'co',2)
 assert all(p.interpolation=='LINEAR'for p in f.keyframe_points)
 return (xy,tuple((b.name,float(b.frame),b.interpolation)for b in key.key_blocks))
def topology(m):
 a=cols(m.loops,'vertex_index',1,'i4').reshape(-1);t=cols(m.polygons,'loop_start',1,'i4').reshape(-1)
 o=np.r_[t,np.array([len(a)],dtype='i4')].astype('i4')
 return [hd(a),hd(o)]
def same_shape(obj):
 key=obj.data.shape_keys;assert key and key.use_relative and len(key.key_blocks)==2
 return [hd(cols(b.data,'co',3))for b in key.key_blocks]
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==12
slug,out_arg,old_arg,old_author_arg,identity_arg,patch_arg,initial_arg,final_arg,npz_arg,bed_arg,stock_arg,stock_sha=args
b=BASE[slug];out,old,old_author,identity,patch,initial,final,archive,bed,stock=map(Path,(out_arg,old_arg,old_author_arg,identity_arg,patch_arg,initial_arg,final_arg,npz_arg,bed_arg,stock_arg))
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json')
assert not out.exists()and not out.is_symlink()and not out.with_suffix('.author.json').exists()and out.parent.is_dir()
for p,d in [(P,b['actual_parent']),(AP,b['actual_author']),(old,b['previous']),(old_author,b['author']),(identity,b['identity']),(patch,b['patch']),(initial,b['initial']),(final,b['final']),(archive,b['npz']),(bed,b['bed']),(stock,stock_sha)]:assert sha(p)==d,p.name
pr=read(old_author);au=read(AP);i0=read(initial);i1=read(final);pt=read(patch);bedq=read(bed);st=read(stock)
assert au['sha256']==b['actual_parent']and au['nbytes']==P.stat().st_size and au['species']==pr['species']==pt['species']==b['species']
assert pt['source_master_sha256']==b['previous']and pt['source_author_sha256']==b['author']and pt['source_actual_final_pure_proof_sha256']==b['final']and pt['source_actual_initial_pure_proof_sha256']==b['initial']and pt['source_exact_original_ring_archive_sha256']==b['npz']
assert pt['actual_modified_stored_source_keys']==44 and pt['actual_old_cap_vertex_count']==11 and pt['actual_old_trunk_native_key_count']==55
if slug=='silk':
 assert i1['actual_all_840_root_safe_trunk_cap_feasibility_passed']and i1['actual_other_native_integer_dates_verified_unchanged_inherited']==776 and i1['new_exact_candidate_first_ring_sha256']==pt['actual_target_native_first_ring_payload_sha256']
 assert stock_sha=='a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4' and st['master_sha256']==b['previous'] and st['actual_reopened_wood_key_payloads_exact_byte_equal']==22731
else:
 assert i1['actual_all_root_safe_trunk_cap_feasibility_passed']and i1['actual_all_source_integer_frames']==840 and i1['actual_candidate_frames_with_possible_cap_exposure_count']==0 and i1['candidate_first_ring_payload_sha256']==pt['actual_target_native_first_ring_payload_sha256']
 assert 'Provisional'in au['status'] and st['native_master_sha256']==b['actual_parent']and st['native_author_sha256']==b['actual_author']and st['exact_previous_master_sha256']==b['previous']and st['actual_native_wood_absolute_payload_count']==31427 and st['actual_no_source_save_and_no_render']
 assert st['actual_native_ground_geometry_and_material_proof']['actual_original_ground_mesh_and_key_payload_hashes_exact'] and len(st['actual_native_ground_geometry_and_material_proof']['actual_f474_nine_forward_evaluated_triangle_bvh_hits'])==9
 for k in ('stable_axis_history','leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses','life_camera_rows','supported_juvenile_emergence_revision','gradual_dry_leaf_decline_revision','first_displayed_reproductive_crop_revision'):assert au[k]==pr[k]
assert pt['actual_other_original_keys_unchanged'] and pt['actual_all_old_noncap_vertices_and_cap_xy_exact']
D=bpy.data;S=bpy.context.scene;entry=S.frame_current;assert not D.libraries and len(S.objects)==b['actors']and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
assert S.camera.name==au['full_profile_camera']==pr['full_profile_camera']
base=old.parent.parent.parent;hpath=base/'structural-realism/jacaranda-v32-first-real-crop/verify_jac_v32_independent_stock.py'
apath=base/'structural-realism/jacaranda-v33-opaque-continued-bed-study/author_jac_v33_opaque_continued_bed_study_rna_v2.py'
H=prelude(apath,AH,"\nargs=sys.argv[sys.argv.index('--')+1:];assert len(args)==3")
N=prelude(hpath,STOCK_HELPER,"\nargs=sys.argv[sys.argv.index('--')+1:];assert len(args)==5")
camera=N['cam_sha'](S);assert camera==au['supported_juvenile_emergence_revision']['original_camera_native_action_sha256']
g=D.objects[bedq['actual_source_ground_actor']];assert g.data.name==bedq['actual_source_ground_mesh']
q=bedq['actual_source_native_relative_soil_shape_proof'];oldbed=same_shape(g);assert oldbed==[x['positions_sha256']for x in q['source_native_relative_shape_key_rows']]
gco,gcurve=H['curves'](g.data.shape_keys,5);assert hd(next(iter(gco.values())))==q['source_native_pressure_curve_5_key_handle_coordinate_sha256']
oldscene={o.name:H['obj_sig'](o)for o in S.objects};world=S.world;origcam=S.camera
W=au['stable_axis_history'];nodes={w['id']:D.objects[w['native_object']]for w in W};assert len(nodes)==b['axes']
roots=[i for i,o in nodes.items()if 'root toe'in o.name];assert roots==list(range(1,7))
for j in [0]+roots:assert topology(nodes[j].data)==i0['actual_trunk_and_root_native_topology_hashes'][str(j)]
organ_count=0
for kind in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses'):
 for w in au[kind]:
  o=D.objects[w['name']];assert o.parent==nodes[w['axis']]and o.parent_type=='OBJECT'and not o.constraints and not o.modifiers
  assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4'))
  organ_count+=1
assert organ_count==b['organs']
p0=nodes[0];key=p0.data.shape_keys;assert key and not key.use_relative and p0.name==pt['actual_original_wood_actor'] and len(p0.data.vertices)==143
datesig,ksig=key_sig(key)
patches={r['source_stored_native_key_index']:r for r in pt['actual_source_patch_rows']};assert len(patches)==44 and min(patches)==11
# Independent actual payload readback against exact prior archived arrays.
# No authored tree edit until all source keys pass, and original
# linear eval_time mapping is verified on every native axis.
root_before=[];nk=0
with np.load(archive,allow_pickle=False)as z:
 for i,w in enumerate(W):
  o=nodes[i];assert o.parent is None and not o.modifiers and not o.constraints
  d=z['axis_%04d_dates'%i];v=z['axis_%04d_rings'%i];k=o.data.shape_keys;assert k and not k.use_relative and len(k.key_blocks)==len(d)
  xy,sig=key_sig(k);assert np.array_equal(xy[:,0],d)and np.max(np.abs(xy[:,1]-[bb.frame for bb in k.key_blocks]))<.0001
  for j,bb in enumerate(k.key_blocks):
   ff=int(d[j]);assert j==0 or bb.interpolation=='KEY_LINEAR'
   assert bb.name=='Persistent topology • seed frame'if j==0 else (bb.name.startswith('Native continuity | ')and int(bb.name.rsplit(' ',1)[-1])==ff)
   vv=cols(bb.data,'co',3).reshape(v.shape[1:]);assert np.array_equal(vv,v[j]),(i,j)
   if i==0:root_before.append(vv.copy())
   nk+=1
  assert np.array_equal(cols(o.data.vertices,'co',3),v[0].reshape(-1,3))
 assert nk==b['keys']
 oldroot=np.asarray(root_before,dtype='f4');target=oldroot.copy()
 assert hd(oldroot[:,0])==pt['actual_original_native_first_ring_payload_sha256']
 dr=z['axis_0000_dates']
 for j,r in sorted(patches.items()):
  assert r['source_stored_frame']==int(dr[j])and hd(oldroot[j,0])==r['exact_original_native_first_ring_float32_sha256']
  zz=np.asarray(r['actual_target_new_Z_m'],dtype='f4');assert zz.shape==(11,)and np.isfinite(zz).all()
  target[j,0,:,2]=zz;assert hd(target[j,0])==r['exact_target_native_first_ring_float32_sha256']
 assert hd(target[:,0])==pt['actual_target_native_first_ring_payload_sha256']
 assert np.array_equal(target[:,1:],oldroot[:,1:])and np.array_equal(target[:,:,:,:2],oldroot[:,:,:,:2])and np.array_equal(target[0],oldroot[0])
 maxshift=float(np.max(np.abs(target.astype('f8')-oldroot.astype('f8'))))
 assert maxshift<.033 and maxshift>0.
 assert float(np.max(np.linalg.norm(target[:,0].astype('f8').mean(1)-oldroot[:,0].astype('f8').mean(1),axis=1)))<2.e-9
 # Write just eligible existing key payloads. Basis and every root toe
 # remain untouched. No transforms, topology, new objects or clocks.
 for j in sorted(patches):
  key.key_blocks[j].data.foreach_set('co',np.ascontiguousarray(target[j]).reshape(-1))
  assert np.array_equal(cols(key.key_blocks[j].data,'co',3).reshape(target[j].shape),target[j])
 p0.data.update()
 after=0;root_after=[]
 for i,w in enumerate(W):
  o=nodes[i];v=z['axis_%04d_rings'%i];k=o.data.shape_keys
  for j,bb in enumerate(k.key_blocks):
   vv=cols(bb.data,'co',3).reshape(v.shape[1:]);want=target[j]if i==0 else v[j];assert np.array_equal(vv,want),(i,j)
   if i==0:root_after.append(vv.copy())
   after+=1
  assert np.array_equal(cols(o.data.vertices,'co',3),v[0].reshape(-1,3))
 assert after==nk and hd(np.asarray(root_after)[:,0])==pt['actual_target_native_first_ring_payload_sha256']
xy,sig=key_sig(key);assert np.array_equal(xy,datesig)and sig==ksig
assert oldscene=={o.name:H['obj_sig'](o)for o in S.objects}
assert S.world==world and S.camera==origcam and S.frame_current==entry and N['cam_sha'](S)==camera
assert same_shape(g)==oldbed and H['curves'](g.data.shape_keys,5)[1]==gcurve
assert sha(P)==b['actual_parent']and sha(AP)==b['actual_author']and sha(old)==b['previous']
report=dict(scope='Native root-foot first cap seating only, exact previous natural branch/organ source retained. Physical root-safe all-integer pure candidate; native independent reopened and matched optics still necessary. No photorealism or lifecycle-film claim.',species=b['species'],actual_parent_master_sha256=b['actual_parent'],actual_parent_author_sha256=b['actual_author'],original_source_master_sha256=b['previous'],original_source_author_sha256=b['author'],source_stock_receipt_sha256=stock_sha,exact_readable_cap_patch_sha256=b['patch'],exact_all_840_pure_source_proof_sha256=b['final'],exact_original_wood_archive_sha256=b['npz'],actual_first_cap_actor=p0.name,actual_native_modified_cap_keys=len(patches),actual_native_original_other_wood_payload_count_unchanged=nk-44,actual_native_all_wood_payloads_independently_checked_before_after=nk,actual_native_source_dates_changed=[int(patches[j]['source_stored_frame'])for j in sorted(patches)],actual_cap_centroid_max_change_m=float(np.max(np.linalg.norm(target[:,0].astype('f8').mean(1)-oldroot[:,0].astype('f8').mean(1),axis=1))),actual_cap_max_vertex_vertical_shift_m=maxshift,actual_old_first_ring_sha256=pt['actual_original_native_first_ring_payload_sha256'],actual_new_first_ring_sha256=hd(target[:,0]),actual_original_noncap_cap_xy_basis_mesh_roots_exact=True,actual_all_original_actor_refs_transforms_materials_and_clock_exact=True,actual_original_native_organ_parent_actors=organ_count,actual_source_original_camera_native_action_sha256=camera,actual_original_relative_soil_key_and_pressure_action_exact=True,actual_native_scene_object_count=len(S.objects),actual_native_author_no_render=True)
assert 'local_root_safe_trunk_cap_seating_study'not in au
au['local_root_safe_trunk_cap_seating_study']=report;au['master']=out.name;au['status']+=' Separate root-safe trunk-foot seating study'
D.texts.new('Separate exact native root-safe trunk foot cap seating study').write(json.dumps(report,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
au['sha256']=sha(out);au['nbytes']=out.stat().st_size
with out.with_suffix('.author.json').open('x',encoding='utf-8')as f:f.write(json.dumps(au,ensure_ascii=False,indent=2)+'\n')
print('EXACT ACTUAL NATIVE ROOT-SAFE TRUNK FOOT STUDY',slug,au['sha256'],au['nbytes'],flush=True)
