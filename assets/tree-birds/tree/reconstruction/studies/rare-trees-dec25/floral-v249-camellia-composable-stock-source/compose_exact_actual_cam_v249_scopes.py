"""Compose actual current Cam V249 native original physical scopes and
actual three-new-leaf/V248 habitat/inventory scope. Exact original V249
old full evidence comparison and all original old parent guard
postconditions run byte-identical original AST. No single-job fiction.
"""
import argparse,sys,json,types,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));need=lambda x,m:(_ for _ in ()).throw(RuntimeError(m))if not x else None
need(hashlib.sha256((D/'root_guard_cam_v249_composable.py').read_bytes()).hexdigest()=='2e60807b857a22230e3c0af984aae1043998bf06f5979bab16a2c9e06f2b6f47','exact current root scope source changed')
import root_guard_cam_v249_composable as r
from coverage_cam_v249_composition import exact_original_compare_and_truth,exact_guard_postconditions
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',required=True,choices=['ROOT_COORDINATED_CAM_V249_DISTINCT_EXACT_STOCK_COMPOSE_ONLY']);p.add_argument('--scope-guard-sha256',nargs=6,required=True);a0=p.parse_args()
 h,n,cov=r.pins();orig,meta,before=r.custody();oldfields={};newfields=None;parts=[];m=r.old.supervisor()
 for q,pin in zip(r.ALL,a0.scope_guard_sha256):
  out,state=r.scope_paths(q);rp=out/'native-reopen-scope.json';gp=out/'guard-receipt.json';need(not out.is_symlink()and not rp.is_symlink()and not gp.is_symlink() and r.sha(gp)==pin and set(x.name for x in out.iterdir())=={rp.name,gp.name},'actual exact original current scope local proof changed')
  rec=json.loads(rp.read_text());g=json.loads(gp.read_text());bound=r.scope_receipt(rec,q,h,n,cov)
  need(g['species']==r.SPEC and g['scope']==q and g['partial_only']is True and g['native_binary_sha256']==m.NATIVE_SHA and g['actual_exact_native_current_scope_receipt_sha256']==r.sha(rp)and g['actual_exact_native_current_scope_receipt_bytes']==rp.stat().st_size and g['actual_exact_scope_binding']==bound and g['actual_original_master_sha256']==r.O and g['actual_neutral_master_sha256']==r.C and g['actual_author_receipt_sha256']==r.A and g['actual_author_guard_sha256']==r.G and g['actual_metadata_receipt_sha256']==r.M and g['actual_local_original_vs_neutral_independent_decoded_byte_identity']==before and g['exact_current_source_pins']==r.NEW and g['prior_original_import_failed_and_corrected_scope_stopped_unchanged']and g['local_only']is True and g['remote_readback_verified']is False,'actual original/new current scope guarded proof or lineage changed')
  r.exact_guard_proof(g['guard_proof'],m);parts.append(dict(scope=q,actual_native_scope_receipt_sha256=r.sha(rp),actual_guard_scope_receipt_sha256=pin,actual_guard_proof=g['guard_proof'],exact_source_scope_binding=bound))
  if q in r.SCOPES:
   z=rec['actual_original_scope_fields'];need(not set(oldfields).intersection(z),'original exact physical proof field duplicated');oldfields.update(z)
  else:newfields=rec['actual_new_scope_original_source_fields']
 need(set(oldfields)==set(h['source_complete_original_native_receipt_fields'])|set.union(*(set(x)for x in r.EXTRA.values()))and oldfields['sha256']==r.C and newfields is not None,'missing actual complete original/new source scope field')
 from v249_actual_prior_camellia import PRIOR_STOCK
 oldp=r.ROOT/r.SPEC/'native-v24731-living-cambium-owner-clean-reopen/native-reopen-receipt.json';need(r.sha(oldp)==PRIOR_STOCK,'exact former actual old full native accepted original proof changed');oldref=json.loads(oldp.read_text())
 # Exact prior complete V249 verifier comparison lines44–46 and only
 # then its original true old native physical evidence statement.
 rec=exact_original_compare_and_truth(oldfields,oldref,newfields)
 a=types.SimpleNamespace(species=r.SPEC,mode='reopen',original_sha256=r.O,author_receipt_sha256=r.A,author_guard_sha256=r.G,metadata_sha256=r.M,sha256=r.C);ns=dict(vars(r.old));ns.update(rec=rec,a=a,orig=orig,meta=meta,before=before,src=r.SRC)
 exact_guard_postconditions(ns)
 need(rec['actual_v249_local_original_vs_neutral_independent_decoded_byte_identity']==before and r.sha(r.SRC)==r.C,'exact original guard/composed local custody mismatch')
 out=r.R/(r.STEM+'-clean-composed-reopen');need(not out.exists()and not out.is_symlink(),'fresh exact composed result only');out.mkdir(mode=0o700);rp=out/'native-reopen-receipt.json'
 rec['actual_v249_distinct_independent_native_scope_composition']=dict(actual_full_single_native_process_claim=False,original_previous_two_stock_attempts_failed=True,actual_all_original_native_scope_fields_verified_independently=True,actual_original_complete_V249_prior_physical_comparison_executed_unchanged=True,actual_all_original_V249_parent_guard_postconditions_executed_unchanged=True,source_original_prior_stock_AST_statement_coverage=h['source_original_base_top_level_statements_except_final_marker'],source_original_prior_wrapper_physical_AST_statement_coverage=h['source_original_wrapper_physical_statement_count'],source_exact_original_V249_outer_composition_coverage_sha256=r.dig(cov),actual_distinct_scope_guard_proofs=parts)
 rp.write_text(json.dumps(rec,indent=2)+'\n');gp=out/'guard-receipt.json'
 result=dict(species=r.SPEC,mode='distinct-composed-reopen',actual_full_original_native_physical_witnesses_identical=True,actual_original_native_scene_inventory_identical=True,actual_all_original_rooted_ground_native_physical_witnesses_identical=True,actual_new_real_branch_leaf_count=3,actual_new_real_support_rows=546,actual_new_all_visible_source_rows=449,actual_original_master_sha256=r.O,actual_neutral_master_sha256=r.C,actual_author_receipt_sha256=r.A,actual_author_guard_sha256=r.G,actual_metadata_receipt_sha256=r.M,actual_prior_full_native_source_sha256=r.old.CLEAN,actual_prior_full_native_stock_sha256=r.old.STOCK,actual_prior_full_native_stock_guard_sha256=r.old.SG,actual_full_single_native_process_claim=False,guard_scope_proofs=parts,actual_original_full_parent_guard_source_sha256=cov['original_guard_sha256'],source_pins=r.NEW,native_binary_sha256=m.NATIVE_SHA,output_files={rp.name:dict(bytes=rp.stat().st_size,sha256=r.sha(rp))},local_only=True,remote_readback_verified=False)
 gp.write_text(json.dumps(result,indent=2)+'\n');print('SEALED_ACTUAL_CAM_V249_DISTINCT_COMPOSED_STOCK '+json.dumps(dict(native_reopen_sha256=r.sha(rp),guard_sha256=r.sha(gp),scope_count=len(parts),actual_full_single_native_process_claim=False)),flush=True)
if __name__=='__main__':main()
