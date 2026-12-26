"""Exact analytical original recipe fold interpolation response for each
existing actual adult donor group. The actual old basis/target hashes
remain pinned and actual native coordinates still require readback.
Rigor: for axis rotation R(theta), the old straight chord operator in
the original unbroadened source metric has singular values (1,r,r),
r=sqrt(1-2t(1-t)(1-cos(theta))). With eight correction segments, each
new local interpolant is a chord between adjacent true arc samples:
r_min=cos(abs(theta)/(2*8)). Every line and blade area has conservative
bounds, independent actual point orientation; endpoint residual in the
native float32 source must be separately measured, not assumed zero.
"""
from pathlib import Path
import json,hashlib,math,sys
import numpy as np
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def main(folder):
 prior=folder.resolve().parent/'actual-mature-organ-wood-seat-study'
 audit=prior/'actual-native-leaf-pinna-selective-seat-v3-attempt2/silk-actual-leaf-pinna-seat-candidate.json'
 forecast=prior/'actual-leaf-pinna-source-recipe-seat-forecast-v2-attempt1/silk-source-recipe-seat-forecast.json'
 kernel=folder/'actual_source_nyctinasty_rotational_correction_kernel_v2.py'
 assert sha(audit)=='ff3053915bf8321f041b0faec70c125d88f453cf61fb8f19980b89d86184f0cc' and sha(forecast)=='de1684148db92ccb26b8ac7b7767765764a996f3bf69963860e8ed42c974e51f'and sha(kernel)=='a3f2c4fe78e6829c2902273471588fea25002accd0a404e27ef18c56ba957023'
 a=read(audit);f=read(forecast);ker={};exec(compile(kernel.read_bytes(),kernel.name,'exec'),ker)
 rr=[]
 for r in a['actual_source_donor_root_seat_rows']:
  w=next(x for x in f['source_recipe_pinna_rows']if x['donor']==r['donor'])
  P,N=w['source_original_pinna_pairs'],w['source_original_leaflet_pairs_per_pinna'];G,n=ker['groups'](P,N);assert n==r['actual_native_vertex_count']
  rows=[]
  for i,(start,count,kind,j,sign,parent)in enumerate(G):
   if kind!='blade':continue
   th=.82*sign*(.86+.10*math.sin(j));r0=math.cos(abs(th)*.5);r1=math.cos(abs(th)/(2*ker['NSTEP']))
   assert r1>r0 and 0<r0<r1<1
   rows.append(dict(original_adult_source_leaflet_group=i,original_donor_point_start=start,original_leaflet_point_count=count,actual_existing_source_pinna_start=parent,source_original_recipe_fold_angle_rad=th,conditional_old_chord_minimum_singular_length_ratio=r0,conditional_eight_arc_segments_minimum_singular_length_ratio=r1,conditional_old_chord_area_lower_bound=r0*r0,conditional_new_arc_piecewise_area_lower_bound=r1*r1))
  assert len(rows)==4*P*N
  o=min(x['conditional_old_chord_minimum_singular_length_ratio']for x in rows);n0=min(x['conditional_eight_arc_segments_minimum_singular_length_ratio']for x in rows)
  rr.append(dict(actual_existing_adult_native_donor=r['donor'],actual_original_native_basis_position_sha256=r['actual_original_position_float32_sha256'],actual_original_native_fold_target_hash=r['actual_existing_native_shape_key_target_payloads'][1]['original_position_float32_sha256'],actual_existing_donor_source_leaflet_count=len(rows),actual_original_native_leaflet_owner_references_unchanged_scope=True,source_conditional_old_new_worst_perpendicular_length_loss=[1-o,1-n0],source_conditional_old_new_area_lower_bounds=[o*o,n0*n0],original_source_blade_response_rows=rows))
 assert len(rr)==5
 return dict(scope='Mathematical actual old generator recipe response conditional on previously pinned native adult donor endpoints matching same rotation. Every old source leaf group original identity; same source fold value. No actual contact, selected-blade authorization, native evaluation, visual or daily clock claim. Existing source and native master untouched.',source_master_sha256=a['source_master_sha256'],source_author_sha256=a['source_author_sha256'],exact_actual_native_old_adult_donor_audit_sha256=sha(audit),exact_original_recipe_calibration_sha256=sha(forecast),exact_source_rotational_correction_kernel_sha256=sha(kernel),actual_existing_original_adult_mesh_donor_count=5,actual_existing_original_adult_leaflet_groups_total=sum(x['actual_existing_donor_source_leaflet_count']for x in rr),conditional_source_old_new_max_length_loss=[max(x['source_conditional_old_new_worst_perpendicular_length_loss'][0]for x in rr),max(x['source_conditional_old_new_worst_perpendicular_length_loss'][1]for x in rr)],conditional_source_corrective_shape_slots=7,conditional_source_new_shape_slot_weight_expressions=[ker['driver_expression'](k)for k in range(1,ker['NSTEP'])],source_existing_adult_donor_response=rr,actual_full_contact_and_native_source_gate_pending=True)
if __name__=='__main__':
 assert len(sys.argv)==2
 print(json.dumps(main(Path(sys.argv[1])),ensure_ascii=False,separators=(',',':')))
