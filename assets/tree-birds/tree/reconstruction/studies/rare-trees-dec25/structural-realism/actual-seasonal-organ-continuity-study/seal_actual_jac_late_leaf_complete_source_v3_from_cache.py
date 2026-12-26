"""Consolidate all six independently completed actual late leaf source
chunks; ordered 6128 exact old actor IDs, no timeout substitution or
partial success. Actual complete changed half-date source replay and
identical outside continuous interpolation, candidate native readback and
visual/collision work remain separate. No Blender or Git.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
assert len(sys.argv)==2
folder=Path(sys.argv[1]);plan=folder/'actual-jac-late-leaf-cohort-plan-v2-attempt1/jac.json'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
q=read(plan);assert q['actual_leaf_actors']==6128
census=folder/'actual-seasonal-census-v2-attempt1/jac.json';assert sha(census)=='30a36330eeb50364ae39e883975a10b098a766c250b7d623fbeff3651cb8d890'
c=read(census);assert c['source_master_sha256']==q['source_master_sha256']and c['source_author_sha256']==q['source_author_sha256']
F=np.r_[np.arange(702,775),np.arange(798,841)];A=np.zeros(len(F));B=A.copy();C=np.zeros(len(F),dtype='i4');D=C.copy();oldmax=0.;newmax=0.;op=0;npop=0;newkey=0;tot=0;seen=[];receipts=[]
for i in range(0,6128,512):
 j=min(6127,i+511);p=folder/('actual-jac-late-leaf-cache-replay-%04d-%04d-attempt1'%(i,j))/'proof.json';r=read(p)
 assert r['actual_chunk_checks_pass']and r['actual_source_plan_sha256']==sha(plan)and r['actual_kernel_sha256']==q['exact_late_leaf_kernel_sha256'] and r['original_native_master_sha256']==q['source_master_sha256']and r['original_native_author_sha256']==q['source_author_sha256']
 assert r['actual_actor_ordinal_range_inclusive']==[i,j]and r['actual_existing_leaf_actor_count']==j-i+1 and r['actual_source_outside_intervals_unchanged_continuous_curve_identity']and np.array_equal(r['actual_source_changed_integer_dates'],F)
 rows=r['actual_source_new_exact_native_key_receipts'];assert [v['actor_index']for v in rows]==list(range(i,j+1))
 for x in rows:
  z=q['actual_each_existing_leaf_site_plan'][x['actor_index']];assert x['actor']==z['actor']and x['actual_existing_original_native_actor_action_sha256']==z['exact_old_native_actor_action_sha256'] and x['actual_exact_original_outside_source_date_key_payloads'] and x['actual_all_changed_half_dates_hidden_positive_leaf_count']==0
  seen.append(x['actor'])
 A+=r['actual_old_crown_squared_scale_proxy'];B+=r['actual_new_crown_squared_scale_proxy'];C+=r['actual_old_nontrivial_leaf_counts'];D+=r['actual_new_nontrivial_leaf_counts']
 oldmax=max(oldmax,r['actual_old_new_max_individual_scale_jump'][0]);newmax=max(newmax,r['actual_old_new_max_individual_scale_jump'][1]);op+=r['actual_old_new_nontrivial_gate_disappears'][0];npop+=r['actual_old_new_nontrivial_gate_disappears'][1];newkey+=r['actual_new_scale_keys_added'];tot+=r['actual_changed_half_pose_count']
 receipts.append(dict(range=[i,j],path=p.relative_to(folder).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
assert len(seen)==len(set(seen))==6128 and seen==[r['actor']for r in q['actual_each_existing_leaf_site_plan']]
oldc=c['actual_organ_class_witness']['leaf'];den=oldc['actual_visible_squared_proxy_peak']
for f,m,z,n in oldc['actual_visible_size_proxy_dates']:
 if f in F:
  j=int(np.flatnonzero(F==f)[0]);assert abs(A[j]-z)<1.e-7 and C[j]==n
def worst(x,lo,hi,sign):
 v=[]
 for f in range(lo,hi-11):
  j=int(np.flatnonzero(F==f)[0]);e=int(np.flatnonzero(F==f+12)[0]);v.append((sign*float(x[e]-x[j])/den,f))
 d,f=max(v);return dict(start=f,end=f+12,relative_to_original_global_peak_squared_scale_mass=d)
od=worst(A,702,774,-1);nd=worst(B,702,774,-1);og=worst(A,798,840,1);ng=worst(B,798,840,1)
oldone=float(np.max(A[:72]-A[1:73])/den);newone=float(np.max(B[:72]-B[1:73])/den)
assert npop==0 and oldmax>.23 and newmax<oldmax*.60 and ng['relative_to_original_global_peak_squared_scale_mass']<og['relative_to_original_global_peak_squared_scale_mass']*.80
assert nd['relative_to_original_global_peak_squared_scale_mass']<od['relative_to_original_global_peak_squared_scale_mass'] and newone<=oldone
out=dict(scope='Actual complete Jac late source leaf timing replay, all existing 6128 native leaf identities; later two bounded existing seasonal scale/gates only. All changed half source dates and mathematically identical outside LINEAR and CONSTANT source knot intervals. Preserves already verified first season and old dry endpoint. Illustrative withdrawal and available site refoliation, not simulated fallen leaf/litter, collision, actual native or visual production claim.',source_master_sha256=q['source_master_sha256'],source_author_sha256=q['source_author_sha256'],exact_actual_source_cohort_plan_sha256=sha(plan),exact_late_leaf_kernel_sha256=q['exact_late_leaf_kernel_sha256'],actual_existing_source_leaf_actors=len(seen),actual_all_6128_complete_changed_half_frame_leaf_pose_checks=tot,actual_all_original_outside_two_late_windows_source_interpolation_exact=True,actual_old_new_nontrivial_integer_gate_pop_count=[op,npop],actual_old_new_max_single_leaf_one_integer_scale_change_relative_to_actual_source_peak=[oldmax,newmax],actual_old_new_max_single_native_frame_late_decline_collective_proxy=[oldone,newone],actual_old_new_max_12_native_frame_decline_proxy=[od,nd],actual_old_new_max_12_native_frame_return_proxy=[og,ng],actual_native_new_scale_FCurve_points_added=newkey,actual_all_changed_integer_source_dates=F.tolist(),actual_old_and_new_crown_squared_scale_proxy=A.tolist()+B.tolist(),actual_old_and_new_crown_visible_actor_counts=C.tolist()+D.tolist(),actual_twelve_exact_chunk_receipts=receipts,actual_complete_source_proof_pass=True,actual_prev_negative_collective_decline_candidate_held_sha256=q['exact_previous_held_negative_collective_proof_sha256'],actual_new_exact_source_decline_redistribution_forecast_sha256=q['exact_new_forecast_sha256'],actual_no_collective_decline_regression_on_either_one_or_12_frames=True)
print(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(',',':')))
