"""Exact original V249 native-specific physical source clauses, on a
fresh actual neutral master stock reopen. Original source prefix and
inventory, V248 real rooted habitat and three actual physical distal
leaf assertions executed byte-identical AST. Old full native physical
comparison is deferred to separately actual distinct original scopes;
no fabricated original proof in this specific new-leaf partial receipt.
"""
import ast,sys,hashlib,json,time
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;PLAN=ROOT/'floral-v24731-rhododendron-composable-stock-source';sys.path.insert(0,str(PLAN))
from exact_stock_scope_plan import parse,BASE,indices,exec_indices,dig
ORIG=ROOT/'floral-v249-camellia-additive-native-source/verify_v249_complete_current_local.py';BRANCH=ROOT/'floral-v243-branch-flush-bark-source/branch_flush_plan.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(ORIG)=='19de52c3a543d4d8e5a2ec8f911610e6e2bf1d43239d9542ee1c72a80fd20560'and sha(BRANCH)=='cc90a189d95245018060cf6caa57cca6deb1b0d8e5d27539612000a532f687de','exact original V249 stock/branch source changed')
sys.path.insert(0,str(BRANCH.parent))
t=time.monotonic()
def stage(name):print('V249_SPECIFIC_NATIVE_PROGRESS '+json.dumps(dict(stage=name,elapsed_s=round(time.monotonic()-t,3))),flush=True)
orig=ast.parse(ORIG.read_text());base=parse(BASE);ns249={'__file__':str(ORIG),'__name__':'__main__'}
stage('exact_original_V249_prefix_custody_begin');exec_indices(orig,indices(orig,((1,33),)),ORIG,ns249);stage('exact_original_V249_prefix_custody_complete')
a=ns249['a'];src=ns249['src'];pin=a.sha256;args=list(sys.argv);sys.argv=[str(BASE),'--','--input',str(src),'--sha256',pin];ns={'__file__':str(BASE),'__name__':'__main__'}
stage('actual_same_original_native_body_scene_init');exec_indices(base,indices(base,((1,68),(164,169))),BASE,ns);stage('actual_same_original_native_body_scene_init_complete');sys.argv=args
need(ns['slug']=='camellia-japonica'and ns['source']==src,'actual same exact Cam source scene differs')
# Original V249 alias line49 reads old wrapper's native scene and base
# graph namespaces. Here these are directly actual fresh native state,
# not a previous receipt used in place of current actual geometry.
ns249['old']={'bpy':ns['bpy'],'scene':ns['s'],'core':ns['core'],'ns':ns}
stage('actual_original_scene_inventory_source_begin');exec_indices(orig,indices(orig,((49,53),)),ORIG,ns249);stage('actual_original_scene_inventory_source_complete')
stage('actual_exact_previous_V248_groundcover_source_begin');exec_indices(orig,indices(orig,((54,55),)),ORIG,ns249);stage('actual_exact_previous_V248_groundcover_source_complete')
stage('actual_new_three_true_distal_leaf_physical_source_begin');exec_indices(orig,indices(orig,((56,58),)),ORIG,ns249);stage('actual_new_three_true_distal_leaf_physical_source_complete')
# Original line59 (all prior original tree physical comparison True)
# is NOT set here. It is executed after actual original scopes compose
# and exact source comparison lines44–46 pass at root.
ns249['rec']={};exec_indices(orig,indices(orig,((60,67),)),ORIG,ns249)
rec=ns249['rec'];actual=sys.modules['branch_flush_plan'];need(Path(actual.__file__).resolve()==BRANCH and sha(BRANCH)=='cc90a189d95245018060cf6caa57cca6deb1b0d8e5d27539612000a532f687de'and sha(src)==pin,'actual correct original imported branch or native input changed')
print('NATIVE_REOPEN_VERIFIED '+json.dumps(dict(species='camellia-japonica',source_sha256=pin,scope='06-new-three-and-original-inventory',partial_only=True,actual_new_scope_original_source_sha256=sha(ORIG),actual_new_scope_original_source_statement_indices=indices(orig,((1,33),(49,58),(60,67))),actual_new_scope_original_source_fields=rec,actual_source_unchanged=True),separators=(',',':')),flush=True)
