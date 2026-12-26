"""One root-approved pure shared adult leaf donor source contact proof. No native Blender,
no network/ptrace, exact existing source and literal V3 donor position plan, unchanged pure limits.
"""
from pathlib import Path
import ctypes,errno,hashlib,os,resource,sys
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()

assert len(sys.argv)==4
script=Path(sys.argv[1]);base=Path(sys.argv[2]);slug=sys.argv[3];assert slug in ('jac','silk')
assert script.name=='verify_actual_leaf_pinna_all_donor_internal_contacts_batch_v3.py' and sha(script)=='3d88d30494845797a9812d1ada4abc9bc5895c3e8b41dd1578fea620fb35bb05'
assert script.parent.parent.parent.resolve()==base.resolve();folder=script.parent
assert sha(folder/'actual-native-leaf-pinna-selective-seat-v3-attempt2'/(slug+'-actual-leaf-pinna-seat-candidate.json'))=={'jac':'d85ed5fafe56c34bfa23d1854f4414ec8cd330ca8ef8e7e6e725151ee052c7df','silk':'ff3053915bf8321f041b0faec70c125d88f453cf61fb8f19980b89d86184f0cc'}[slug]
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
os.execve(str(RUNTIME),[str(RUNTIME),'-B',str(script),str(base),slug],env)
