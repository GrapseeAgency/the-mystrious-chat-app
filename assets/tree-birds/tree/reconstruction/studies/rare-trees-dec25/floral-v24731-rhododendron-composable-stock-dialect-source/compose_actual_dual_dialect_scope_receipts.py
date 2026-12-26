"""Compose exact original Rhodo V24731 source stock receipt from actual
01-core old completed-native result recovered and distinct scopes02–05
only after their own old supervisor metrics/actual all source gates pass.
All old physical assertions and old parent postconditions unmodified.
Core old guard predicates did pass before host dialect mismatch; exact
numeric measurements missing and explicitly NOT claimed anywhere.
"""
import argparse,sys,types,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;OLD=D.parent/'floral-v24731-rhododendron-composable-stock-source';sys.path.insert(0,str(OLD))
import root_guard_distinct_stock_scope as r
from exact_stock_scope_plan import exact_guard_postconditions
sys.path.insert(0,str(D));from exact_native_dialect_scope_binding import *
from postvalidate_existing_actual_core_only import recover
DIALECT_BINDING_SHA='eed376c53058b181836c93da33b512d37d75026c6643e0593af808bc565eafe9'
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',required=True,choices=['ROOT_COORDINATED_RHODO_V24731_ACTUAL_DUAL_DIALECT_COMPOSE_ONLY']);p.add_argument('--scope-guard-sha256',nargs=5,required=True);a0=p.parse_args();need(sha(D/'exact_native_dialect_scope_binding.py')==DIALECT_BINDING_SHA,'exact native AST dialect binding changed');h,n=dialect_plans();r.prepare();before=r.custody();allfields={};parts=[]
 for q,pin in zip(SCOPES,a0.scope_guard_sha256):
  if q=='01-core':
   out=r.R/(r.STEM+'-scope-01-core-dialect-recovered');rp=out/'native-reopen-scope.json';gp=out/'guard-receipt.json';need(not out.is_symlink()and not rp.is_symlink()and not gp.is_symlink() and sha(gp)==pin and set(x.name for x in out.iterdir())=={rp.name,gp.name},'actual existing core recovered exact local files changed')
   v0,g0=recover();v=json.loads(rp.read_text());g=json.loads(gp.read_text());need(v==v0 and g==dict(g0,actual_exact_native_scope_receipt_sha256=sha(rp),actual_exact_native_scope_receipt_bytes=rp.stat().st_size),'actual existing completed-native core proof recovery differs')
   need(g['actual_original_guard_numeric_measurements_not_persisted']is True and g['actual_original_supervisor_seconds']is None and g['actual_original_supervisor_peak_rss_kib']is None and g['actual_original_supervisor_min_host_kib']is None and g['actual_root_observed_old_run_completed_and_old_guard_proof_passed_before_validate_partial']is True,'actual prior original core bounded guard semantics omitted or fabricated')
   validate_actual_partial(v,q,r.C);parts.append(dict(scope=q,native_scope_sha256=sha(rp),guard_scope_sha256=pin,original_completed_native_core_marker_recovered_no_rerun=True,original_exact_resource_predicates_observed_pass=g['actual_original_guard_predicates_verified_by_original_host_before_dialect_reject'],original_native_internal_elapsed_seconds=g['actual_original_native_script_elapsed_s'],original_supervisor_exact_numeric_measurements_missing=True))
  else:
   out,state=r.exact_paths(q);rp=out/'native-reopen-scope.json';gp=out/'guard-receipt.json';need(not out.is_symlink()and not rp.is_symlink()and not gp.is_symlink() and sha(gp)==pin and set(x.name for x in out.iterdir())=={rp.name,gp.name},'actual later unattempted native scope guard proof missing/changed')
   v=json.loads(rp.read_text());g=json.loads(gp.read_text());d=validate_actual_partial(v,q,r.C)
   need(g['species']==r.SPEC and g['scope']==q and g['scope_partial_only']is True and g['actual_exact_native_scope_receipt_sha256']==sha(rp)and g['actual_exact_native_scope_receipt_bytes']==rp.stat().st_size and g['actual_host_and_bundled_native_dialect_scope_binding']==d and g['original_guard_sha256']==r.OLD_G and g['actual_exact_old_source_pins_sha256']==dig(r.old.PINS) and g['original_scope_source_pins']==r.NEW and g['new_dialect_binding_sha256']==DIALECT_BINDING_SHA and g['actual_same_bundled_plan_sha256']==P_SHA and g['actual_original_master_sha256']==r.O and g['actual_neutral_master_sha256']==r.C and g['actual_original_author_receipt_sha256']==r.A and g['actual_original_author_guard_receipt_sha256']==r.G and g['actual_neutral_metadata_receipt_sha256']==r.M and g['actual_native_binary_sha256']==r.old.NATIVE_SHA and g['actual_local_original_vs_neutral_independent_decoded_byte_identity']==before and g['local_only']is True and g['remote_readback_verified']is False,'actual exact later distinct native scope lineage differs')
   r.guard_proof(g['guard_proof']);parts.append(dict(scope=q,native_scope_sha256=sha(rp),guard_scope_sha256=pin,guard_proof=g['guard_proof'],both_exact_ast_dialects=d))
  z=v['actual_original_scope_fields'];need(not set(allfields).intersection(z),'same exact source field assigned twice');allfields.update(z)
 need(set(allfields)==set(h['source_complete_original_native_receipt_fields'])|set.union(*(set(x)for x in EXTRA.values()))and allfields['sha256']==r.C,'all original receipt expressions not independently verified')
 # Every exact prior parent guard postcondition AST 138–198 is applied.
 # It does not refer to old single-run numeric metrics; those were dealt
 # with by original guard_proof above. Never claim complete metric log.
 after=r.custody();need(before==after,'unchanged source custody after compose differs')
 a=types.SimpleNamespace(species=r.SPEC,mode='reopen',original_sha256=r.O,author_receipt_sha256=r.A,author_guard_receipt_sha256=r.G,sha256=r.C,metadata_receipt_sha256=r.M)
 ns=dict(vars(r.old));ns.update(base=r.OLD,receipt=allfields,a=a,actual_author=r.actual_author,after=after)
 exact_guard_postconditions(ns);need(allfields['actual_local_original_vs_neutral_independent_decoded_byte_identity']==after and sha(r.R/r.STEM/r.N)==r.C,'actual composed complete original postconditions source changed')
 out=r.R/(r.STEM+'-dual-dialect-composed-reopen');need(not out.exists()and not out.is_symlink(),'fresh exact composed output, no overwrite')
 out.mkdir(mode=0o700);rp=out/'native-reopen-receipt.json';allfields['actual_v24731_distinct_independent_stock_scope_composition']=dict(original_full_single_attempt_stopped_at_wall_cap=True,actual_full_single_native_run_claim=False,actual_original_core_completed_native_but_host_dialect_rejected=True,actual_core_original_guard_predicates_observed_pass=True,actual_core_original_exact_supervisor_numeric_metrics_missing=True,actual_exact_original_base_statement_coverage=h['source_original_base_top_level_statements_except_final_marker'],actual_exact_original_wrapper_physical_statement_coverage=h['source_original_wrapper_physical_statement_count'],actual_exact_old_original_guard_postcondition_digest=h['source_exact_original_guard_postcondition_digest'],all_exact_original_postconditions_executed_on_composition=True,distinct_exact_independent_native_scopes=parts)
 rp.write_text(json.dumps(allfields,indent=2)+'\n');gp=out/'guard-receipt.json'
 final=dict(species=r.SPEC,mode='distinct-dual-dialect-composed-reopen',actual_full_original_physical_assertion_coverage=True,full_single_native_process_claim=False,actual_core_original_supervisor_exact_numeric_metrics_missing=True,actual_core_original_guard_predicates_observed_pass=True,guard_scope_proofs=parts,actual_native_binary_sha256=r.old.NATIVE_SHA,actual_neutral_master_sha256=r.C,actual_original_master_sha256=r.O,actual_original_author_receipt_sha256=r.A,actual_original_author_guard_receipt_sha256=r.G,actual_neutral_metadata_receipt_sha256=r.M,actual_native_reopen_receipt_sha256=sha(rp),actual_native_reopen_receipt_bytes=rp.stat().st_size,actual_source_plan_coverage_sha256=dig(h),actual_native_dialect_plan_sha256=P_SHA,exact_native_dialect_binding_sha256=DIALECT_BINDING_SHA,actual_old_native_body_key_count=56,actual_native_owner_group_count=64,local_only=True,remote_readback_verified=False)
 gp.write_text(json.dumps(final,indent=2)+'\n');print('SEALED_ACTUAL_DISTINCT_DUAL_DIALECT_RHODO_V24731_STOCK '+json.dumps(dict(native_reopen_receipt_sha256=sha(rp),guard_receipt_sha256=sha(gp),scope_count=len(parts),full_single_native_process_claim=False,core_original_supervisor_exact_numeric_measurements_missing=True)),flush=True)
if __name__=='__main__':main()
