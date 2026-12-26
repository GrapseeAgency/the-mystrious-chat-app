"""Pure conditional binder for exact V15 native prerequisite, not a
native run. Requires actual original V12 annual/flight continuation,
actual same-host contact improvements, actual root gates at all7 dates,
and independent stock. A contact failure is not accepted."""
import sys,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;R=BASE/'japanese-maple/native-author-guarded-root-growth-v15';M=R/'Japanese-Maple-Root-and-Growth-V15.blend';A=R/'author-proof.json';STOCK=R/'verify-source/proof.json';CP=BASE/'japanese-maple/root-and-growth-combined-source-v15-expectations/v12-and-root-accepted-inputs.json';MERGE='a856456324e693de777035444f0a1a3c8ddc03b0ed9fad24839f022e95fd4bdb'
def disk(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):assert p.is_file()and not p.is_symlink();assert h is None or disk(p)==h;return json.loads(p.read_bytes())
def main(out,mp,ap,sp):
    assert out==BASE/'japanese-maple/v16-native-prerequisite-v15-full-acceptance.json'and not out.exists()and M.is_file()and not M.is_symlink()and disk(M)==mp
    a=read(A,ap);s=read(STOCK,sp);assert a['native_sha256']==mp and a['native_bytes']==M.stat().st_size and s['native_sha256']==mp and s['source_author_sha256']==ap and s['actual_independent_native_source_reopen']
    assert a['source_exact_combined_pure_sha256']==s['source_exact_combined_pure_sha256']==MERGE and s['actual_all_existing_453_noncoordinate_object_mesh_material_actions_exact'] and a['actual_candidate_native_pose_proof']==s['actual_native_growth_source_pose'] and s['actual_native_growth_source_pose']['actual_source_native_key_arc_contraction_count_over1mm']==0
    cp=a['source_V12_full_acceptance_sha256'];q=read(CP,cp);assert s['source_V12_full_acceptance_sha256']==cp and q['actual_exact_original_adult_year_and_flight_dynamic_prerequisite']and q['actual_all_398_wing_release_rows_preserved']
    rows=[]
    for f in (140,250,280,312,345):
        r=R/f'reference-{f:03d}'/'proof.json';z=read(r);assert z['mode']=='reference'and z['actual_readonly_diagnostic_complete']and z['actual_native_witness']['actual_source_frame']==f and z['native_sha256']==q['native_sha256']and z['source_author_sha256']==q['author_sha256'] and z['source_V12_full_acceptance_sha256']==cp
        rr=R/f'candidate-{f:03d}'/'proof.json';v=read(rr);assert v['mode']=='candidate'and v['native_sha256']==mp and v['source_author_sha256']==ap and v['source_V12_full_acceptance_sha256']==cp and v['actual_native_witness']['actual_source_frame']==f and v['actual_exact_old_native_matching_reference_sha256']==disk(r)and v['actual_native_same_host_contact_gate_passed']and not v['actual_native_same_host_contact_violations']and v['actual_same_native_visible_leaf_instance_identity_exact']
        rows.extend([dict(scope=r.parent.name,sha256=disk(r)),dict(scope=rr.parent.name,sha256=disk(rr))])
    for f in (1,20,40,64,366,845,1085):
        r=R/f'root-{f:03d}'/'proof.json';z=read(r);assert z['native_sha256']==mp and z['source_author_sha256']==ap and z['source_V12_full_acceptance_sha256']==cp and z['actual_root_frame']==f and z['actual_independent_native_root_physical_gate'];v=z['actual_real_evaluated_root_terrain_source_proof']
        if f==1:assert v['actual_true_dormant_generated_root_collapsed_at_exact_original_base']
        else:assert v['actual_all_top_triangle_projection_positive']and v['actual_all_root_samples_inside_exact_underground_outer_fan']and v['actual_real_terrain_ray_correspondences_valid']
        rows.append(dict(scope=r.parent.name,sha256=disk(r)))
    z=dict(scope='Exact already completed native V15 same-maple wood/root/contact prerequisite for additive V16. Not artist approval.',native_sha256=mp,author_sha256=ap,independent_source_sha256=sp,source_V12_full_acceptance_sha256=cp,source_exact_V15_combined_sha256=MERGE,actual_V15_complete_all_17_reference_contact_and_root_scopes=rows,actual_V15_all_5_native_same_host_contact_gates_passed=True,actual_V15_all_7_root_terrain_gates_passed=True,actual_V12_398_wings_and_full_adult_native_gates_preserved=True)
    with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
    print(disk(out),out.stat().st_size,flush=True)
if __name__=='__main__':assert len(sys.argv)==5;main(Path(sys.argv[1]),*sys.argv[2:])
