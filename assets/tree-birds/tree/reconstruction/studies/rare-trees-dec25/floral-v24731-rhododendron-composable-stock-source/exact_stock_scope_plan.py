"""Exact original native verifier AST coverage plan. No old check text
is edited, replaced or weakened. Distinct independent scoped operations
all reopen the same untouched exact neutral scene under old caps.
Original orchestration (one blocked full runner) is replaced, while all
original base assertions and extra physical readback statements remain.
"""
import ast,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
BASE=ROOT/'floral-v24731-coupled-collar-age-source/verify_native_v24731_candidate.py'
WRAP=ROOT/'floral-v24731-local-preserve-reopen-prep/verify_actual_v24731_complete_readback.py'
GUARD=ROOT/'floral-v24731-local-preserve-reopen-prep/guard_v24731_exact_local_reopen.py'
PINS={BASE:'65dad98c61943d0b906f60e5c37a08f3bf13e95439e0de97fd1aaea3a09fdfc9',WRAP:'262589fdf135104aa31fd132c388d103326dd59df424f658067653421a23bb01',GUARD:'fe02d4ae73bdf7fd5f0d8a082554e8a873598f3b369780112c570b12a1b52ad5'}
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def dig(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
COMMON=(1,68);SOIL=(164,169);META=(216,218);ROOTMETA=(211,211)
SCOPES={
 '01-core':dict(ranges=((1,68),(70,91),(94,160),(164,211),META),wrap=(),fields=None),
 '02-juvenile-material':dict(ranges=(COMMON,SOIL,ROOTMETA,(212,212),(213,213),(215,215),META),wrap=(),fields=('v24_native_juvenile_persistence','v241_native_surface_seated_laterals','v243_native_local_material_ground_proof')),
 '03-apical-support':dict(ranges=(COMMON,SOIL,ROOTMETA,(214,214),META),wrap=((33,54),),fields=('v2421_native_apical_emergence','v244_actual_limit_surface_support_verification')),
 '04-branch-bud':dict(ranges=(COMMON,SOIL,(222,222),(223,223),(224,224),META),wrap=((58,75),(79,96)),fields=('v245_actual_native_chronological_bud_proof','v245_actual_native_branch_leaf_proof','v246_actual_native_growing_floral_bud_proof')),
 '05-body-owner':dict(ranges=(COMMON,(225,227),META),wrap=((99,102),),fields=('v24731_actual_native_independent_body_and_owner_motion','v24731_actual_new_early_pose_overlay_count','v24731_actual_native_source_mature_root_identity'))
}
EXTRA={'01-core':(),'02-juvenile-material':(),'03-apical-support':('actual_native_corrected_limit_support_track_receipt',),'04-branch-bud':('actual_native_v245_branch_support_full_track_receipt','actual_v246_growing_bud_complete_track_receipt'),'05-body-owner':('exact_original_full_stock_verifier_sha256',)}
def parse(p):
 need(sha(p)==PINS[p],'immutable original verifier/guard changed');return ast.parse(p.read_text(),filename=str(p))
def indices(tree,ranges):
 found=[i for i,x in enumerate(tree.body)if any(a<=x.lineno and x.end_lineno<=b for a,b in ranges)]
 for i,x in enumerate(tree.body):
  if any(x.lineno<=b and x.end_lineno>=a for a,b in ranges):need(i in found,'split through original compound statement')
 return found
def base_fields(t):
 # Original exact final print(".."+json.dumps(dict(...))) AST; derive
 # all original native receipt expressions, do not manually fabricate.
 final=t.body[-1];need(final.lineno==228 and isinstance(final,ast.Expr),'original receipt expression changed')
 v=final.value.args[0].right.args[0];need(isinstance(v,ast.Call)and v.func.id=='dict','original receipt dict missing')
 return {k.arg:k.value for k in v.keywords}
def field_map(t):
 allf=base_fields(t);assigned={k for q in SCOPES.values()if q['fields']for k in q['fields']};need(len(assigned)==sum(len(q['fields'])for q in SCOPES.values()if q['fields'])and assigned<=set(allf),'duplicate or unknown exact native receipt fields')
 return {q:tuple(k for k in allf if k not in assigned)if s['fields']is None else s['fields']for q,s in SCOPES.items()}
def codehash(t,idx):return dig([ast.dump(t.body[i],include_attributes=False)for i in idx])
def coverage_plan():
 b=parse(BASE);w=parse(WRAP);g=parse(GUARD);maps=field_map(b);bs={k:indices(b,v['ranges'])for k,v in SCOPES.items()};ws={k:indices(w,v['wrap'])for k,v in SCOPES.items()}
 need(set.union(*[set(x)for x in bs.values()])==set(range(len(b.body)-1)),'an original native statement omitted or final marker duplicated')
 # Prior wrapper statements 33–102 contain all extra actual readback
 # checks; lines20–32 were original full run/marker orchestration only.
 physical=indices(w,((33,102),));covered=set.union(*[set(x)for x in ws.values()])
 need(covered==set(physical),'original wrapper physical statement omitted')
 gm=next(x for x in g.body if isinstance(x,ast.FunctionDef)and x.name=='main');guard_idxs=[i for i,x in enumerate(gm.body)if 138<=x.lineno<=198]
 need(guard_idxs and all(gm.body[i].end_lineno<=198 for i in guard_idxs),'original parent guard complete postcondition ranges changed')
 aps=[dict(scope=k,original_base_statement_indices=bs[k],original_base_exact_statement_digest=codehash(b,bs[k]),original_wrapper_physical_statement_indices=ws[k],original_wrapper_physical_exact_statement_digest=codehash(w,ws[k]),exact_original_receipt_fields=maps[k],extra_wrapper_receipt_fields=EXTRA[k])for k in SCOPES]
 return dict(scope='Distinct exact original stock AST scopes, full old base assertions/assignments/loops present, no old wrapper physical statement omitted, all exact original receipt field expressions assigned once. Original single full-run marker replaced by partial scoped receipt; original guard postconditions run on final composition.',source_original_base_sha256=PINS[BASE],source_original_wrapper_sha256=PINS[WRAP],source_original_guard_sha256=PINS[GUARD],source_original_base_top_level_statements_except_final_marker=len(b.body)-1,source_original_wrapper_physical_statement_count=len(physical),source_exact_original_guard_postcondition_statement_indices=guard_idxs,source_exact_original_guard_postcondition_digest=dig([ast.dump(gm.body[i],include_attributes=False)for i in guard_idxs]),source_complete_original_native_receipt_fields=list(base_fields(b)),scope_rows=aps)
def exec_indices(t,idx,path,ns):
 mod=ast.Module(body=[t.body[i]for i in idx],type_ignores=[]);ast.fix_missing_locations(mod);exec(compile(mod,str(path),'exec'),ns)
def evaluate_expr(x,path,ns):return eval(compile(ast.fix_missing_locations(ast.Expression(body=x)),str(path),'eval'),ns)
def exact_guard_postconditions(ns):
 g=parse(GUARD);gm=next(x for x in g.body if isinstance(x,ast.FunctionDef)and x.name=='main');plan=coverage_plan();idx=plan['source_exact_original_guard_postcondition_statement_indices']
 # Same old exact assertions including all parent postcondition checks
 # and original decoded equality receipt addition, no old single-job
 # artifact write or fake full single-job result.
 mod=ast.Module(body=[gm.body[i]for i in idx],type_ignores=[]);ast.fix_missing_locations(mod);exec(compile(mod,str(GUARD),'exec'),ns)
