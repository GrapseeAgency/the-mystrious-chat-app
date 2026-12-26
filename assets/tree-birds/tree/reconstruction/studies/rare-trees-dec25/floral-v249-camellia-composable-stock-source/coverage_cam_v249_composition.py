"""Exact original Cam V249 native outer verifier physical/comparison
and parent guard AST coverage. Only single-run orchestration/marker
replaced by actual independently reopened scopes. No actual native
scope here.
"""
import ast,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;ORIG=ROOT/'floral-v249-camellia-additive-native-source/verify_v249_complete_current_local.py';GUARD=ROOT/'floral-v249-camellia-local-preserve-reopen-prep/guard_v249_camellia_exact_local_reopen.py'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dig(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def ast_index(t,ranges):return [i for i,x in enumerate(t.body)if any(a<=x.lineno and x.end_lineno<=b for a,b in ranges)]
def parse_original():
 need(sha(ORIG)=='19de52c3a543d4d8e5a2ec8f911610e6e2bf1d43239d9542ee1c72a80fd20560'and sha(GUARD)=='2fde9b97407d05dce4b084dbcb5db2877e5168897b1e90d5762e040421459493','exact original V249 verifier/guard source changed');return ast.parse(ORIG.read_text()),ast.parse(GUARD.read_text())
def plan_coverage():
 t,g=parse_original();new=ast_index(t,((1,33),(49,58),(60,67)));comp=ast_index(t,((44,46),(59,59)));old=ast_index(t,((37,43),(47,48),(68,68)))
 need(set(new)|set(comp)|set(old)==set(range(len(t.body))) and not(set(new)&set(comp)),'original V249 physical/comparison AST statement omitted')
 # Original outer script all native assertions and all actual source
 # proof assignments covered, except old single full-run marker
 # orchestration (exact replacement by actual prior scopes).
 main=next(x for x in g.body if isinstance(x,ast.FunctionDef)and x.name=='main');post=list(range(20,30));need([main.body[i].lineno for i in post]==[32,32,32,33,34,34,35,35,36,37],'exact original V249 guard postcondition boundaries changed')
 fields=[x.targets[0].slice.value for i in ast_index(t,((60,67),))for x in (t.body[i],)];need(len(fields)==8,'actual new V249 receipt exact field count changed')
 return dict(scope='Exact old complete V249 physical outer V248+new leaf and all original old scope replay plus unchanged parent guard postconditions. Only single marker orchestration replaced. No native execution yet.',original_outer_verifier_sha256=sha(ORIG),original_guard_sha256=sha(GUARD),original_outer_native_specific_statement_indices=new,original_outer_exact_comparison_and_final_truth_indices=comp,original_outer_single_marker_orchestration_replaced_indices=old,original_outer_statement_count=len(t.body),original_new_specific_exact_receipt_fields=fields,original_guard_exact_postcondition_statement_indices=post)
def exec_idx(t,idx,p,ns):exec(compile(ast.fix_missing_locations(ast.Module(body=[t.body[i]for i in idx],type_ignores=[])),str(p),'exec'),ns)
def exact_original_compare_and_truth(actual_old_fields,prior_old,actual_new_fields):
 t,g=parse_original();p=plan_coverage();need(set(actual_new_fields)==set(p['original_new_specific_exact_receipt_fields']),'all actual new V249 original physical proof fields required')
 # The former original single full-run marker is replaced only by the
 # actual complete exactly composed old physical receipt. Comparison
 # source expressions and exact skip set unchanged.
 ns=dict(oldref=prior_old,markers=[json.dumps(actual_old_fields)],need=need,json=json)
 exec_idx(t,ast_index(t,((44,46),)),ORIG,ns);rec=ns['rec'];need(not set(rec)&set(actual_new_fields),'actual old/new source proof field collision');rec.update(actual_new_fields)
 exec_idx(t,ast_index(t,((59,59),)),ORIG,ns);return rec
def exact_guard_postconditions(ns):
 _,g=parse_original();main=next(x for x in g.body if isinstance(x,ast.FunctionDef)and x.name=='main');p=plan_coverage();exec(compile(ast.fix_missing_locations(ast.Module(body=[main.body[i]for i in p['original_guard_exact_postcondition_statement_indices']],type_ignores=[])),str(GUARD),'exec'),ns)
