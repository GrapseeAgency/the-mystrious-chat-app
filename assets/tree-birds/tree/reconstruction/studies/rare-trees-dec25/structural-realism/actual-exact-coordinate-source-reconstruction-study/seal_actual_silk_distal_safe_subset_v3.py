"""Compose actual independent fresh all-integer distal subset source proof.
No original failed V2 axes are altered; source complete integer only.
Native editable author and visual/halfdate source acceptance separate.
"""
from pathlib import Path
import json,hashlib,sys
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(out):
    assert not out.exists()
    plan=D/'actual-rebuilt-silk-distal-safe-subset-plan-v3.json';focal=D/'actual-rebuilt-silk-distal-safe-subset-focal-v3.json';merge=D/'actual-rebuilt-silk-distal-safe-subset-merge-v3.json'
    assert sha(plan)=='0f48becd7674ec3baca98461d98434f2dff88a2ace6ebaaf63e287b98cd4260a'and sha(focal)=='a851b3b2fa1abf9ccccd4ff7dd56c43bd75ae8f464ba46e6f82a936160925687'and sha(merge)=='7c461dfdb4cc90b0482b52a965f0ea586069a4535017809fd0b6f0a1a56d945b'
    A=json.loads(plan.read_bytes());F=json.loads(focal.read_bytes());M=json.loads(merge.read_bytes())
    assert A['actual_eligible_selected_axis_count']==21 and A['actual_touched_stored_key_count']==722 and A['actual_prior_failed_distal_v2_failure_count']==790
    assert F['actual_focal_contacts_passed']and M['actual_no_unresolved_touched_region_union_overlap']and M['actual_exact_unchanged_original_source_integer_prefix']==[1,380]
    rows=[];held=[];missing=[];count=0;minarea=1.;minnormal=1.;minannulus=1.;maxcenter=0.
    for a in (381,444,507,570,633,696,759,822):
        b=min(840,a+62);p=D/f'actual-rebuilt-silk-distal-safe-subset-all-integer-v3/{a}-{b}.json'
        if not p.exists()or not p.stat().st_size:missing.append([a,b]);continue
        x=json.loads(p.read_bytes());assert x['actual_source_candidate_plan_sha256']==sha(plan)and x['actual_previous_focal_contact_proof_sha256']==sha(focal)and x['actual_previous_complete_merge_separation_proof_sha256']==sha(merge)
        assert x['actual_source_integer_range']==[a,b]and x['actual_source_integer_frames']==b-a+1
        assert len(x['actual_source_integer_witness_rows'])==b-a+1
        count+=b-a+1;held.extend(x['actual_failure_rows']);minarea=min(minarea,x['actual_minimum_local_touched_area_ratio']);minnormal=min(minnormal,x['actual_minimum_non_annulus_touched_normal_cosine']);minannulus=min(minannulus,x['actual_minimum_aligned_outward_annulus_cosine']);maxcenter=max(maxcenter,x['actual_candidate_touched_interpolated_centerline_maximum_residual_m'])
        rows.append(dict(path=str(p.relative_to(D)),sha256=sha(p),actual_integer_source_date_count=b-a+1,actual_failure_count=x['actual_failure_count']))
    r=dict(scope='Distinct actual full integer source safe terminal woody subset after preserving all 790 V2 negative rows. 41 previously implicated terminal axes restored exactly; 21 actual remaining selected old wood axes, unchanged nonselected donor/organ/wood, centerlines exact within declared tolerance. Independent integer source (not halfdate/native optical acceptance).',species='silk',source_plan_sha256=sha(plan),source_focal_sha256=sha(focal),source_merge_sha256=sha(merge),actual_unchanged_integer_prefix=380,actual_changed_integer_checks=count,actual_total_integer_source_coverage=count+380,actual_retained_axes=A['actual_safe_subset_axes'],actual_edited_source_native_keys=A['actual_touched_stored_key_count'],actual_prior_negative_count=A['actual_prior_failed_distal_v2_failure_count'],actual_minimum_touched_area_ratio=minarea,actual_minimum_non_annulus_normal_cosine=minnormal,actual_minimum_aligned_annulus_outward_cosine=minannulus,actual_maximum_centerline_residual_m=maxcenter,actual_held_source_rows=held,actual_missing_ranges=missing,actual_complete_integer_source_safe_subset_pass=not held and not missing and count==460,receipts=rows)
    out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items()if k not in ('receipts','actual_held_source_rows')}))
    if held or missing:raise SystemExit(3)
if __name__=='__main__':run(Path(sys.argv[1]))
