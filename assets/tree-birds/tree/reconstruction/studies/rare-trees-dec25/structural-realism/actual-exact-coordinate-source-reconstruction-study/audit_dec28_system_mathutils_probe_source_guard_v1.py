"""Static comparison of distinct probe's security controls to historical guard.
Never imports/executes either sandbox launcher or native application.
"""
from pathlib import Path
import ast,json,sys,hashlib
D=Path(__file__).resolve().parent;B=D.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ast_calls(t,name):
 return [ast.dump(x,include_attributes=False)for x in ast.walk(t)if isinstance(x,ast.Call)and ast.unparse(x.func)==name]
def socket_roster(t):
 for n in ast.walk(t):
  if isinstance(n,ast.For)and isinstance(n.iter,ast.Tuple):
   z=ast.literal_eval(n.iter)
   if 'socket' in z:return z
 raise AssertionError('missing network deny set')
def main(out):
 assert not out.exists()
 old=B/'no_network_official_blender_432_exec.py';new=D/'no_network_dec28_system_mathutils_probe_exec_v1.py'
 assert sha(old)=='63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd'
 assert sha(new)=='47f8114d9314f1d91ff8df983b89d4637abde2425433ee87e1749d5a117cd6c9'
 A,T=ast.parse(old.read_bytes()),ast.parse(new.read_bytes())
 aa,bb=socket_roster(A),socket_roster(T);assert aa==bb
 # Exact past filter denial semantics, no privilege escalation, same resource limits.
 checks={}
 for fun in ('resource.setrlimit','os.closerange','libc.prctl','sec.seccomp_init','sec.seccomp_rule_add','sec.seccomp_load','sec.seccomp_release'):
  x,y=ast_calls(A,fun),ast_calls(T,fun)
  # Numerical syscall variable name differs (n in both scripts); AST equality.
  assert x==y and x,(fun,x,y);checks[fun]=True
 oldsh=D/'run_stock_mathutils_coordinate_probe_guarded_v1.sh'
 newsh=D/'run_dec28_system_mathutils_coordinate_probe_guarded_v1.sh'
 assert sha(oldsh)=='02f1dc7a0ef331f4db10a79f4a4b4e934cbc62cc6fd50e8dbd9b0d311c359e00'
 assert sha(newsh)=='9650e238c9a9900ebf1f47e5e51946dbdaebb0b7e978511060630ccf496812f7'
 for q in (oldsh,newsh):
  s=q.read_text();assert 'timeout --kill-after=6s 90s' in s and 'flock -n -x 9' in s and '/tmp/anuxeve-native.lock' in s and 'umask 077' in s
 assert '6815744' in newsh.read_text()
 for flag in ('--background','--factory-startup','--disable-autoexec','--threads','--python-exit-code'):
  assert flag in oldsh.read_text()and flag in new.read_text()
 # Candidate historical exact receipt correspondence is required, not old
 # missing runtime log emulation. No operational execution.
 f=D/'verify_dec28_system_mathutils_probe_compatibility_v1.py'
 assert "a['raw_original_coordinate_axis_results']==b['raw_original_coordinate_axis_results']"in f.read_text()
 z=dict(scope='Static source security-parity proof for new installed-Blender mathutils probe only. No native execution, no network activity, no coordinates or new numeric result.',old_portable_runtime_guard_sha256=sha(old),current_distinct_runtime_guard_sha256=sha(new),old_probe_shell_sha256=sha(oldsh),new_probe_shell_sha256=sha(newsh),same_deny_syscalls=list(aa),actual_same_AST_security_resource_calls=checks,unchanged_wall_timeout_s=90,unchanged_single_shared_nonblocking_native_lock=True,additional_min_host_available_kib=6815744,actual_native_probe_performed=False)
 out.write_text(json.dumps(z,indent=2)+'\n');print(sha(out),out.stat().st_size)
if __name__=='__main__':main(Path(sys.argv[1]))
