"""Root-only exact distinct original AST native verifier scope. No scene
save, author, render, native input mutation, or full acceptance claim.
Emits partial original expression-backed fields only. Old scope marker
retained for original bounded supervisor protocol; payload marks partial.
"""
import sys,json,time,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from exact_stock_scope_plan import *
t=time.monotonic()
def stage(name,**kw):print('SCOPED_NATIVE_PROGRESS '+json.dumps(dict(stage=name,elapsed_s=round(time.monotonic()-t,3),**kw)),flush=True)
need('--'in sys.argv,'exact native scope arguments');argv=sys.argv[sys.argv.index('--')+1:]
need(len(argv)==6 and argv[0]=='--input' and argv[2]=='--sha256'and argv[4]=='--scope' and argv[5]in SCOPES,'exact root native scope request')
src=Path(argv[1]);pin=argv[3];scope=argv[5];need(sha(src)==pin and 'Rhododendron-Arboreum' in src.name,'wrong untouched exact native input')
# Original argparse sees precisely its original arguments.
sys.argv=sys.argv[:-2];base=parse(BASE);wrap=parse(WRAP);plan=coverage_plan();row=next(x for x in plan['scope_rows']if x['scope']==scope)
ns={'__file__':str(BASE),'__name__':'__main__'}
stage('original_stock_scope_begin',scope=scope)
for a,b in SCOPES[scope]['ranges']:
 stage('original_base_range_begin',first_line=a,last_line=b)
 exec_indices(base,indices(base,((a,b),)),BASE,ns)
 stage('original_base_range_complete',first_line=a,last_line=b)
need(ns['slug']=='rhododendron-arboreum'and ns['source']==src,'actual independent reopened exact species/source differs')
receipt={name:evaluate_expr(base_fields(base)[name],BASE,ns)for name in row['exact_original_receipt_fields']}
# Execute original wrapper only for its assigned physical checks, never
# fabricate a result marker of the old full run. Pass the same native
# original namespaces and actual partial original receipt fields.
ws={'__file__':str(WRAP),'__name__':'__main__','ns':ns,'receipt':receipt}
exec_indices(wrap,indices(wrap,((1,19),)),WRAP,ws)
if scope in ('04-branch-bud','05-body-owner'):
 # Duplicate exactly the original wrapper alias statement (line33)
 # and body-frame setup (line41) where it is needed by independent
 # original physical proof. No fabricated previous scope proof.
 exec_indices(wrap,indices(wrap,((33,33),(41,41))),WRAP,ws)
 receipt['sha256']=pin
 if scope=='05-body-owner':ws['rho']=ws['species'].startswith('rho')
for a,b in SCOPES[scope]['wrap']:
 stage('original_wrapper_range_begin',first_line=a,last_line=b)
 exec_indices(wrap,indices(wrap,((a,b),)),WRAP,ws)
 stage('original_wrapper_range_complete',first_line=a,last_line=b)
if scope in ('04-branch-bud','05-body-owner'):receipt.pop('sha256',None)
need(set(receipt)==set(row['exact_original_receipt_fields'])|set(row['extra_wrapper_receipt_fields']),'original exact scope receipt field coverage mismatch')
need(sha(src)==pin,'immutable reopened original source changed')
stage('scope_complete_no_full_stock_claim',scope=scope)
print('NATIVE_REOPEN_VERIFIED '+json.dumps(dict(species=ns['slug'],source_sha256=pin,scope=scope,partial_only=True,actual_original_exact_ast_scope_proof_sha256=dig(row),actual_original_scope_fields=receipt,actual_source_unchanged=True),separators=(',',':')),flush=True)
