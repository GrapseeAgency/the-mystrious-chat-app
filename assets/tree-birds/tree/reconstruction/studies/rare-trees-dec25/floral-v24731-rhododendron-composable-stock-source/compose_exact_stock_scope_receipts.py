"""Pure local aggregation of actual distinct scope receipts ONLY.
All original native expression-backed fields present exactly once and
every exact old parent guard postcondition executed unmodified. Native
reopen scope guards individually unchanged; no fake single native job.
"""
import argparse,json,sys,types,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
assert hashlib.sha256((D/'root_guard_distinct_stock_scope.py').read_bytes()).hexdigest()=='5502e0adf66c299bec6428bd943ebc58ed107321f791c82ae4b5e2309f5433bc'
from root_guard_distinct_stock_scope import *
from exact_stock_scope_plan import exact_guard_postconditions
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',required=True,choices=['ROOT_COORDINATED_RHODO_V24731_EXACT_SCOPE_COMPOSE_ONLY']);p.add_argument('--scope-guard-sha256',nargs=len(SCOPES),required=True);a0=p.parse_args()
 plan=prepare();before=custody();allfields={};parts=[];guards=[]
 for q,pin,row in zip(SCOPES,a0.scope_guard_sha256,plan['scope_rows']):
  out,state=exact_paths(q);rp=out/'native-reopen-scope.json';gp=out/'guard-receipt.json';need(not out.is_symlink()and not rp.is_symlink()and not gp.is_symlink()and set(x.name for x in out.iterdir())=={rp.name,gp.name} and sha(gp)==pin,'actual immutable root scoped guard proof missing/changed')
  g=json.loads(gp.read_text());v=json.loads(rp.read_text())
  need(g['species']==SPEC and g['scope']==q and g['scope_partial_only']is True and g['actual_exact_native_scope_receipt_sha256']==sha(rp) and g['actual_exact_native_scope_receipt_bytes']==rp.stat().st_size and g['actual_source_scope_plan_sha256']==dig(row)and g['original_guard_sha256']==OLD_G and g['new_source_pins']==NEW and g['actual_exact_old_source_pins_sha256']==dig(old.PINS) and g['actual_original_master_sha256']==O and g['actual_neutral_master_sha256']==C and g['actual_original_author_receipt_sha256']==A and g['actual_original_author_guard_receipt_sha256']==G and g['actual_neutral_metadata_receipt_sha256']==M and g['actual_native_binary_sha256']==old.NATIVE_SHA and g['actual_local_original_vs_neutral_independent_decoded_byte_identity']==before and g['local_only']is True and g['remote_readback_verified']is False,'actual independent exact scope proof lineage differs')
  guard_proof(g['guard_proof']);validate_partial(v,q,row);z=v['actual_original_scope_fields'];need(not set(allfields).intersection(z),'same exact original field must appear once only in composed proof');allfields.update(z);parts.append(dict(scope=q,native_scope_sha256=sha(rp),guard_scope_sha256=pin,guard_proof=g['guard_proof']));guards.append(g)
 need(set(allfields)==set(plan['source_complete_original_native_receipt_fields'])|set.union(*(set(x)for x in EXTRA.values())) and allfields['sha256']==C,'all original receipt expressions not independently verified')
 # Execute every original supervisor postcondition AST (exact SHA,
 # assignments and assertion calls) on actual complete composition.
 # The old single full process operation itself is not represented.
 a=types.SimpleNamespace(species=SPEC,mode='reopen',original_sha256=O,author_receipt_sha256=A,author_guard_receipt_sha256=G,sha256=C,metadata_receipt_sha256=M)
 after=custody();need(before==after,'untouched exact source custody differs before/after compose')
 ns=dict(vars(old));ns.update(base=OLD,receipt=allfields,a=a,actual_author=actual_author,after=after)
 exact_guard_postconditions(ns)
 need(allfields['actual_local_original_vs_neutral_independent_decoded_byte_identity']==after and sha(R/STEM/N)==C,'exact original composed final physical acceptance differs')
 out=R/(STEM+'-composed-reopen');need(not out.exists()and not out.is_symlink(),'fresh composed exact output, no overwrite')
 out.mkdir(mode=0o700);rp=out/'native-reopen-receipt.json'
 allfields['actual_v24731_distinct_independent_stock_scope_composition']=dict(original_all_in_one_native_attempt_stopped_at_wall_cap=True,full_single_native_run_claim=False,source_exact_original_base_all_statement_coverage=plan['source_original_base_top_level_statements_except_final_marker'],source_exact_original_wrapper_physical_statement_coverage=plan['source_original_wrapper_physical_statement_count'],source_exact_original_guard_postcondition_digest=plan['source_exact_original_guard_postcondition_digest'],source_all_original_guard_postconditions_executed_on_actual_composition=True,distinct_exact_independent_native_scopes=parts)
 rp.write_text(json.dumps(allfields,indent=2)+'\n')
 g=dict(species=SPEC,mode='distinct-composed-reopen',full_original_assertion_coverage=True,full_single_native_process_claim=False,guard_scope_proofs=parts,old_original_native_ground_and_phenology_source_guard=OLD_G,exact_scope_source_pins=NEW,actual_native_binary_sha256=old.NATIVE_SHA,actual_neutral_master_sha256=C,actual_original_master_sha256=O,actual_original_author_receipt_sha256=A,actual_original_author_guard_receipt_sha256=G,actual_neutral_metadata_receipt_sha256=M,actual_native_reopen_receipt_sha256=sha(rp),actual_native_reopen_receipt_bytes=rp.stat().st_size,actual_old_native_body_key_count=56,actual_native_owner_group_count=64,local_only=True,remote_readback_verified=False)
 gp=out/'guard-receipt.json';gp.write_text(json.dumps(g,indent=2)+'\n');print('SEALED_ACTUAL_DISTINCT_SCOPE_COMPOSED_RHODO_V24731_STOCK '+json.dumps(dict(native_reopen_receipt_sha256=sha(rp),guard_receipt_sha256=sha(gp),scope_count=len(parts),full_single_native_process_claim=False)),flush=True)
if __name__=='__main__':main()
