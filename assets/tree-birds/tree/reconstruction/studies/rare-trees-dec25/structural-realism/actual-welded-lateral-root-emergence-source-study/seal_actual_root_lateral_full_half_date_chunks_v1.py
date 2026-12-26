"""Pure full source proof aggregator. Exact successful bounded receipts
for one selected old root, one upstream geometry. Require every actual
half date, including shared exact boundaries: no skipped failed range.
Does not transform declared old-organ unknowns into verified evidence.
"""
from pathlib import Path
import hashlib,json,sys

def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(index,out):
 assert not out.exists()and out.parent.is_dir();X=json.loads(index.read_text());base=index.parent;members=X['actual_exact_source_proof_members'];assert members
 rows=[];coverage=set();ids=None;expected=None;ids0=None
 for m in members:
  path=base/m['path'];assert path.is_file()and not path.is_symlink()and sha(path)==m['sha256'];z=json.loads(path.read_text());assert z['actual_source_all_requested_half_dates_pass']and not z['actual_source_failures'] and z['actual_source_other_organs_contact_unverified'] and z['actual_source_separate_new_lateral_vs_other_new_laterals_unverified'] and z['actual_original_root_vertex_payloads_all_source_keys_exact'] and z['actual_no_native_launch_or_save']
  k={q:z[q]for q in ('species_slug','exact_source_candidate_plan_sha256','source_current_native_master_sha256','source_current_native_author_sha256','source_root_upstream_geometry_case','actual_existing_root_owner_axis','actual_original_removed_single_root_quad_face_index','actual_original_shared_boundary_vertex_ids','exact_candidate_full_native_absolute_key_vertex_payload_sha256','actual_separately_new_fully_welded_root_geometry_source_key_rows_sha256','actual_birth_topology_switch_source_frame','actual_entire_birth_socket_and_new_geometry_maximum_grade_clearance_bound_m','actual_source_all_wood_source_axis_count')}
  if ids is None:ids=k;expected=set(range(ids['actual_birth_topology_switch_source_frame']*2,840*2+1))
  else:assert k==ids
  a,b=[int(2*f)for f in z['actual_source_half_date_range']];r=set(range(a,b+1));assert len(r)==z['actual_source_half_dates_passed']==z['actual_source_half_dates_requested'] and r<=expected
  coverage|=r;rows.append(dict(path=m['path'],sha256=m['sha256'],source_half_date_range=z['actual_source_half_date_range'],actual_half_dates=len(r),actual_changed_triangle_narrow_tests=z['actual_source_changed_triangle_narrow_tests'],actual_worst_continuous_skin_edge_grade_clearance_m=z['actual_source_worst_entire_buried_longitudinal_edge_grade_clearance_m'],actual_worst_full_distal_cap_grade_clearance_m=z['actual_source_worst_full_terminal_cap_grade_clearance_bound_m'],actual_source_first_confirmed_exposure=z['actual_source_first_confirmed_new_root_exposure_half_date']))
 assert coverage==expected,(len(coverage),len(expected),sorted(expected-coverage)[:20]);assert all(r['actual_worst_continuous_skin_edge_grade_clearance_m']<=2.e-7 and r['actual_worst_full_distal_cap_grade_clearance_m']<=-.004 for r in rows)
 z=dict(scope='Complete selected original-root single added lateral source half-date coverage and actual old wood, whole curved skin edge and cap terrain proof. Existing older unrelated organ/candidate-vs-candidate contacts and actual native stock source/readback still not certified.',**ids,exact_source_proof_index_sha256=sha(index),actual_exact_member_source_proof_rows=rows,actual_complete_existing_root_single_lateral_half_date_proof=True,actual_source_unique_covered_half_dates=len(coverage),actual_source_whole_old_wood_and_skin_edge_ground_gate_pass=True,actual_source_other_organs_contact_unverified=True,actual_source_separate_new_lateral_vs_other_new_laterals_unverified=True,actual_native_no_launch_or_save=True)
 with out.open('x',encoding='utf-8')as f:json.dump(z,f,ensure_ascii=False,separators=(',',':'))
if __name__=='__main__':assert len(sys.argv)==3;main(Path(sys.argv[1]),Path(sys.argv[2]))
