"""Future exact Jac V33 opaque-bed additive late leaf timing author.
Separate source-only study; first dry/bloom, actual leaf meshes/parents,
old rotations/location/wind, all other actors/fruits/woods/cameras and
whole source clock kept. Uses actual existing FCurve bulk update method
proven in native V33, actual six full independent pure source receipts.
No Blender launch in source turn. Actual native/optical readback required.
"""
from pathlib import Path
import bpy,numpy as np,json,hashlib,sys,ast
MASTER='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f';AUTHOR='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf'
OLD='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369';OLDA='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f';STOCK='1e7e8e4ddd3062a7d451666eb21a68de6df217c9bc1b225835a78ee4bb0a8c60'
PLAN='69e8330d80eaf09560d6de37366fb25e6c5b7883dbe1984dc7a47981bac3bc2b'
KERNEL='2eb38f88b36bcf3d8c6272869f729be7c887e605a5f5c1e311436ff5a2704088';HELPER='0ded996358274b0720dcab44dc5b305d96f6def0b8e195635abc8c811f6de665';BULK='d4b6e3c645748636cf9d99e26a1d84069dfd41d77a88d744617daa4dbf758336'
EDIT=('scale','hide_render','hide_viewport')
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def h(v):return hashlib.sha256(v).hexdigest()
def hs(v):return h(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def cols(c,k,w,d='f4'):
 a=np.empty(len(c)*w,dtype=d);c.foreach_get(k,a);return a.reshape(-1,w)
def co(f):return cols(f.keyframe_points,'co',2)
def action(o):assert o.animation_data and o.animation_data.action;return o.animation_data.action
def fc(o,p,j):
 f=action(o).fcurves.find(p,index=j);assert f is not None;return f
def module(p,expected):
 assert sha(p)==expected;N={'__name__':'exact_source_definitions'};exec(compile(p.read_bytes(),p.name,'exec'),N);return N
def load_proof(plan,proof,expected_proof_sha):
 assert len(expected_proof_sha)==64 and all(c in '0123456789abcdef'for c in expected_proof_sha)and sha(plan)==PLAN and sha(proof)==expected_proof_sha;a=read(plan);q=read(proof)
 assert a['source_master_sha256']==q['source_master_sha256']==OLD and a['source_author_sha256']==q['source_author_sha256']==OLDA and q['exact_actual_source_cohort_plan_sha256']==PLAN and q['exact_late_leaf_kernel_sha256']==KERNEL and q['actual_complete_source_proof_pass'] and q['actual_no_collective_decline_regression_on_either_one_or_12_frames']
 assert len(a['actual_each_existing_leaf_site_plan'])==q['actual_existing_source_leaf_actors']==6128 and q['actual_old_new_nontrivial_integer_gate_pop_count'][1]==0
 R=[]
 for i,x in enumerate(q['actual_twelve_exact_chunk_receipts']):
  lo=512*i;hi=min(6127,lo+511);assert x['range']==[lo,hi]
  e=proof.parent.parent/('actual-jac-late-leaf-cache-replay-%04d-%04d-attempt1'%(lo,hi))/'proof.json';assert x['path']==e.relative_to(proof.parent.parent).as_posix() and sha(e)==x['sha256'] and e.stat().st_size==x['bytes']
  r=read(e);assert r['actual_source_plan_sha256']==PLAN and r['actual_kernel_sha256']==KERNEL and r['actual_actor_ordinal_range_inclusive']==[lo,hi] and r['actual_chunk_checks_pass']
  R+=r['actual_source_new_exact_native_key_receipts']
 assert [r['actor_index']for r in R]==list(range(6128))
 return a,q,R
def snapshot_other(H,S,leaves):
 meshes={o.data.name:o.data for o in S.objects if o.type=='MESH'}
 others={o.name:H['actor'](o,False)for o in S.objects if o.name not in leaves}
 cameras={o.name:[H['actor'](o),H['native_actions'](o.data),o.data.type,o.data.lens,o.data.ortho_scale,o.data.clip_start,o.data.clip_end]for o in S.objects if o.type=='CAMERA'}
 return dict(original_all_native_mesh_geometry_material_and_shape_keys_sha256=hs({n:H['skin'](m)for n,m in meshes.items()}),original_all_other_native_actors_sha256=hs(others),original_camera_native_source_sha256=hs(cameras),original_scene_clock=[S.frame_start,S.frame_end,S.render.fps],original_source_camera=S.camera.name,original_source_world=S.world.name,original_scene_object_count=len(S.objects))
def leaf_preserve(H,o):
 return dict(actor=o.name,data=o.data.name,parent=o.parent.name,parent_type=o.parent_type,matrix_parent_inverse=tuple(tuple(x)for x in o.matrix_parent_inverse),original_unedited_action_sha256=H['native_actions'](o,EDIT),original_material_names=[m.name for m in o.data.materials],original_collections=sorted(c.name for c in o.users_collection),modifiers=[(x.name,x.type)for x in o.modifiers],constraints=[(x.name,x.type)for x in o.constraints])
def bulk(bulkfile):
 assert sha(bulkfile)==BULK
 t=ast.parse(bulkfile.read_text());f=[x for x in t.body if isinstance(x,ast.FunctionDef)and x.name=='replace_curve'];assert len(f)==1
 B=dict(bpy=bpy,np=np,fc=fc,co=co,enum_read_bulk=None,enum_write_bulk=None,native_updates={'fcurves_retained_and_updated_in_place':0,'new_native_keyframe_points':0,'removed_obsolete_native_gate_points':0,'full_actual_native_written_point_value_checks':0,'actual_native_written_interpolation_checks':0})
 exec(compile(ast.Module(body=f,type_ignores=[]),bulkfile.name,'exec'),B);return B
def run():
 args=sys.argv[sys.argv.index('--')+1:];assert len(args)==8
 plan,proof=map(Path,args[:2]);proofsha=args[2];kernel,helper,bulkfile,stock,out=map(Path,args[3:])
 assert sha(stock)==STOCK and sha(kernel)==KERNEL;s=read(stock);assert s['native_master_sha256']==MASTER and s['native_author_sha256']==AUTHOR and s['actual_native_wood_absolute_payload_count']==31427
 a,q,R=load_proof(plan,proof,proofsha);K=module(kernel,KERNEL);H=module(helper,HELPER);B=bulk(bulkfile)
 P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');assert sha(P)==MASTER and sha(AP)==AUTHOR and out.parent.is_dir()and not out.exists()and not out.with_suffix('.author.json').exists()
 A=read(AP);assert A['sha256']==MASTER and 'Provisional'in A['status'];D=bpy.data;S=bpy.context.scene;entry=S.frame_current
 assert len(S.objects)==9915 and not D.libraries and S.camera.name==A['full_profile_camera'] and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
 W=A['stable_axis_history'];leaves=A['leaf_anchor_witnesses'];assert len(leaves)==6128
 original=snapshot_other(H,S,{w['name']for w in leaves});orig={}
 for p,r,w in zip(a['actual_each_existing_leaf_site_plan'],R,leaves):
  o=D.objects[w['name']];assert p['actor']==r['actor']==o.name and p['axis']==w['axis'] and p['station']==w['station'] and o.parent==D.objects[W[w['axis']]['native_object']]and o.parent_type=='OBJECT'
  assert H['owner_rna'](o)==p['exact_old_native_actor_action_sha256']==r['actual_existing_original_native_actor_action_sha256']
  assert not o.modifiers and not o.constraints and np.array_equal(np.asarray(o.matrix_parent_inverse),np.eye(4))
  orig[o.name]=leaf_preserve(H,o)
 rows=[]
 for p,r,w in zip(a['actual_each_existing_leaf_site_plan'],R,leaves):
  o=D.objects[w['name']];old=[co(fc(o,'scale',j))for j in range(3)];gate=co(fc(o,'hide_render',0));assert [hd(x)for x in old]==p['exact_old_scale_xyz_keys_sha256'] and hd(gate)==p['exact_old_visibility_constant_key_sha256']and np.array_equal(gate,co(fc(o,'hide_viewport',0)))
  new,ng=K['trajectory'](old,gate,p['actual_two_existing_site_plan'])
  assert [hd(x)for x in new]==r['exact_new_native_scale_xyz_key_sha256']and hd(ng)==r['exact_new_native_constant_gate_sha256']
  for j,x in enumerate(new):
   f=fc(o,'scale',j);assert np.all(x[:,0]==x[:,0].astype('i4'))
   if not np.array_equal(co(f),x):B['replace_curve'](o,'scale',j,x,'LINEAR')
  if not np.array_equal(gate,ng):
   B['replace_curve'](o,'hide_render',0,ng,'CONSTANT');B['replace_curve'](o,'hide_viewport',0,ng,'CONSTANT')
  assert [hd(co(fc(o,'scale',j)))for j in range(3)]==r['exact_new_native_scale_xyz_key_sha256']and hd(co(fc(o,'hide_render',0)))==hd(co(fc(o,'hide_viewport',0)))==r['exact_new_native_constant_gate_sha256']
  assert leaf_preserve(H,o)==orig[o.name]
  rows.append([o.name,r['exact_new_native_scale_xyz_key_sha256'],r['exact_new_native_constant_gate_sha256']])
 S.frame_set(entry);bpy.context.view_layer.update();assert snapshot_other(H,S,{w['name']for w in leaves})==original
 assert sha(P)==MASTER and sha(AP)==AUTHOR and sha(plan)==PLAN and sha(proof)==proofsha and sha(stock)==STOCK
 report=dict(scope='Separate native exact-input additive late existing Jac leaf scale/gate source timing only. All earlier accepted first season source, existing organ meshes and fixed native owners/location/old rotation, ground, fruit, bloom, camera retained. New late decline redistributed to preserve non-regressing collective rate plus slower individual curve; return gradual. No actual new falling leaf physics or optical production claim.',source_master_sha256=MASTER,source_author_sha256=AUTHOR,exact_original_leaf_source_master_sha256=OLD,exact_original_leaf_source_author_sha256=OLDA,exact_actual_parent_stock_receipt_sha256=STOCK,exact_actual_cohort_plan_sha256=PLAN,exact_complete_actual_pure_source_proof_sha256=proofsha,exact_late_leaf_source_kernel_sha256=KERNEL,exact_native_prior_efficient_curve_bulk_source_sha256=BULK,actual_native_current_leaf_actor_count=len(rows),actual_before_all_mesh_data_other_actors_and_camera_sha256=original,actual_old_leaf_unedited_action_owner_and_geometry_sha256=hs(orig),actual_new_native_leaf_scale_and_gate_source_sha256=hs(rows),actual_bulk_native_curve_counters=B['native_updates'],actual_source_all_changed_half_date_proof=q['actual_all_6128_complete_changed_half_frame_leaf_pose_checks'],actual_first_dry_curve_prior_source_and_endpoints_preserved=True,actual_no_native_geometry_or_original_appearance_asset_change=True,actual_native_source_saved_no_render=True)
 assert 'separate_jac_late_leaf_motion_redistributed'not in A;A['separate_jac_late_leaf_motion_redistributed']=report;A['master']=out.name;A['status']+=' Separate exact later source leaf motion redistribution'
 D.texts.new('Separate Jac later seasonal leaf timing source proof').write(json.dumps(report,ensure_ascii=False,indent=2))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
 A['sha256']=sha(out);A['nbytes']=out.stat().st_size
 with out.with_suffix('.author.json').open('x',encoding='utf-8')as f:f.write(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
 print('EXACT ACTUAL NATIVE JAC LATE LEAF REDISTRIBUTION SOURCE',A['sha256'],A['nbytes'],flush=True)
if __name__=='__main__':run()
