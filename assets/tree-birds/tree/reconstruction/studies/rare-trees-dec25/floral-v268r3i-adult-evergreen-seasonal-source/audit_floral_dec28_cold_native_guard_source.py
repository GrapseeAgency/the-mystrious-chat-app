"""Pure ordinary source audit of new cold Cam guard. Never launches Blender,
private worker or native subprocess. Historical resource/security functions
must be AST-identical, while new binary is explicitly distinct and pinned."""
from pathlib import Path
import ast,hashlib,json,importlib.util
D=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
old=D.parent/'floral-pair-engine-v2.3-root-ribs'/'guard_native_author.py'
new=D/'floral_dec28_cold_native_supervisor.py'
outer=D/'guard_floral_dec28_cam_root_transition_cold_native.py'
assert sha(old)=='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
assert sha(new)=='ef2fbe083e137e25ee0ba791cdfc88244c0735a2d64cfac0eaac2f51ff749899'
assert sha(outer)=='2b6280669ea4bdf76af0e130330fccb32d787418dcbc4ba57a115c3d18251f87'
pa,pb=ast.parse(old.read_text()),ast.parse(new.read_text())
def functions(p):return {n.name:ast.dump(n,include_attributes=False)for n in p.body if isinstance(n,ast.FunctionDef)}
a,b=functions(pa),functions(pb)
assert set(a)==set(b) and all(a[n]==b[n]for n in a if n!='main')
def constants(p):
 out={}
 for n in p.body:
  if isinstance(n,ast.Assign):
   for t in n.targets:
    if isinstance(t,ast.Name):out[t.id]=ast.dump(n.value,include_attributes=False)
 return out
a,b=constants(pa),constants(pb)
assert set(a)==set(b) and {k for k in a if a[k]!=b[k]}=={'NATIVE','NATIVE_SHA'}
binary=Path('/usr/bin/blender');assert binary.is_file()and not binary.is_symlink()and sha(binary)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
with binary.open('rb')as f:assert f.read(4)==b'\x7fELF'
# Import outer without __main__, verify every source pin and exact actual
# old/new geometry proof. This invokes only its read-only static check().
spec=importlib.util.spec_from_file_location('outer_pure_source_audit',outer);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);base=m.check()
r=dict(kind='new Dec28 installed-runtime cold Cam guard independent ordinary source audit; no native launch or native compatibility proven',
 old_supervisor_sha256=sha(old),new_supervisor_sha256=sha(new),outer_guard_sha256=sha(outer),installed_runtime_sha256=sha(binary),installed_runtime_bytes=binary.stat().st_size,
 original_historical_runtime_not_recovered=True,unchanged_function_names=sorted(k for k in functions(pa)if k!='main'),changed_assignment_names=['NATIVE','NATIVE_SHA'],
 old_unrelated_cli_removed=True,all_original_resource_and_security_implementations_AST_identical=True,
 original_limits={'cpu_count':2,'AS_bytes':6*1024**3,'file_bytes':96*1024**2,'process_RSS_KiB':2800*1024,'host_launch_KiB':6*1024**2,'host_watchdog_KiB':4608*1024,'author_wall_s':240,'reopen_wall_s':150,'raw_log_bytes':8*1024**2,'blocked_network_syscalls':21,'socket_EPERM_proofs':3,'nonblocking_shared_native_lock':True},
 all_outer_candidate_and_engine_source_pins_verified=True,baseline_author_raw_sha256=base['actual_raw_wood_sha256'],expected_new_raw_sha256=m.RAW,expected_new_faces_sha256=m.FACES,absolute_prior_camera=base['actual_f115_artist_portrait_fit'],native_execution=False)
q=D/'floral-dec28-cold-native-guard-source-audit.json';assert not q.exists()
q.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(q),q.stat().st_size)
