"""Network-denied one-core exact pure post-author V3.3 source verification.
Only actual finalized efficient native master/author SHA. No native process,
no save or new opaque file, output JSON on stdout only.
"""
from pathlib import Path
import ctypes,errno,hashlib,json,os,resource,sys
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5
script=Path(sys.argv[1]);base=Path(sys.argv[2]);M,A=sys.argv[3:5]
assert all(len(h)==64 and all(c in '0123456789abcdef'for c in h)for h in(M,A))
runtime=Path('/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12')
assert sha(runtime)=='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
assert script.parent.resolve()==Path(__file__).resolve().parent and script.name=='verify_jac_v33_efficient_pure_native_trajectory_paths_v2.py'
assert sha(script)=='7d4b1b92d2706c8f18de639711982346881d353e8fa582d46468e23d9c563a7d'
assert script.parent.resolve()==(base/'structural-realism/jacaranda-v33-gradual-leaf-decline').resolve()
master=base/'cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-author-attempt2/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.blend'
author=master.with_suffix('.author.json');assert sha(master)==M and sha(author)==A
assert master.stat().st_size<=512*1024**2
with master.open('rb')as f:assert f.read(4)==bytes.fromhex('28b52ffd')
a=json.loads(author.read_text());r=a['gradual_dry_leaf_decline_revision'];q=r['native_curve_write_efficiency_proof']
assert a['sha256']==M and a['nbytes']==master.stat().st_size and a['species']=='Jacaranda cuspidifolia Mart.'and 'Provisional'in a['status']
assert r['actual_owner_aware_forecast_counts_and_dates_reproduced_from_native_written_knots']
assert r['exact_actual_v32_leaf_wood_stock_sha256']=='cd0df2c940ade0633dda5f7792d4edbf5a86349a95d0d5da6f776f63ec388cc6'
assert r['exact_actual_v32_crop_stock_sha256']=='4a86fb0b1866e85d19eea55b2ccbb54216043e4c3a64a253a2ce03327387144e'
assert q['fcurves_retained_and_updated_in_place']==46834 and q['separate_fresh_native_compressed_save_under_original_512MiB_file_cap']
libc=ctypes.CDLL(None,use_errno=True);sec=ctypes.CDLL('libseccomp.so.2')
if libc.prctl(38,1,0,0,0):raise SystemExit('PR_SET_NO_NEW_PRIVS failed')
sec.seccomp_init.argtypes=(ctypes.c_uint32,);sec.seccomp_init.restype=ctypes.c_void_p
sec.seccomp_syscall_resolve_name.argtypes=(ctypes.c_char_p,);sec.seccomp_syscall_resolve_name.restype=ctypes.c_int
sec.seccomp_rule_add.argtypes=(ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint);sec.seccomp_load.argtypes=(ctypes.c_void_p,);sec.seccomp_release.argtypes=(ctypes.c_void_p,)
ctx=sec.seccomp_init(0x7fff0000)
if not ctx:raise SystemExit('Offline kernel filter initialization failed')
for n in ('socket','socketpair','socketcall','connect','bind','listen','accept','accept4','recvfrom','recvmsg','sendto','sendmsg','recvmmsg','io_uring_setup','io_uring_enter','io_uring_register','ptrace','bpf'):
 nr=sec.seccomp_syscall_resolve_name(n.encode('ascii'))
 if nr>=0 and sec.seccomp_rule_add(ctx,0x00050000|errno.EPERM,nr,0):raise SystemExit('Offline kernel filter rule failed')
if sec.seccomp_load(ctx):raise SystemExit('Offline kernel filter load failed')
sec.seccomp_release(ctx)
aff=os.sched_getaffinity(0);assert aff;os.sched_setaffinity(0,{min(aff)})
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
resource.setrlimit(resource.RLIMIT_CPU,(130,145))
resource.setrlimit(resource.RLIMIT_FSIZE,(256*1024**2,256*1024**2))
resource.setrlimit(resource.RLIMIT_NOFILE,(128,128))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.closerange(3,128)
env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8','HOME':str(script.parent),'TMPDIR':str(script.parent),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONNOUSERSITE':'1'}
os.execve(str(runtime),[str(runtime),'-B',str(script),str(base),M,A],env)
