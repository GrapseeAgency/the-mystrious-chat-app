"""Static source-only original V249 pre-full-stock import closure audit.
No bpy import, no Blender, no execution of verifier. Resolve exact actual
direct source paths before old full stock run, preserve known original
dynamic path insertions, guard reviewed authentic branch source hash.
"""
import ast,sys,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;ORIG=ROOT/'floral-v249-camellia-additive-native-source/verify_v249_complete_current_local.py';BRANCH=ROOT/'floral-v243-branch-flush-bark-source/branch_flush_plan.py';OLDGUARD=ROOT/'floral-v24731-native-author-prep/guard_v24731_author_only.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(ORIG)=='19de52c3a543d4d8e5a2ec8f911610e6e2bf1d43239d9542ee1c72a80fd20560' and sha(BRANCH)=='cc90a189d95245018060cf6caa57cca6deb1b0d8e5d27539612000a532f687de'
a=ast.parse(OLDGUARD.read_text());pins=next(ast.literal_eval(x.value)for x in a.body if isinstance(x,ast.Assign)and any(isinstance(z,ast.Name)and z.id=='PINS'for z in x.targets));assert pins['../floral-v243-branch-flush-bark-source/branch_flush_plan.py']==sha(BRANCH)
# Original top-level source list is inserted in the printed order via
# insert(0); the two original custody imports subsequently prepend the
# earlier local V248 source dirs. This exact direct dependency closure
# doesn't need any newer optional implementation module.
orig_dirs=['floral-pair-engine-v2.3-root-ribs','floral-v248-actual-shade-understory-source','floral-v248-additive-native-derivative-prep','floral-v245-young-branch-anatomy-source','floral-v244-integrated-physical-candidate','floral-v2421-apical-runtime-source','floral-v244-apical-evaluated-skin-source','floral-v241-juvenile-surface-seats','floral-v24-juvenile-persistence','floral-v246-mature-cambial-union-source']
path=[ROOT/'floral-v248-additive-native-derivative-prep',ROOT/'floral-v248-local-preserve-reopen-prep',ORIG.parent,*[ROOT/x for x in reversed(orig_dirs)],BRANCH.parent]
assert len([p for p in path if (p/'branch_flush_plan.py').exists()])==1
# All statically referenced nonnative/nonstdlib top-level/file imports,
# including imports nested in function bodies, resolve to authentic
# local source files. Old full stock itself uses the separate already
# reviewed exact native closure and remains unchanged.
seen=set();pending=[ORIG];edges=[]
for p in pending:
 if p in seen:continue
 seen.add(p)
 for a in ast.walk(ast.parse(p.read_text())):
  mods=[j.name.split('.')[0]for j in a.names]if isinstance(a,ast.Import)else[a.module.split('.')[0]]if isinstance(a,ast.ImportFrom)and a.module and not a.level else[]
  for name in mods:
   if name in ('bpy','mathutils','zstandard')or name in sys.stdlib_module_names:continue
   candidates=[d/(name+'.py')for d in path if(d/(name+'.py')).is_file()];assert candidates,(p,name)
   selected=candidates[0];edges.append(dict(source=p.relative_to(ROOT).as_posix(),module=name,resolved=selected.relative_to(ROOT).as_posix(),source_sha256=sha(selected)))
   if selected not in seen:pending.append(selected)
out=dict(scope='Static exact earlier source import closure after adding one authentic missing original directory. No native import/runtime proof; original prior complete verifier source untouched. All direct recursive local imports resolved, builtin bpy/mathutils in native runtime.',original_verifier_sha256=sha(ORIG),authentic_old_branch_source_sha256=sha(BRANCH),authentic_branch_previous_actual_V24731_guard_pin=True,original_old_stock_log_import_failure_source_sha256='949f73dfc06ef5ce4f249f59a005b581957d6bd53ebd58ab2f2f625010e6bce2',source_search_dirs=[p.relative_to(ROOT).as_posix()for p in path],source_recursive_local_file_count=len(seen),source_recursive_unique_files=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p))for p in sorted(seen)],source_recursive_local_module_edges=edges)
f=D/'v249-exact-authentic-early-import-closure-proof.json';assert not f.exists();f.write_text(json.dumps(out,indent=2)+'\n');print(len(seen),len(edges),f.stat().st_size,sha(f))
