"""Assemble only five real, separately accepted E6 native proof receipts.
No Blender execution, source save or optical claim.
"""
import json,sys,hashlib
from pathlib import Path
BASE=Path('/workspace/shared/rare-trees-dec25')
OLDROOT=BASE/'rainbow-eucalyptus/native-e6-reopen-composable-v1'
ROOT=BASE/'rainbow-eucalyptus/native-e6-per-date-reopen-v1'
BAS='28d833370d28f68ce0492bf5a5fd01054f848f7b5b1f3a0c700bd9a303bc964d';STA='f79eb9c055cfef746a17f3a61eab34c40737f090a7b51e3bf763edc399ff80c6';FAIL='f62e1a4924120bc683b80d3afce5263a6d26e33770f2625237984c4a523db2f5'
M=BASE/'rainbow-eucalyptus/native-author-guarded-e6-cache-legacy-v1/Rainbow-Eucalyptus-Native-E6.blend'
A=M.parent/'author-proof.json'
MS='98c7c5ba537bc327183b8c3a075ce9b50cf2c94168c73083fe80e94f58d9fe3d'
AS='9c2734d0fb9e8033f9c05df8ead9996ed364f37f8cb92f558ddb3c55a4ab8e38'
D='0555d63f089db91c363fd4bddb71323384c4ea68c24cba5d5d5eecfa1c39dc80'
P='f6cd203ba261dd073dc0462cbaf0e4e0f9cae3132eb2ffe984eb52b4b8de33e5'
FRAMES=(43,85,241,261,423,506,593,672,696)
MODES=tuple(f'f{f:03d}'for f in FRAMES)+('restore',)
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==2 and sha(M)==MS and sha(A)==AS
q=json.loads(A.read_bytes());assert q['native_sha256']==MS and q['native_bytes']==M.stat().st_size
bp=OLDROOT/'baseline/proof.json';sp=OLDROOT/'static/proof.json';assert sha(bp)==BAS and sha(sp)==STA and sha(OLDROOT/'phase-a/native.log')==FAIL and not(OLDROOT/'phase-a/proof.json').exists()
allp={'baseline':json.loads(bp.read_bytes()),'static':json.loads(sp.read_bytes())};before=STA;receipts={'accepted_original_baseline':BAS,'accepted_original_static':STA}
assert allp['baseline']['previous_receipt_sha256']=='-' and allp['static']['previous_receipt_sha256']==BAS
for mode in MODES:
    p=ROOT/mode/'proof.json';assert p.is_file()and not p.is_symlink()
    r=json.loads(p.read_bytes());assert r['complete']and r['mode']==mode and r['native_sha256']==MS and r['native_bytes']==M.stat().st_size and r['source_author_sha256']==AS and r['previous_receipt_sha256']==before and r['accepted_original_baseline_sha256']==BAS and r['accepted_original_static_sha256']==STA and r['preserved_failed_multidate_log_sha256']==FAIL
    h=sha(p);receipts[mode]=h;allp[mode]=r;before=h
assert before==sys.argv[1]
b=allp['baseline'];s=allp['static'];r=allp['restore']
assert b['initial_full_author_ledger']==q['actual_same_original_all_other_native_data'] and len(b['actual_6416_initial_row_digests'])==6416
assert b['same_age_frame43_world_basis_proof']['actual_all_6416_evaluated_world_and_basis_finite']
assert s['actual_all_original_and_new_driver_catalog_exact']==q['actual_original_and_new_complete_driver_native_proof'] and s['actual_new_root_shape_sha256']==q['actual_new_root_shape_sha256'] and s['actual_exact_48_curl_sha256']==q['actual_new_48_curl_sha256']and s['actual_packed_phase_image_sha256']==q['actual_new_packed_phase_image_sha256']
assert all(s[k]for k in ('actual_all_old_and_new_root_peel_shapes_and_materials_exact','actual_every_grade_field_by_mesh_exact','actual_retained_materials_exact','actual_material_users_and_layer_indices_exact','actual_ground_material_exact'))
o=[]
for j,f in enumerate(FRAMES):
    p=allp[f'f{f:03d}'];assert p['chronological_frames_traversed']==list(FRAMES[:j+1]) and len(p['actual_root_peel_lifecycle_observations'])==1 and p['actual_root_peel_lifecycle_observations'][0]['frame']==f
    o+=p['actual_root_peel_lifecycle_observations']
assert [z['frame']for z in o]==list(FRAMES)
for z in o:
    w=z['actual_world_transform_authority'];assert w['frame']==z['frame']and w['actual_all_6416_evaluated_world_and_basis_finite']and w['actual_live_objects']+w['actual_dormant_or_render_hidden_objects']==6416 and w['actual_max_active_parent_axil_error_m']<1e-4 and z['exact_dormant_legacy_state']['all_original_dormant_radius_drivers_exact_and_unevaluated'] and z['exact_dormant_legacy_state']['actual_legacy_count']==26
    assert z['actual_root_tip_highest_above_grade_m']<.006
    if z['age_years']>=27.49:assert z['actual_mature_root_crest_m']>.05
assert o[0]['actual_world_transform_authority']==b['same_age_frame43_world_basis_proof']
d=BASE/'rainbow-eucalyptus/native-e6-restore-ledger-diagnostic-v1/restore-ledger-proof.json';p=BASE/'rainbow-eucalyptus/native-e6-transform-source-proof-v1/persistent-transform-proof.json'
assert sha(d)==D and sha(p)==P
dp=json.loads(d.read_bytes());pp=json.loads(p.read_bytes());known=set(dp['actual_changed_object_names'])
assert r['actual_initial_strict_full_ledger']==b['initial_full_author_ledger'] and r['actual_same_age_frame43_world_basis_proof']==b['same_age_frame43_world_basis_proof'] and r['actual_all_source_fields_except_only_nonpersisted_matrix_local_exact_sha256']==b['source_excluding_only_derived_matrix_local_sha256'] and r['actual_all_persistent_RNA_transforms_and_basis_exact_sha256']==b['source_persistent_transform_RNA_and_basis_sha256']
assert all(r[k]for k in ('actual_all_6416_evaluated_world_basis_before_after_exact','actual_no_active_derived_matrix_local_abnormality','actual_all_original_driver_geometry_camera_and_source_fields_exact'))
assert r['actual_all_nine_dates_traversed']==list(FRAMES) and r['source_actual_exact_saved_transform_ledger_sha256']==pp['actual_saved_transform_identical_ledger_sha256'] and r['actual_abnormal_derived_inactive_rows'] and len(r['actual_abnormal_derived_inactive_rows'])==r['actual_derived_inactive_row_count']
assert set(z['object']for z in r['actual_abnormal_derived_inactive_rows'])<=known and all(z['actual_same_exact_persistent_transform_and_evaluated_world']and(z['actual_render_hidden']or z['actual_axis_unborn']or z['actual_axis_retired'])for z in r['actual_abnormal_derived_inactive_rows'])
drop={'complete','mode','native_sha256','native_bytes','source_author_sha256','previous_receipt_sha256'}
out=ROOT/'native-reopen.json';assert not out.exists()
final=dict(q,independent_reopen=True,actual_root_peel_lifecycle_observations=o,actual_runtime_transform_restore_authority={k:v for k,v in r.items()if k not in drop},actual_per_date_native_scope_sha256=receipts,preserved_failed_multidate_log_sha256=FAIL,actual_accepted_original_baseline_static_and_all_10_new_independent_no_save_no_render_scopes_complete=True)
with out.open('x')as f:json.dump(final,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps(dict(native_reopen_sha256=sha(out),native_reopen_bytes=out.stat().st_size,master_sha256=MS,actual_scope_receipts=receipts),sort_keys=True))
