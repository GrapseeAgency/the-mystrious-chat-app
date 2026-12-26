"""Additive import-closure only correction to prior V249 native stock.
Run exact byte-identical original verifier, no geometry/physical gates
edited. Missing existing original V243 branch_flush_plan is supplied at
its exact reviewed source directory. No native execution by worker.
"""
import sys,runpy,hashlib,importlib.util
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;ORIG=ROOT/'floral-v249-camellia-additive-native-source/verify_v249_complete_current_local.py';BRANCH=ROOT/'floral-v243-branch-flush-bark-source/branch_flush_plan.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(ORIG)=='19de52c3a543d4d8e5a2ec8f911610e6e2bf1d43239d9542ee1c72a80fd20560'and sha(BRANCH)=='cc90a189d95245018060cf6caa57cca6deb1b0d8e5d27539612000a532f687de','exact original full stock or authentic prior branch source changed')
# Exact original missing import source, not an alias or duplicate.
need('branch_flush_plan'not in sys.modules,'fresh branch source import expected before original full stock')
sys.path.insert(0,str(BRANCH.parent))
spec=importlib.util.find_spec('branch_flush_plan');need(spec and Path(spec.origin).resolve()==BRANCH,'authentic exact branch source search result differs')
print('V249_IMPORT_CLOSURE_FIXED_WITH_EXACT_ORIGINAL_SOURCE',flush=True)
runpy.run_path(str(ORIG),run_name='__main__')
# Native supervisor requires rc0 in addition to original success marker.
# This actual resolved module check cannot be bypassed by a fake path.
actual=sys.modules.get('branch_flush_plan');need(actual and Path(actual.__file__).resolve()==BRANCH and sha(BRANCH)=='cc90a189d95245018060cf6caa57cca6deb1b0d8e5d27539612000a532f687de','actual imported old branch source differs')
