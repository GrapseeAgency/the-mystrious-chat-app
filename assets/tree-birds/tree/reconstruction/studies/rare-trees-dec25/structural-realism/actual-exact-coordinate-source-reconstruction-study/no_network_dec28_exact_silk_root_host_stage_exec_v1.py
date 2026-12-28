"""Root-coordinated original Silk numeric source generation only. No Blender."""
import ctypes,ctypes.util,hashlib,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
PY=Path('/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==2 and sys.argv[1]in ('0','1','2','3')
stage=int(sys.argv[1])
assert PY.is_file()and not PY.is_symlink()and sha(PY)=='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
assert sha(D/'verify_dec28_exact_silk_root_host_stage_v1.py')=='634ca147cca319a124dee37fab8afc3d8eded14c71b29d2d6dad735996d85e84'
assert sha(D/'prepare_dec28_silk_exact_root_host_chain_v1.py')=='d40bc5662eef7d53f1f61d9ac021a4d65c768c903b619bbf6173e86e80582ce4'
libname=ctypes.util.find_library('seccomp')
if not libname:raise SystemExit('libseccomp missing: refuse pure archive calculation')
libc=ctypes.CDLL(None,use_errno=True)
if libc.prctl(38,1,0,0,0):raise SystemExit(f'PR_SET_NO_NEW_PRIVS failed: {ctypes.get_errno()}')
sec=ctypes.CDLL(libname,use_errno=True)
sec.seccomp_init.argtypes=(ctypes.c_uint32,)
sec.seccomp_init.restype=ctypes.c_void_p
sec.seccomp_syscall_resolve_name.argtypes=(ctypes.c_char_p,)
sec.seccomp_syscall_resolve_name.restype=ctypes.c_int
sec.seccomp_rule_add.argtypes=(ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint)
sec.seccomp_load.argtypes=(ctypes.c_void_p,)
sec.seccomp_release.argtypes=(ctypes.c_void_p,)
ctx=sec.seccomp_init(0x7fff0000)
if not ctx:raise SystemExit('Could not allocate seccomp filter')
for name in ('socket','socketpair','socketcall','connect','bind','listen','accept','accept4','recvfrom','recvmsg','recvmmsg','sendto','sendmsg','sendmmsg','io_uring_setup','io_uring_enter','io_uring_register','ptrace','bpf'):
 n=sec.seccomp_syscall_resolve_name(name.encode('ascii'))
 if n>=0 and sec.seccomp_rule_add(ctx,0x00050000|errno.EPERM,n,0):raise SystemExit(f'Failed to block {name}; refusing pure archive calculation')
if sec.seccomp_load(ctx):raise SystemExit('Failed to load seccomp: refuse pure archive calculation')
sec.seccomp_release(ctx)
resource.setrlimit(resource.RLIMIT_AS,(7*1024**3,7*1024**3))
resource.setrlimit(resource.RLIMIT_CPU,(280,300))
resource.setrlimit(resource.RLIMIT_FSIZE,(512*1024**2,512*1024**2))
resource.setrlimit(resource.RLIMIT_NOFILE,(512,512))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
# Independent source runtime identity; current standalone NumPy differs from
# embedded mathutils runtime, therefore every archived numerical hash still gates.
import numpy
import numpy._core._multiarray_umath as multi
assert numpy.__version__=='2.3.5'
assert sha(Path(numpy.__file__).resolve())=='93924ac4b793328947dfd9eb9355e54eccdfd26a92c8dd52188aed2e52c7eb38'
assert sha(Path(multi.__file__).resolve())=='ba96467ae494babaf7c3458b09cc03c4200c2e10010860d80e452ffb8b01c8cd'
import scipy
import scipy.spatial._ckdtree as ck
assert scipy.__version__=='1.17.0'
assert sha(Path(scipy.__file__).resolve())=='335bc6e0a9909dc7534f9569a3685a92dc8001cb8c63a6da4c239849ff02d4d0'
assert sha(Path(ck.__file__).resolve())=='9085f268ba605a3c0b7b782b98206ac34b6eadffa8f07e298d3441a1ba2c85c3'
from verify_dec28_exact_silk_root_host_stage_v1 import gate
script,*_=gate(stage)
out=D/f'dec28-exact-silk-root-host-stage-{stage}-v1'
assert not out.exists()
args=[str(PY),'-B',str(D/script),str(D.parent.parent),str(out)]
os.closerange(3,512)
env={k:v for k,v in os.environ.items()if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','XDG_CACHE_HOME'}}
env['PYTHONDONTWRITEBYTECODE']='1';env['PYTHONNOUSERSITE']='1'
os.execve(str(PY),args,env)
