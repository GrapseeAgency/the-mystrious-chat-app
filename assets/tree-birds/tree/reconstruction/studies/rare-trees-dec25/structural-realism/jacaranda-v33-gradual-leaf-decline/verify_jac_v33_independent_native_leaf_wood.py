"""Future one stock native V3.3 direct leaf/wood readback after actual author,
exact neutral identity and pure V32→V33 native trajectory proof. No render/save.
Full actor/key/donor native semantic signatures and owner-aware actual all-date
curve trajectory; a matched optical visual is separate."""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
V32='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
LH='cd0df2c940ade0633dda5f7792d4edbf5a86349a95d0d5da6f776f63ec388cc6'
CH='4a86fb0b1866e85d19eea55b2ccbb54216043e4c3a64a253a2ce03327387144e'
V32HELPER='ef5d0910cfeca8982cf84284ac745290a3d12361d64c8163d80138d2d5105453'
FORE='f9b73e3c1ec4d48ad12d08fa598b48419ccaea02c6f5a6fd8017cf095a21584d'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==8
out_arg,M,A,I,pure_arg,pure_sha,helper_arg,forecast_arg=args
for x in (M,A,I,pure_sha):assert len(x)==64 and all(c in '0123456789abcdef'for c in x)
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
out=Path(out_arg);pure=Path(pure_arg);helper=Path(helper_arg);forecast=Path(forecast_arg)
assert sha(P)==M and sha(AP)==A and sha(IP)==I and sha(pure)==pure_sha and sha(helper)==V32HELPER and sha(forecast)==FORE
assert not out.exists()and not out.is_symlink()and out.parent.is_dir()
au=read(AP);ident=read(IP);proof=read(pure);fcst=read(forecast)
assert au['sha256']==M and au['species']=='Jacaranda cuspidifolia Mart.'and 'Provisional'in au['status']
assert ident['clean_master_sha256']==M and ident['author_receipt_sha256']==A and ident['actual_private_browser_path_count']==0
r=au['gradual_dry_leaf_decline_revision']
assert r['exact_supported_first_life_predecessor_master_sha256']==V32 and r['exact_actual_v32_leaf_wood_stock_sha256']==LH and r['exact_actual_v32_crop_stock_sha256']==CH
assert r['actual_owner_aware_forecast_counts_and_dates_reproduced_from_native_written_knots']
assert proof['actual_native_v33_master_sha256']==M and proof['actual_native_v33_author_sha256']==A and proof['actual_stock_v32_leaf_wood_sha256']==LH and proof['actual_stock_v32_crop_sha256']==CH
assert proof['actual_exact_all_6128_written_leaf_scale_rotation_and_gate_arrays']==6128 and proof['actual_native_v32_master_sha256']==V32
assert proof['actual_original_owner_wood_flower_and_fruit_records_unchanged'] and proof['actual_all_original_organ_mesh_donors_unchanged']
assert proof['actual_existing_forecast_sha256']==FORE and proof['actual_parent_aware_forecast_all_selected_source_dates_exact']
# Only the already reviewed exact native signature helper definitions are
# loaded; its V3.2 executable argument validation and scene checks are not.
s=helper.read_text();marker="\nargs=sys.argv[sys.argv.index('--')+1:];assert len(args)==5";assert s.count(marker)==1
ns={'__name__':'prior_exact_native_stock_signatures'}
exec(compile(s.split(marker)[0],helper.name,'exec'),ns)
S=bpy.context.scene;D=bpy.data;assert len(S.objects)==9914 and not D.libraries
assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera.name==au['full_profile_camera']
camera=ns['cam_sha'](S);assert camera==au['supported_juvenile_emergence_revision']['original_camera_native_action_sha256']
W=au['stable_axis_history'];nodes={w['id']:D.objects[w['native_object']]for w in W};assert len(nodes)==802
wood={};leaves={};donors={};owner_series={};keys_h=hashlib.sha256();key_count=0
newtotal=np.zeros(840);newvis=np.zeros(840,dtype='i4')
for i,w in enumerate(W):
 o=nodes[i];assert o.parent is None and o.type=='MESH'and not o.modifiers and not o.constraints
 c=ns['channels'](o);wood[o.name]=ns['rec'](o,c)
 g=ns['cv'](c['scale',0])if ('scale',0)in c else np.ones(840)
 if ('scale',0)in c:assert all(np.array_equal(g,ns['cv'](c['scale',k]))for k in (1,2))
 owner_series[i]=(g,ns['gate'](c))
 key=o.data.shape_keys;assert key and not key.use_relative
 for b in key.key_blocks:
  v=ns['cols'](b.data,'co',3);keys_h.update(ns['j']([i,b.name,len(v),ns['h'](v.tobytes())]));key_count+=1
assert key_count==31427 and keys_h.hexdigest()==proof['actual_native_wood_key_payload_group_sha256']
for w in au['leaf_anchor_witnesses']:
 o=D.objects[w['name']];assert o.type=='MESH'and o.parent==nodes[w['axis']]and o.parent_type=='OBJECT'
 assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4'))and not o.modifiers and not o.constraints
 c=ns['channels'](o);leaves[o.name]=ns['rec'](o,c)
 if o.data.name not in donors:donors[o.data.name]=ns['geom'](o.data)
 new=ns['mass'](c,owner_series[w['axis']]);newtotal+=new;newvis+=new>.06
assert len(wood)==802 and len(leaves)==6128 and len(donors)==7
wd=ns['digest_rows'](wood);ld=ns['digest_rows'](leaves);md=ns['digest_rows'](donors)
assert wd==proof['actual_native_v33_actor_group_sha256']['wood']and ld==proof['actual_native_v33_actor_group_sha256']['leaf']
assert md==proof['actual_native_v33_shared_organ_geometry_sha256']['leaf']
for f,old,new,on,nn in fcst['selected_source_dates']:
 assert abs(float(newtotal[f-1])-new)<5.e-6 and int(newvis[f-1])==nn
windows=[]
for x in fcst['decline_windows']:
 lo,hi=x['window'];b=newtotal[lo-1:hi];peak=float(np.max(-np.diff(b)))
 assert abs(peak-x['new_peak_single_frame_decline'])<5.e-6
 assert abs(float(b[0])-x['same_initial_aggregate'])<5.e-6 and abs(float(b[-1])-x['same_dry_endpoint'])<5.e-6
 windows.append(dict(window=[lo,hi],actual_native_initial_aggregate=float(b[0]),actual_native_endpoint_aggregate=float(b[-1]),actual_native_peak_single_frame_decline=peak))
assert sha(P)==M and sha(AP)==A and sha(IP)==I and len(S.objects)==9914
result=dict(scope='Independent native Blender V3.3 leaf-wood source readback and true owner-aware native curve trajectory. Source scale proxy, not physical detachment, photo or visual acceptance.',native_master_sha256=M,native_author_sha256=A,neutral_identity_sha256=I,native_stock=bpy.app.version_string,actual_prior_v32_leaf_wood_sha256=LH,actual_prior_v32_crop_sha256=CH,actual_v33_pure_trajectory_sha256=pure_sha,actual_prior_forecast_sha256=FORE,actual_native_scene_objects=9914,actual_native_camera_native_action_sha256=camera,actual_native_original_wood_absolute_key_payloads_byte_equal_count=key_count,actual_native_wood_key_group_sha256=keys_h.hexdigest(),actual_native_v33_wood_curve_digest_sha256=wd,actual_native_v33_leaf_curve_owner_digest_sha256=ld,actual_native_v33_leaf_donor_geometry_digest_sha256=md,actual_native_leaf_actors=6128,actual_native_shared_leaf_donors=7,actual_native_owner_aware_all_forecast_selected_dates_passed=True,actual_native_owner_aware_decline_windows=windows,actual_native_candidate_source_inputs_and_written_trajectories_verified=True)
with out.open('x',encoding='utf-8')as q:q.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('EXACT V3.3 INDEPENDENT STOCK LEAF-WOOD',sha(out),flush=True)
