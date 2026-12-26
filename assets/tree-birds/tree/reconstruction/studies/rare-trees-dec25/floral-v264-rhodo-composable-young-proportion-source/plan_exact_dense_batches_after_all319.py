"""Future root-only pure source planner: exact actual complete post-organ
OLD clock native master with actual all319 pair receipt required. No
Blender/native launch or binary transfer. Plan disjoint original+new
actual legacy actions with immutable dense V263 100 knot clock and exact
current per-action semantic IDs; no partial scene final claim."""
import argparse,hashlib,json,sys
from pathlib import Path
from read_actual_post_organ_clock_plan import actual_post_organs_clock_plan,need,sha
from fast_exact_fcurve_clock_v264 import CLOCK
D=Path(__file__).resolve().parent;ROOT=D.parent;SPEC='rhododendron-arboreum';PY='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85';ORIG='8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d'
def dig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for n in ('input','sha256','all319-receipt','all319-receipt-sha256','output'):p.add_argument('--'+n,required=True)
 a=p.parse_args();src=Path(a.input).absolute();r=Path(a.all319_receipt).absolute();out=Path(a.output).absolute();where=ROOT/SPEC;need(sha(Path(sys.executable))==PY and src.is_relative_to(where)and r.is_relative_to(where)and out==where/'native-v264-post-all319-dense-clock-exact-batch-plan.json'and not out.exists()and not out.is_symlink()and src.is_file()and r.is_file()and sha(r)==a.all319_receipt_sha256 and sha(src)==a.sha256,'actual root-approved post-all319 local native exact source and receipt required')
 # This schema is future and explicit: actual root's physical all319 saved
 # independent old-clock source receipt, not a guessed hash or math plan.
 rr=json.loads(r.read_text());proof=rr['actual_native_complete_old_clock_physical_pair_scope'];need(rr['species']==SPEC and rr['actual_exact_local_post_all319_master_sha256']==a.sha256 and rr['actual_original_v24731_native_master_sha256']==ORIG and proof['actual_native_all319_physical_pair_handoff_verified']is True and proof['actual_native_scope_is_original_unretimed_biological_clock']is True and proof['actual_native_scope_is_mapped_dense_common_clock']is False and proof['actual_native_all_original_old135_plus164_and_new20']==[135,164,20] and len(proof['actual_native_all319_physical_pair_rows'])==319 and proof['actual_native_max_real_same_pair_world_handoff_gap_m']<3e-6 and proof['actual_native_max_real_same_pair_world_handoff_rotation_rad']<.008 and proof['actual_native_min_ground_upper_m']>=-.003 and proof['actual_native_max_ground_lower_m']<=.0009 and rr['actual_original_all56_body_keys_exact']is True and rr['actual_no_global_clock_retime_already_started']is True,'actual root native independent complete organ source/old clock and original exact body not established')
 rows,meta=actual_post_organs_clock_plan(src,a.sha256);need(len(rows)==1960,'actual original1900 plus new60 expected independent native action count differs');limit=48000;groups=[];batch=[];weight=0
 for n,x in sorted(rows.items()):
  w=max(x['original_keys'],x['expected_dense_source_key_count'])+4*x['curves'];need(w<=limit,'individual actual large native action requires separate distinct exact clock plan')
  if batch and weight+w>limit:groups.append(batch);batch=[];weight=0
  batch.append(n);weight+=w
 if batch:groups.append(batch)
 names=[n for g in groups for n in g];need(names==sorted(rows)and len(names)==len(set(names)),'exact complete disjoint genuine native action identity partition differs')
 parts=[dict(batch=i,original_action_names=g,original_action_names_sha256=dig(g),actual_original_action_count=len(g),actual_original_native_curve_count=sum(rows[n]['curves']for n in g),actual_original_native_key_count=sum(rows[n]['original_keys']for n in g),actual_expected_dense_source_key_count=sum(rows[n]['expected_dense_source_key_count']for n in g),actual_batch_weight=sum(max(rows[n]['original_keys'],rows[n]['expected_dense_source_key_count'])+4*rows[n]['curves']for n in g))for i,g in enumerate(groups)]
 need(all(x['actual_batch_weight']<=limit for x in parts)and sum(x['actual_original_action_count']for x in parts)==len(rows)and sha(src)==a.sha256 and sha(r)==a.all319_receipt_sha256,'actual distinct bounded batch/native immutable original source differs')
 doc=dict(scope='Actual post-all319 native source pure action semantic ledger and discrete exact original V263 100-knot common-clock author plan; no native mapped complete claim. Each fresh actual guarded native root job mutates only one disjoint named action scope. Source raw independent semantic verify after each scope. Final all319 mapped physical/source body and young/adult native art checks must follow.',species=SPEC,actual_original_v24731_native_master_sha256=ORIG,actual_exact_old_clock_post_all319_native_sha256=a.sha256,actual_exact_old_clock_post_all319_native_receipt_sha256=a.all319_receipt_sha256,actual_exact_pre_retime_all319_receipt_source_pair_names_sha256=proof['actual_native_all319_true_leaf_pair_names_sha256'],actual_original_dense_biological_clock=[list(x)for x in CLOCK],actual_exact_actual_previous_source_action_semantic_ledger=rows,actual_full_complete_action_roster_sha256=dig(names),actual_native_action_weight_bound=limit,actual_distinct_source_batches=parts,actual_final_native_all_actions_verified=False,actual_final_true_young_native_optical_verified=False,**meta);out.write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n');print('SEALED_SOURCE_POST_ALL319_DENSE_CLOCK_PLAN '+json.dumps(dict(bytes=out.stat().st_size,sha256=sha(out),actual_planned_batches=len(parts),actual_current_actions=len(rows),actual_expected_dense_keys=sum(x['actual_expected_dense_source_key_count']for x in parts)),separators=(',',':')))
if __name__=='__main__':main()
