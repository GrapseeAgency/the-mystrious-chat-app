"""Read-only postvalidation of already-produced actual Rhodo V24731
01-core bounded native stdout, which completed physical assertions but
was rejected later by a host AST serialization dialect mismatch.
No native execution, no retry. Root observed old.run and guard_proof
passed before validate_partial. Exact numeric supervisor measurements
were never retained; do not fabricate them. Preserve original stopped
host outcome and actual core native evidence in distinct paths.
"""
import argparse,sys,json,ast,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;OLD=D.parent/'floral-v24731-rhododendron-composable-stock-source';sys.path.insert(0,str(OLD))
from root_guard_distinct_stock_scope import *
import root_guard_distinct_stock_scope as r
sys.path.insert(0,str(D));from exact_native_dialect_scope_binding import *
DIALECT_BINDING_SHA='eed376c53058b181836c93da33b512d37d75026c6643e0593af808bc565eafe9'
LOG_SHA='225907c25de1d964f22b41681585b6959b4d29ec068e7fce136f4a140ff2141b'
G_SHA='5502e0adf66c299bec6428bd943ebc58ed107321f791c82ae4b5e2309f5433bc'
def recover():
 h,n=dialect_plans();r.prepare();before=r.custody()
 need(sha(D/'exact_native_dialect_scope_binding.py')==DIALECT_BINDING_SHA,'exact native AST dialect binding changed');src=OLD/'root_guard_distinct_stock_scope.py';need(sha(src)==G_SHA,'actual original scoped host order source changed')
 oldout,oldstate=r.exact_paths('01-core');need(not any(oldout.iterdir()),'original failed host output must remain unsealed and unchanged');f=oldstate/'native-bounded-private.log';need(f.stat().st_size==8844 and sha(f)==LOG_SHA,'actual complete bounded private native result changed')
 lines=f.read_text().splitlines();pre='NATIVE_REOPEN_VERIFIED ';rows=[json.loads(x[len(pre):])for x in lines if x.startswith(pre)];need(len(rows)==1 and lines[-1]=='Blender quit','actual complete original native core result/normal exit marker missing');v=rows[0];dialect=validate_actual_partial(v,'01-core',r.C)
 pre='GUARD_NATIVE_AUTHOR ';g=[json.loads(x[len(pre):])for x in lines if x.startswith(pre)];need(len(g)==1 and g[0]['cpus']==[0,1]and g[0]['as_bytes']==r.old.AS and g[0]['file_bytes']==r.old.FILE and g[0]['blocked_syscalls']==21 and g[0]['socket_eperm_proofs']==3,'actual original native sandbox proof marker differs')
 pre='SCOPED_NATIVE_PROGRESS ';prog=[json.loads(x[len(pre):])for x in lines if x.startswith(pre)]
 expected=[{'stage':'original_stock_scope_begin','scope':'01-core'}]
 for a,b in SCOPES['01-core']['ranges']:
  expected.extend(dict(stage='original_base_range_'+x,first_line=a,last_line=b)for x in('begin','complete'))
 expected.append(dict(stage='scope_complete_no_full_stock_claim',scope='01-core'))
 need([{k:y for k,y in x.items()if k!='elapsed_s'}for x in prog]==expected and all(0<=x['elapsed_s']<150 for x in prog) and [x['elapsed_s']for x in prog]==sorted(x['elapsed_s']for x in prog),'actual complete original source scope execution progress missing')
 # Root directly observed full old.run return and exact exception in
 # validate_partial after guard_proof(proof). Confirm immutable executed
 # host statement order and old guard predicate source mechanically.
 tree=ast.parse(src.read_text());main=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='main');calls=[(i,x)for i,x in enumerate(main.body)if isinstance(x,ast.Expr)and isinstance(x.value,ast.Call)and isinstance(x.value.func,ast.Name)and x.value.func.id in('guard_proof','validate_partial')]
 need([x.value.func.id for i,x in calls]==['guard_proof','validate_partial']and calls[0][0]<calls[1][0],'old actual exact guard validation did not precede host dialect rejection')
 after=r.custody();need(before==after and sha(r.R/r.STEM/r.N)==r.C,'actual unchanged neutral master custody differs')
 guard=dict(species=r.SPEC,scope='01-core',scope_partial_only=True,actual_existing_core_native_stdout_result_recovered_without_native_rerun=True,actual_original_host_validation_failed=True,actual_original_host_failure_reason='Exact native/host AST serialization dialect hash mismatch only; all actual old original receipt fields/source and full original native partial marker correct.',actual_root_observed_old_run_completed_and_old_guard_proof_passed_before_validate_partial=True,actual_original_guard_predicates_verified_by_original_host_before_dialect_reject=['rc==0','0<seconds<150','peak_rss_kib<2800*1024','min_host_kib>=4608*1024','two distinct CPUs','AS==6GiB','file_bytes==96MiB','21 network syscalls blocked','3 socket EPERM proofs'],actual_original_guard_numeric_measurements_not_persisted=True,actual_original_supervisor_seconds=None,actual_original_supervisor_peak_rss_kib=None,actual_original_supervisor_min_host_kib=None,actual_original_native_script_elapsed_s=prog[-1]['elapsed_s'],actual_original_native_guard_config_marker=g[0],actual_complete_bounded_private_native_log_sha256=LOG_SHA,actual_original_scope_host_script_sha256=G_SHA,actual_original_guard_pass_call_ast_sha256=dig(ast.dump(calls[0][1],include_attributes=False)),actual_original_host_validate_partial_call_ast_sha256=dig(ast.dump(calls[1][1],include_attributes=False)),actual_exact_host_and_bundled_native_scope_binding=dialect,actual_existing_original_native_progress=prog,actual_local_original_vs_neutral_independent_decoded_byte_identity=after,actual_original_master_sha256=r.O,actual_neutral_master_sha256=r.C,actual_original_author_receipt_sha256=r.A,actual_original_author_guard_receipt_sha256=r.G,actual_neutral_metadata_receipt_sha256=r.M,actual_native_binary_sha256=r.old.NATIVE_SHA,original_guard_sha256=r.OLD_G,actual_original_host_scope_source_pins=r.NEW,actual_native_dialect_binding_sha256=DIALECT_BINDING_SHA,actual_same_bundled_plan_sha256=P_SHA,original_attempt_not_retried=True,local_only=True,remote_readback_verified=False)
 return v,guard
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',required=True,choices=['ROOT_COORDINATED_RHODO_V24731_EXISTING_CORE_POSTVALIDATE_ONLY']);p.parse_args();v,g=recover();out=r.R/(r.STEM+'-scope-01-core-dialect-recovered');need(not out.exists()and not out.is_symlink(),'fresh existing result recovery receipt only')
 out.mkdir(mode=0o700);rp=out/'native-reopen-scope.json';rp.write_text(json.dumps(v,indent=2)+'\n');g['actual_exact_native_scope_receipt_sha256']=sha(rp);g['actual_exact_native_scope_receipt_bytes']=rp.stat().st_size;gp=out/'guard-receipt.json';gp.write_text(json.dumps(g,indent=2)+'\n')
 print('EXISTING_ACTUAL_CORE_POSTVALIDATED_NO_RERUN '+json.dumps(dict(native_scope_sha256=sha(rp),guard_receipt_sha256=sha(gp),actual_native_physical_scope_marker_recovered=True,all_previous_original_guard_predicates_observed_pass=True,exact_numeric_values_not_retained=True)),flush=True)
if __name__=='__main__':main()
