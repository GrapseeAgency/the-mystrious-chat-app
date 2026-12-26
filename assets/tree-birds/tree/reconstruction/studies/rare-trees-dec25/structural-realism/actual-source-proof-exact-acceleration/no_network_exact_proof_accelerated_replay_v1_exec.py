"""One root-approved pure original receipt equivalence replay. No native Blender,
no network/ptrace, exact existing source, plans and accelerator, unchanged pure limits.
"""
from pathlib import Path
import ctypes,errno,hashlib,os,resource,sys
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()

assert len(sys.argv)==7
script=Path(sys.argv[1]);base=Path(sys.argv[2]);variant,slug=sys.argv[3:5];start,end=map(int,sys.argv[5:7])
assert variant in ('upper','root')and slug in ('jac','silk')
assert script.name=='execute_original_proof_exact_accelerated_v1.py'and sha(script)=='89c833e02c39efa3764818f2d5919712041d91179a94fff731bf68d9c7db22ac'
assert script.parent.parent.parent.resolve()==base.resolve()
folder=script.parent
assert sha(folder/'exact_source_proof_acceleration_v1.py')=='605fa3a96c219adc1ce983877b62ac6f8c652a13690befd65dad9484a2b56e77'
root=base/'structural-realism'
if variant=='upper':
 assert (start,end)in ((339,401),(402,464),(465,527),(528,590),(591,653),(654,716),(717,779),(780,840))
 assert sha(root/'native-upper-cambium-source-study/plan_verify_actual_upper_cambium_stagger_v5.py')=='58ca2ce99c75fec7b8d6202f029f73c0f61e5b8442cb8d657176f5e249e1c5c6'
else:
 assert (start,end)in ((221,283),(284,346),(347,409),(410,472),(473,535),(536,598),(599,661),(662,724),(725,787),(788,840))
 assert sha(root/'native-root-safe-trunk-cap-study/plan_verify_actual_root_crest_relief_v2.py')=='f81e35943e8b5ea48c8a3f4dd848ceede235324040425160db70deef3d467fde'
RUNTIME=Path('/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12')
assert sha(RUNTIME)=='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
libc=ctypes.CDLL(None,use_errno=True);sec=ctypes.CDLL('libseccomp.so.2')
if libc.prctl(38,1,0,0,0):raise SystemExit('PR_SET_NO_NEW_PRIVS failed: refuse')
sec.seccomp_init.argtypes=(ctypes.c_uint32,);sec.seccomp_init.restype=ctypes.c_void_p
sec.seccomp_syscall_resolve_name.argtypes=(ctypes.c_char_p,);sec.seccomp_syscall_resolve_name.restype=ctypes.c_int
sec.seccomp_rule_add.argtypes=(ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint)
sec.seccomp_load.argtypes=(ctypes.c_void_p,);sec.seccomp_release.argtypes=(ctypes.c_void_p,)
ctx=sec.seccomp_init(0x7fff0000)
if not ctx:raise SystemExit('Cannot initialize kernel offline filter')
for n in ('socket','socketpair','socketcall','connect','bind','listen','accept','accept4','recvfrom','recvmsg','recvmmsg','sendto','sendmsg','sendmmsg','io_uring_setup','io_uring_enter','io_uring_register','ptrace','bpf'):
 n0=sec.seccomp_syscall_resolve_name(n.encode('ascii'))
 if n0>=0 and sec.seccomp_rule_add(ctx,0x00050000|errno.EPERM,n0,0):raise SystemExit('Offline kernel filter rule failed')
if sec.seccomp_load(ctx):raise SystemExit('Offline kernel filter load failed')
sec.seccomp_release(ctx)
aff=os.sched_getaffinity(0);assert aff;os.sched_setaffinity(0,{min(aff)})
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3));resource.setrlimit(resource.RLIMIT_CPU,(480,510));resource.setrlimit(resource.RLIMIT_FSIZE,(256*1024**2,256*1024**2));resource.setrlimit(resource.RLIMIT_NOFILE,(128,128));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.closerange(3,128)
env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8','HOME':str(folder),'TMPDIR':str(folder),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONNOUSERSITE':'1'}
os.execve(str(RUNTIME),[str(RUNTIME),'-B',str(script),str(base),variant,slug,str(start),str(end)],env)
