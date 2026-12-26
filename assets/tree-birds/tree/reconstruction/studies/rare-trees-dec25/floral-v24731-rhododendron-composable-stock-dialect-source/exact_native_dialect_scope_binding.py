"""Original immutable stock scopes bound additionally to same Blender
bundled Python 3.11 AST dialect. Host Python3.12 adds type_params etc to
ast.dump; all original source SHA, indices, field expressions, actual
old guard and wrapper postconditions are identical. Only dialect digest
comparison corrected; no native check removed.
"""
import sys,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;OLD=D.parent/'floral-v24731-rhododendron-composable-stock-source';sys.path.insert(0,str(OLD))
from exact_stock_scope_plan import coverage_plan,dig,SCOPES,EXTRA
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
P=BUNDLED_PLAN=D/'actual-bundled-python311-exact-stock-scope-coverage.json';P_SHA='83da245da5f57fcb5bb380a33391d21ac86f326068ad1b3b1d61380c2eed8706'
BUNDLED=Path('/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/4.3/python/bin/python3.11');BUNDLED_SHA='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
EXPECTED={'01-core':'d2367aac9d6daefcb188dc780d3449eb3111243461a8e97f1b850f3c00bcf019','02-juvenile-material':'a741501509b0bba9fc97a613e6edcb0aab8e1bbef220736b143181018b94d2b6','03-apical-support':'e5393f2f164af9368c26b8ff4f455cbfac0957ce72cc43f9451d10e6fcc4b9c6','04-branch-bud':'9e29d5728a11f74de4ab769b4b30d3e4dcb357e05dfcfa4110bccaab0c2474db','05-body-owner':'920cca1c4259f0dd3cc9e25b60517c8d0b919724a08c558c7c5ffd19cdcf8f22'}
def dialect_plans():
 need(sha(P)==P_SHA and sha(BUNDLED)==BUNDLED_SHA,'exact measured native AST dialect/bundled Python provenance differs')
 host=coverage_plan();native=json.loads(P.read_text());need(set(host)==set(native)and all(dig(host[k])==dig(native[k])for k in host if k!='scope_rows'),'native/host coverage outside AST row differs')
 for h,n in zip(host['scope_rows'],native['scope_rows']):
  q=h['scope'];need(q==n['scope'] and dig(n)==EXPECTED[q]and set(h)==set(n),'exact native AST scope row changed')
  diff={k for k in h if dig(h[k])!=dig(n[k])};need(diff==({'original_base_exact_statement_digest'}if q!='05-body-owner'else set()),'non-dialect native/host physical coverage discrepancy')
 return host,native
def rows(q):
 h,n=dialect_plans();return next(x for x in h['scope_rows']if x['scope']==q),next(x for x in n['scope_rows']if x['scope']==q)
def validate_actual_partial(v,q,C):
 h,n=rows(q);need(v['species']=='rhododendron-arboreum'and v['source_sha256']==C and v['scope']==q and v['partial_only']is True and v['actual_original_exact_ast_scope_proof_sha256']==dig(n)==EXPECTED[q]and v['actual_source_unchanged']is True and set(v['actual_original_scope_fields'])==set(h['exact_original_receipt_fields'])|set(h['extra_wrapper_receipt_fields']),'actual distinct exact native scope physical/source/identity fields mismatch')
 return dict(host_scope_digest=dig(h),actual_same_bundled_native_scope_digest=dig(n),original_statement_indices_and_receipt_fields_exact_same=True,source_only_ast_dialect_difference=('original_base_exact_statement_digest' if q!='05-body-owner'else'none'))
