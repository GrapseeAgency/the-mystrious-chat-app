"""Root-only fresh additive V249 independent stock import correction.
Execute exact previous old guard main AST with only output/state suffix
and exact native wrapper path/permit changed. All original physical
assertions, source custody before/after, old native supervisor and
resource caps remain unchanged. No worker native.
"""
import ast,sys,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;OLD=ROOT/'floral-v249-camellia-local-preserve-reopen-prep';OG=OLD/'guard_v249_camellia_exact_local_reopen.py'
OG_SHA='2fde9b97407d05dce4b084dbcb5db2877e5168897b1e90d5762e040421459493'
V=D/'verify_v249_exact_original_with_branch_path.py';VSHA='1c728da4a8db7af79f995eed03f7db726fdd5ed876a6370916e93c9034b2771d'
PROOF=D/'v249-exact-authentic-early-import-closure-proof.json';PSHA='59ff1856de808ef4fa7f89256cfa500c21fdc453ab095aba5d4610abbef31fbe'
BRANCH=ROOT/'floral-v243-branch-flush-bark-source/branch_flush_plan.py';BSHA='cc90a189d95245018060cf6caa57cca6deb1b0d8e5d27539612000a532f687de'
FAILED=ROOT/'camellia-japonica/native-v249-selective-real-distal-leaf-clean-reopen-state/native-bounded-private.log';FSHA='949f73dfc06ef5ce4f249f59a005b581957d6bd53ebd58ab2f2f625010e6bce2'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(OG)==OG_SHA,'exact original previous stock guard changed');sys.path.insert(0,str(OLD));import guard_v249_camellia_exact_local_reopen as old
def pins():
 old.pins()
 for p,h in ((OG,OG_SHA),(V,VSHA),(PROOF,PSHA),(BRANCH,BSHA),(FAILED,FSHA)):
  need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact original/additive authentic branch import source or former failed log changed')
 info=json.loads(PROOF.read_text());need(info['source_recursive_local_file_count']==30 and info['authentic_branch_previous_actual_V24731_guard_pin']is True,'original exact static source import closure differs')
 for x in info['source_recursive_unique_files']:
  p=(ROOT/x['path']).resolve();need(p.is_relative_to(ROOT)and p.is_file()and sha(p)==x['sha256'],'exact earlier recursive original stock import source changed')
 # Original failed scope did not produce any accepted receipt. Its
 # original log and state stay untouched; new output/state fresh only.
 prior=ROOT/old.SPECIES/(old.NEW_STEM+'-clean-reopen');need(not prior.exists()or not any(prior.iterdir()),'previous failed stock unexpected accepted output')
def main():
 pins();t=ast.parse(OG.read_text());m=next(x for x in t.body if isinstance(x,ast.FunctionDef)and x.name=='main');before=ast.dump(m,include_attributes=False)
 k=[x for x in ast.walk(m)if isinstance(x,ast.Constant)and x.value=='-clean-reopen'];need(len(k)==1,'exact previous stock output suffix AST changed');k[0].value='-clean-reopen-importfix'
 # Confirm exact prior AST differs only by this literal. Namespace uses
 # exact old module methods and original old physical assertions.
 need(ast.dump(m,include_attributes=False).replace("value='-clean-reopen-importfix'","value='-clean-reopen'")==before,'old original actual stock postconditions changed')
 ns=dict(vars(old));ns.update(VERIFY=V,VERIFY_SHA=VSHA,PERMIT='ROOT_COORDINATED_FLORAL_V249_CAMELLIA_DISTAL_IMPORTFIX_REOPEN_ONLY',pins=pins,LOCAL_PINS=dict(old.LOCAL_PINS,**{'../floral-v249-camellia-stock-importfix-source/verify_v249_exact_original_with_branch_path.py':VSHA,'../floral-v249-camellia-stock-importfix-source/v249-exact-authentic-early-import-closure-proof.json':PSHA,'../floral-v243-branch-flush-bark-source/branch_flush_plan.py':BSHA}))
 module=ast.Module(body=[m],type_ignores=[]);ast.fix_missing_locations(module);exec(compile(module,str(OG),'exec'),ns);ns['main']()
if __name__=='__main__':main()
