"""Read-only D8 verifier import closure audit; no native execution."""
import ast,symtable,builtins,json,hashlib,sys
from pathlib import Path
sys.dont_write_bytecode=True
PINS={'spruce_d8_geometry.py':'43493d1f242ae0a52259eae35df3a580c46ae82831340f44ba1561f97c221a66','spruce_d8_native.py':'a4b0f139d3f1c51b28cef86afa28140c0f19aa7a1fc437058e6c07bd933e417f','spruce_d8_verify_text_fixed.py':'3bab4e74672d12184959f1a314fe5cc2b70a8dac2069674537e17831d5987db4','verify_d8_cached_text_fixed.py':'c20cb91a7a3eb826f7328fad0abac979f9dbd2cd31560b6d9a3208dcf75b8ef7','reopen_d8_cached_text_fixed.py':'e20bf4aa4fe6968161c5091e044227be6bf8e5dc903967c5f5b74df1a3ec86e4','verify_d8_cached_import_fixed.py':'0cfc742f0406b329e421d0b7108e95805f859f2e972d03f7bbb28f2e29302b99','reopen_d8_cached_import_fixed.py':'418792146f5e630ad852cf1ef8635d7126e86acbc94e3aaf10358992a2f30495'}
def H(s):return hashlib.sha256(s.encode()).hexdigest()
def defs(t):return {s.get_name()for s in t.get_symbols()if s.is_assigned()or s.is_imported()or s.is_namespace()or s.is_parameter()}
def audit(files):
    assert set(files)==set(PINS)and all(H(s)==PINS[n]for n,s in files.items())
    old=files['verify_d8_cached_text_fixed.py'];new=files['verify_d8_cached_import_fixed.py']
    assert old.replace('import collections, json, math, struct, hashlib','import collections, json, math, struct, hashlib\nimport numpy as np',1).replace('from spruce_bark_maturity import NAMES,REST,CLOCK_PROP','from spruce_bark_maturity import NAMES,REST,CENTER,CLOCK_PROP',1)==new
    assert files['reopen_d8_cached_text_fixed.py'].replace('from verify_d8_cached_text_fixed import verify_structural','from verify_d8_cached_import_fixed import verify_structural',1)==files['reopen_d8_cached_import_fixed.py']
    modules={}
    for n,s in files.items():
        ast.parse(s);t=symtable.symtable(s,n,'exec');modules[n]=(s,t,defs(t))
    results={}
    for n,(s,t,defined)in modules.items():
        extra=set()
        for a in ast.walk(ast.parse(s)):
            if isinstance(a,ast.ImportFrom)and any(x.name=='*'for x in a.names):
                source=a.module+'.py';assert source in modules;extra.update(x for x in modules[source][2]if not x.startswith('_'))
        valid=set(dir(builtins))|defined|extra|{'__name__','__file__','__package__','__loader__','__spec__','__builtins__','__annotations__'}
        errors=[]
        def walk(x):
            bad=sorted(z.get_name()for z in x.get_symbols()if z.is_referenced()and z.is_global()and z.get_name()not in valid)
            if bad:errors.append(dict(function=x.get_name(),unbound=bad))
            for q in x.get_children():walk(q)
        walk(t);results[n]=errors
    assert results['verify_d8_cached_text_fixed.py']==[dict(function='verify_other_skin_D8',unbound=['CENTER','np'])]
    assert all(not v for n,v in results.items()if n!='verify_d8_cached_text_fixed.py')
    return dict(scope='Exact D8 existing native verifier-only missing imports correction, all original assertions unchanged.',source_hashes=PINS,actual_full_module_symbol_table_global_reference_checks=results,actual_original_Text_ID_and_payload_verifier_untouched=True,actual_only_two_missing_imports_added=['numpy as np','spruce_bark_maturity.CENTER'],actual_only_readback_module_import_name_updated=True,actual_original_native_author_and_native_master_not_modified=True)
if __name__=='__main__':
    d=Path(sys.argv[1]);files={n:(d/n).read_text()for n in PINS};print(json.dumps(audit(files),sort_keys=True,indent=2))
