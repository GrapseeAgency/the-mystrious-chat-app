"""Actual V3.2 exact source-only fixed whole-tree frame plan.
One short dated slice (first-decline, second-decline or first-crop) only.
Uses prior exact projection helper without changing its saved source.
Derive one common padded frame if needed; no camera or native scene save.
Future V3.3 is deliberately not accepted until actual independent stock."""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
M='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
A='5b69a6c440b57d015897ec11518b4718c798f8bf2fc5799ddc3141cb6e25678b'
I='3eb5a98f4387407bf01d5874b012cd6a92d11e8a8b997f39e8fe2ad2228b1658'
PURE='3a28609bf75d76db4e612e9d659b2786311834cc45dcb1d2288f3b84bf368d0e'
HELPER='5d38d54242ce37b6f233713a71ae6b9cdbc541ae52aafffc3536218e7e91e420'
SLICES={'first-decline':[451,462,474],'second-decline':[702,726,774],'first-crop':[510,594,774]}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==5
shot,out_arg,lh,ch,helper_arg=args;assert shot in SLICES
out=Path(out_arg);helper=Path(helper_arg);assert sha(helper)==HELPER and not out.exists()and not out.is_symlink()and out.parent.is_dir()
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
assert sha(P)==M and sha(AP)==A and sha(IP)==I
a=read(AP);ident=read(IP)
assert a['sha256']==M and a['species']=='Jacaranda cuspidifolia Mart.'and 'Provisional'in a['status']
assert ident['clean_master_sha256']==M and ident['author_receipt_sha256']==A and ident['actual_private_browser_path_count']==0
for phase,d in [('leaf-wood',lh),('crop',ch)]:
 p=P.parent/('independent-stock-v32-'+phase+'-attempt1')/('native-v32-'+phase+'-reopen.json')
 assert sha(p)==d;r=read(p)
 assert r['phase']==phase and r['native_master_sha256']==M and r['native_author_sha256']==A and r['neutral_identity_sha256']==I
 assert r['native_stock']=='4.3.2'and r['actual_native_scene_objects']==9914 and r['exact_pure_v31_v32_semantic_comparison_sha256']==PURE
 if phase=='leaf-wood':assert r['actual_existing_parent_aware_v33_forecast_input_exact']
 else:assert r['all_new_current_crop_actions_match_actual_pure_source_audit']and r['actual_prior_unshown_dry_crop_actor_count_hidden_and_zero']==118
assert a['first_displayed_reproductive_crop_revision']['actual_native_capsule_pairs']==160
ns={'__name__':'bounded_original_camera_helper'}
exec(compile(helper.read_text(),helper.name,'exec'),ns)
ns['DATES']=tuple(SLICES[shot])
S=bpy.context.scene;D=bpy.data;entry=S.frame_current;orig=S.camera;dims=(S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)
assert len(S.objects)==9914 and not D.libraries and S.camera.name==a['full_profile_camera']
def transform_bounds(bb,old,new):
 # Current exact temporary camera has same original matrix, sensor, shifts;
 # only orthographic scale may widen. Reproject original normalized bounds
 # through actual source local camera frame, no actor source changes.
 x0,x1,y0,y1=old;X0,X1,Y0,Y1=new
 p=[x0+bb[0]*(x1-x0),x0+bb[1]*(x1-x0),y0+bb[2]*(y1-y0),y0+bb[3]*(y1-y0)]
 return [(p[0]-X0)/(X1-X0),(p[1]-X0)/(X1-X0),(p[2]-Y0)/(Y1-Y0),(p[3]-Y0)/(Y1-Y0)]
try:
 S.render.resolution_x=360;S.render.resolution_y=612;S.render.resolution_percentage=100
 camera=ns['frozen_original'](a);poses=ns['projection'](a,camera)
 b=np.asarray([x['conservative_actual_visible_native_mesh_bbox_projected_bounds']for x in poses.values()])
 union=[float(b[:,0].min()),float(b[:,1].max()),float(b[:,2].min()),float(b[:,3].max())]
 old=camera['native_original_camera_local_frame_bounds'];margin=.035
 def safe(x):return x[0]>=margin and x[1]<=1-margin and x[2]>=margin and x[3]<=1-margin
 factor=1.
 while not safe(transform_bounds(union,old,[v*factor for v in old])):
  factor+=.025
  assert factor<1.70,'Original camera cannot retain whole source in reasonable same-orientation padded frame; review without cropping.'
 # Independent actual Blender camera intrinsics from a temporary unlinked
 # datablock copy, removed immediately; never changes the scene's camera.
 if factor>1.:
  c=orig.data.copy()
  try:
   c.ortho_scale=camera['ortho_scale_m']*factor
   v=np.asarray([list(x)for x in c.view_frame(scene=S)],dtype='f8')
   new=[float(v[:,0].min()),float(v[:,0].max()),float(v[:,1].min()),float(v[:,1].max())]
   assert np.max(np.abs(np.asarray(new)-np.asarray(old)*factor))<5.e-5
  finally:D.cameras.remove(c)
 else:new=old[:]
 common={**camera,'ortho_scale_m':float(camera['ortho_scale_m']*factor),'native_original_camera_local_frame_bounds':new}
 corrected={f:transform_bounds(q['conservative_actual_visible_native_mesh_bbox_projected_bounds'],old,new)for f,q in poses.items()}
 actual_union=transform_bounds(union,old,new);assert safe(actual_union)
 result=dict(scope='Actual native V3.2 conservative projected bounding boxes from original fixed f451 source camera, one common aperture with measured padding. No native rendered frame, no optical realism or app claim. Future candidate must show the same exact camera projection and use same basis.',shot=shot,native_source_sha256=M,actual_author_receipt_sha256=A,actual_neutral_identity_sha256=I,actual_stock_leaf_wood_sha256=lh,actual_stock_crop_sha256=ch,source_dates=SLICES[shot],exact_original_fixed_camera_helper_sha256=HELPER,original_fixed_camera=camera,fixed_camera=common,uniform_common_orthographic_widening_factor=factor,actual_original_projected_source_union=union,actual_native_bbox_visibility_witnesses=poses,actual_common_fixed_bbox_projected_bounds=corrected,actual_common_fixed_projection_union=actual_union,actual_common_whole_plant_bbox_with_margin=True,no_original_native_scene_camera_modified_or_saved=True,candidate_future_actual_stock_and_common_view_required=True)
finally:
 S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=dims;S.frame_set(entry);bpy.context.view_layer.update();assert S.camera==orig and len(S.objects)==9914
assert sha(P)==M and sha(AP)==A and sha(IP)==I
with out.open('x',encoding='utf-8')as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('ACTUAL V3.2 BOUNDED FIXED NATIVE PROFILE PLAN',shot,sha(out),flush=True)
