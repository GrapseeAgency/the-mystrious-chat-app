"""Actual strict PNG matched V32/V33 optical pair receipt, no image editing.
Verifies actual exact same native camera/render config and source-frame proof,
then measures decoded genuine RGB change. Visual acceptance is separate.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from PIL import Image
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
assert len(sys.argv)==7
old=Path(sys.argv[1]);new=Path(sys.argv[2]);shot=sys.argv[3];frame=int(sys.argv[4]);oldproof=sys.argv[5];newproof=sys.argv[6]
slices={'first-decline':[451,462,474],'second-decline':[702,726,774],'first-crop':[510,594,774]}
assert shot in slices and frame in slices[shot]
rows=[];images=[];native=[]
for role,slot,ds,master in [('V32',old,oldproof,'f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'),('V33',new,newproof,'78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369')]:
 stem='%s-%s-f%04d'%(role.lower(),shot,frame);o=slot/'strict-critical-only-matched-profile'
 proof=o/(stem+'-strict-proof.json');png=o/(stem+'-strict.png')
 assert sha(proof)==ds;v=read(proof)
 assert v['role']==role and v['source_master_sha256']==master and v['shot_id']==shot and v['native_source_frame']==frame
 assert v['same_native_render_settings_exact']and v['decoded_RGB_exact']and v['oriented_RGB_exact']and v['remaining_metadata_chunks']==0
 assert sha(png)==v['strict_png_sha256']
 r=slot/'frames'/(stem+'.json');g=slot/'frames'/(stem+'-source-geometry.json')
 assert sha(r)==v['actual_native_receipt_sha256']and sha(g)==v['actual_native_geometry_sha256']
 q=read(r);gg=read(g)
 assert q['role']==role and q['native_source_sha256']==master and q['shot']==shot and q['native_source_frame']==frame
 assert q['source_objects_retained']==9914 and q['source_actor_omissions']==0 and q['dimensions']==[360,612]
 assert q['native_seed']==579 and q['samples']==16 and q['native_denoising']=='OPENIMAGEDENOISE' and q['same_fixed_camera_and_render_config_for_both_source_versions']
 assert not q['adaptive_sampling']and not q['motion_blur']and not q['film_transparent']
 with Image.open(png)as img:
  img.load();assert img.mode=='RGB'and img.size==(360,612)
  a=np.asarray(img).copy(); assert hashlib.sha256(a.tobytes()).hexdigest()==v['decoded_RGB_sha256']
 images.append(a);native.append(q)
 rows.append(dict(role=role,source_master_sha256=master,strict_png_sha256=sha(png),strict_proof_sha256=ds,actual_native_receipt_sha256=sha(r),actual_native_geometry_sha256=sha(g),actual_source_visible_nonzero_counts=gg['actual_visible_nonzero_source_counts'],actual_source_hidden_true_zero_counts=gg['actual_hidden_true_zero_source_counts']))
same=('actual_v32_baseline_plan_sha256','actual_v33_candidate_plan_sha256','actual_render_camera_matrix','actual_render_camera_ortho_scale_m','dimensions','samples','native_seed','native_denoising','adaptive_sampling','motion_blur','film_transparent','stock_blender')
assert all(native[0][k]==native[1][k]for k in same)
assert all(rows[0]['actual_source_visible_nonzero_counts'][k]==rows[1]['actual_source_visible_nonzero_counts'][k]for k in('wood','bloom','fruit'))
x,y=images;diff=np.abs(x.astype('i2')-y.astype('i2'));channelmax=np.max(diff,axis=2)
print(json.dumps(dict(scope='Actual matched native strict RGB optical pair at one exact source date. Same fixed camera/intrinsics, sampling/seed/engine, actual source actors and exact current source provenance. Pixel difference is descriptive, not a realism judgment or physical leaf area proof.',shot=shot,actual_source_frame=frame,actual_pair_rows=rows,actual_same_native_render_settings={k:native[0][k]for k in same},actual_decoded_RGB_pixel_count=int(channelmax.size),actual_pixel_nonzero_RGB_difference_count=int(np.count_nonzero(channelmax)),actual_pixel_difference_gt_3_levels_count=int(np.count_nonzero(channelmax>3)),actual_mean_abs_channel_difference=float(diff.mean()),actual_maximum_channel_difference=int(diff.max()),human_visual_review_required=True),ensure_ascii=False,indent=2))
