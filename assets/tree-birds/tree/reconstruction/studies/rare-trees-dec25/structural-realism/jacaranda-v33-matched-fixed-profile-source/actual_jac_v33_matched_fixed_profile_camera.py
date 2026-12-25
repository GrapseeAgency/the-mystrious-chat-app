"""Exact actual stock-verified V3.3 matched current V32 whole-profile camera.
One named three-date slice; use exact actual V32 fixed view unchanged.
No separated candidate zoom/crop, render or scene save."""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
M='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369'
A='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f'
I='e6b1ae41a5511a1fafea5f6e7497a782f92fd452719c91d265d4080e91d99a85'
PURE='4cb3eccdebafd449a58d97488a0f78b4c1d695f491ed0c3f10711bb5c8ca0f35'
STOCK='e11b78772eca8fa5cf9123976f39f13835081a813890284ad5b38026d1beb03e'
OLD='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
OLDA='5b69a6c440b57d015897ec11518b4718c798f8bf2fc5799ddc3141cb6e25678b'
OLDI='3eb5a98f4387407bf01d5874b012cd6a92d11e8a8b997f39e8fe2ad2228b1658'
LH='cd0df2c940ade0633dda5f7792d4edbf5a86349a95d0d5da6f776f63ec388cc6';CH='4a86fb0b1866e85d19eea55b2ccbb54216043e4c3a64a253a2ce03327387144e'
HELPER='5d38d54242ce37b6f233713a71ae6b9cdbc541ae52aafffc3536218e7e91e420'
SLICES={'first-decline':[451,462,474],'second-decline':[702,726,774],'first-crop':[510,594,774]}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def bounds(v):
 a=np.asarray(v,dtype='f8');return [float(a[:,0].min()),float(a[:,1].max()),float(a[:,2].min()),float(a[:,3].max())]
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==5
shot,out_arg,old_arg,old_sha,helper_arg=args;assert shot in SLICES
out=Path(out_arg);oldp=Path(old_arg);helper=Path(helper_arg)
assert not out.exists()and not out.is_symlink()and out.parent.is_dir()
assert sha(oldp)==old_sha and sha(helper)==HELPER
p=Path(bpy.data.filepath);ap=p.with_suffix('.author.json');ip=p.parent/'neutral-factory-ui-identity-proof.json'
assert sha(p)==M and sha(ap)==A and sha(ip)==I
a=read(ap);ident=read(ip);old=read(oldp)
assert a['sha256']==M and a['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional'in a['status']
assert ident['clean_master_sha256']==M and ident['author_receipt_sha256']==A and ident['actual_private_browser_path_count']==0
stock=p.parent/'independent-stock-v33-leaf-wood-attempt1/native-v33-leaf-wood-reopen.json';assert sha(stock)==STOCK
r=read(stock);assert r['native_master_sha256']==M and r['native_author_sha256']==A and r['neutral_identity_sha256']==I
assert r['native_stock']=='4.3.2' and r['actual_native_scene_objects']==9914 and r['actual_native_candidate_source_inputs_and_written_trajectories_verified']
assert r['actual_v33_pure_trajectory_sha256']==PURE and r['actual_prior_v32_leaf_wood_sha256']==LH and r['actual_prior_v32_crop_sha256']==CH
assert old['native_source_sha256']==OLD and old['actual_author_receipt_sha256']==OLDA and old['actual_neutral_identity_sha256']==OLDI
assert old['actual_stock_leaf_wood_sha256']==LH and old['actual_stock_crop_sha256']==CH and old['source_dates']==SLICES[shot]and old['shot']==shot
assert old['actual_common_whole_plant_bbox_with_margin']and old['no_original_native_scene_camera_modified_or_saved']
rev=a['gradual_dry_leaf_decline_revision'];assert rev['exact_supported_first_life_predecessor_master_sha256']==OLD
assert rev['actual_owner_aware_forecast_counts_and_dates_reproduced_from_native_written_knots'] and rev['all_source_wood_and_leaf_owner_gates_and_outside_window_aggregate_dates_exact']
ns={'__name__':'exact_matched_camera_helper'}
exec(compile(helper.read_text(),helper.name,'exec'),ns)
ns['DATES']=tuple(SLICES[shot])
S=bpy.context.scene;D=bpy.data;orig=S.camera;entry=S.frame_current;dims=(S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)
assert not D.libraries and len(S.objects)==9914 and S.camera.name==a['full_profile_camera']
try:
 S.render.resolution_x=360;S.render.resolution_y=612;S.render.resolution_percentage=100
 orig_camera=ns['frozen_original'](a);assert orig_camera==old['original_fixed_camera']
 fixed=old['fixed_camera']
 assert fixed['matrix_world']==orig_camera['matrix_world']and fixed['portrait_dimensions']==[360,612]and not fixed['dof']
 poses=ns['projection'](a,fixed)
 union=bounds([v['conservative_actual_visible_native_mesh_bbox_projected_bounds']for v in poses.values()])
 both=bounds([union,old['actual_common_fixed_projection_union']]);margin=.035
 allow=both[0]>=margin and both[1]<=1-margin and both[2]>=margin and both[3]<=1-margin
 comparisons={}
 for f in SLICES[shot]:
  x=old['actual_native_bbox_visibility_witnesses'][str(f)]['actual_native_nonzero_visible_actor_counts']
  y=poses[str(f)]['actual_native_nonzero_visible_actor_counts']
  assert all(x.get(k,0)==y.get(k,0)for k in ('wood','bloom','fruit'))
  comparisons[str(f)]=dict(original_V32_native_nonzero_visible_leaf_actors=x.get('leaf',0),gradual_V33_native_nonzero_visible_leaf_actors=y.get('leaf',0),all_original_nonleaf_visible_actor_counts_equal=True)
 if shot=='first-decline':assert comparisons['451']['original_V32_native_nonzero_visible_leaf_actors']==comparisons['451']['gradual_V33_native_nonzero_visible_leaf_actors']
 result=dict(scope='Actual independently stock-verified V3.3 candidate exact same V32 temporary fixed camera projection. Real source bbox and native gate counts only, no actual image or physical leaf detachment. If either source violates margin, review one common widened camera for both, never individually zoom.',shot=shot,native_source_sha256=M,actual_author_receipt_sha256=A,actual_neutral_identity_sha256=I,actual_native_stock_leaf_wood_sha256=STOCK,actual_pure_trajectory_sha256=PURE,actual_baseline_source_sha256=OLD,actual_baseline_fixed_camera_plan_sha256=old_sha,exact_original_fixed_camera_helper_sha256=HELPER,source_dates=SLICES[shot],original_fixed_camera=orig_camera,fixed_camera=fixed,actual_native_bbox_visibility_witnesses=poses,actual_candidate_fixed_projection_union=union,actual_joint_baseline_candidate_fixed_projection_union=both,actual_common_whole_plant_bbox_with_margin=allow,common_wider_camera_review_required=not allow,actual_source_visibility_comparison=comparisons,original_source_camera_preserved=True)
finally:
 S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=dims;S.frame_set(entry);bpy.context.view_layer.update();assert S.camera==orig and len(S.objects)==9914
assert sha(p)==M and sha(ap)==A and sha(ip)==I
with out.open('x',encoding='utf-8')as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('ACTUAL V3.3 MATCHED V32 FIXED CAMERA',shot,'allow',allow,sha(out),flush=True)
