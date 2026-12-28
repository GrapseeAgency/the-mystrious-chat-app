"""Root-only pure numeric original archive correction/owner reconstruction.
No Blender, scene, image or audio; exact original source algorithms; strict
current cold compatibility gates and identical no-network/resource controls.
"""
import ctypes,ctypes.util,hashlib,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
PY=Path('/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12')
CHECK=D/'verify_dec28_numeric_archive_chain_v1.py'
BASE=D/'reconstruct_archived_prior_wood_key_coordinates_v1.py'
CORR=D/'reconstruct_corrected_ring_archive_bounded_resume_v2.py'
OWNER=D/'reconstruct_archived_owner_curves_from_exact_ring_archive_v1.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==4 and sys.argv[1] in ('corrected','owner')and sys.argv[2] in ('jac','silk')
stage,sp,h=sys.argv[1:];assert len(h)==64 and all(x in '0123456789abcdef'for x in h)
assert PY.is_file()and not PY.is_symlink()and sha(PY)=='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
for p,pin in ((CHECK,'ffc3f989ec60b640f614c63dcff5ebc26635c22846af0806d4359eb381ae773d'),(BASE,'0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635'),(CORR,'9d24c3256a41e03ef1915d221c85fdd4e60c93ff190e5db900c312c6afa88bd5'),(OWNER,'b097e7627136a7cb9fe1174c113a34df57fd84fa9ac5ee28788e53f0e9e96b39')):
 assert sha(p)==pin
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
sys.path.insert(0,str(D))
from verify_dec28_numeric_archive_chain_v1 import raw_gate,corrected_gate
if stage=='corrected':
 p,r=raw_gate(sp,h);out=D/f'dec28-system-corrected-ring-source-{sp}-v1'
 assert out.is_dir()and not out.is_symlink()and not (out/'corrected-coordinate-reconstruction-candidate.npz').exists()
 args=[str(PY),'-B',str(CORR),sp,str(p),str(r),str(out),'125']
else:
 p,_=corrected_gate(sp,h);out=D/f'dec28-system-owner-curve-source-{sp}-v1'
 assert out.is_dir()and not out.is_symlink()and not any(out.iterdir())
 args=[str(PY),'-B',str(OWNER),sp,str(p),str(out)]
os.closerange(3,512)
env={k:v for k,v in os.environ.items()if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','XDG_CACHE_HOME'}}
env['PYTHONDONTWRITEBYTECODE']='1';env['PYTHONNOUSERSITE']='1'
os.execve(str(PY),args,env)
