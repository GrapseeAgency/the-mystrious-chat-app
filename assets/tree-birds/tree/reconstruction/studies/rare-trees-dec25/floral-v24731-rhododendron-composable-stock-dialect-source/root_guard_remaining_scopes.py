"""Distinct unattempted exact Rhodo V24731 native scopes02–05. Old
original stock supervisor and all exact resource/authorization gates
unchanged. Correct native vs host AST serialization digest only.
No attempt of 01-core or previous old full stock; no native save/render.
"""
import argparse,sys,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;OLD=D.parent/'floral-v24731-rhododendron-composable-stock-source';sys.path.insert(0,str(OLD))
need=lambda x,m:(_ for _ in ()).throw(RuntimeError(m))if not x else None
need(hashlib.sha256((OLD/'root_guard_distinct_stock_scope.py').read_bytes()).hexdigest()=='5502e0adf66c299bec6428bd943ebc58ed107321f791c82ae4b5e2309f5433bc','exact old original scoped supervisor source changed')
import root_guard_distinct_stock_scope as r
sys.path.insert(0,str(D))
from exact_native_dialect_scope_binding import *
# New exact dialect script source is supplied below (self-pinned by root).
DIALECT_BINDING_SHA='eed376c53058b181836c93da33b512d37d75026c6643e0593af808bc565eafe9'
def dialect_pins():
 need(sha(D/'exact_native_dialect_scope_binding.py')==DIALECT_BINDING_SHA,'exact reviewed native AST dialect binding changed');return dialect_plans()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',required=True,choices=['ROOT_COORDINATED_RHODO_V24731_REMAINING_DIALECT_STOCK_SCOPE_ONLY']);p.add_argument('--scope',required=True,choices=['02-juvenile-material','03-apical-support','04-branch-bud','05-body-owner']);a=p.parse_args()
 r.prepare();h,n=dialect_pins();q=a.scope;row=next(x for x in h['scope_rows']if x['scope']==q);out,state=r.exact_paths(q);need(not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink(),'fresh distinct unattempted scope only, no retry')
 before=r.custody();state.mkdir(mode=0o700);out.mkdir(mode=0o700)
 cmd=[str(r.old.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(OLD/'native_exact_stock_scope.py'),'--','--input',str(r.R/r.STEM/r.N),'--sha256',r.C,'--scope',q]
 try:receipt,proof=r.old.run(cmd,'reopen',state)
 finally:r.pins();r.old.pins(r.OLD);dialect_pins();after=r.custody()
 need(before==after and sha(r.R/r.STEM/r.N)==r.C and not any(out.iterdir()),'same untouched true source custody differs after scoped native result')
 r.guard_proof(proof)
 # Unlike prior host reject, exact returned supervisory metrics are
 # emitted immediately before any receipt postcondition evaluation.
 print('ACTUAL_EXACT_OLD_SUPERVISOR_SCOPE_PROOF '+json.dumps(dict(scope=q,guard_proof=proof),separators=(',',':')),flush=True)
 dialect=validate_actual_partial(receipt,q,r.C)
 rp=out/'native-reopen-scope.json';rp.write_text(json.dumps(receipt,indent=2)+'\n')
 g=dict(species=r.SPEC,scope=q,scope_partial_only=True,actual_exact_native_scope_receipt_sha256=sha(rp),actual_exact_native_scope_receipt_bytes=rp.stat().st_size,actual_host_and_bundled_native_dialect_scope_binding=dialect,original_guard_sha256=r.OLD_G,actual_exact_old_source_pins_sha256=dig(r.old.PINS),original_scope_source_pins=r.NEW,new_dialect_binding_sha256=DIALECT_BINDING_SHA,actual_same_bundled_plan_sha256=P_SHA,actual_original_master_sha256=r.O,actual_original_author_receipt_sha256=r.A,actual_original_author_guard_receipt_sha256=r.G,actual_neutral_master_sha256=r.C,actual_neutral_metadata_receipt_sha256=r.M,actual_local_original_vs_neutral_independent_decoded_byte_identity=after,guard_proof=proof,actual_native_binary_sha256=r.old.NATIVE_SHA,prior_stopped_all_in_one_log_sha256=r.FAILED_LOG_SHA,local_only=True,remote_readback_verified=False)
 gp=out/'guard-receipt.json';gp.write_text(json.dumps(g,indent=2)+'\n');print('SEALED_GUARDED_DISTINCT_RHODO_STOCK_PARTIAL_SCOPE '+json.dumps(dict(scope=q,native_receipt_sha256=sha(rp),guard_receipt_sha256=sha(gp),native_scope_only=True)),flush=True)
if __name__=='__main__':main()
