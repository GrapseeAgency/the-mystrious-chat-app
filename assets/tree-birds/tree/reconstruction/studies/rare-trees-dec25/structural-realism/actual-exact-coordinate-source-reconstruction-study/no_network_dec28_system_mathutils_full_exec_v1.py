"""New distinct installed-system full original coordinate reconstruction, NOT an alternate invocation
of the historical portable runtime guard. Same kernel no-network syscall set,
resource bounds, closed file descriptors, and minimal environment, only exact
one-species original raw coordinate driver after exact recorded 18-axis probe. No native scene/save/render.
"""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
M=D/'DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
P=D/'dec28_cold_mathutils_full_driver_v1.py'
Q=D/'preflight_dec28_system_mathutils_full_after_probe_v1.py'
PROBE=D/'dec28_cold_mathutils_probe_driver_v1.py'
OLD=D/'reconstruct_archived_prior_wood_key_coordinates_v1.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5 and sys.argv[1] in ('jac','silk')
sp=sys.argv[1];out=Path(sys.argv[2]);state=Path(sys.argv[3]);compat=sys.argv[4]
assert len(compat)==64 and all(x in '0123456789abcdef' for x in compat)
assert out==D/f'dec28-system-mathutils-coordinate-full-{sp}-v1'
assert state==D/(out.name+'-state')
assert out.is_dir() and not out.is_symlink() and not any(out.iterdir())
assert state.is_dir() and not state.is_symlink()
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1'
assert sha(P)=='1d9aebf10ef852acc5b786b0e2c3baa13419c16012a082225a3fd700ed6ff4a4'
assert sha(Q)=='cd1fbf741a4886ce1a432d1831fb00a8a2452fed06716f39ab73486f45ad7ca2'
assert sha(PROBE)=='378cdd1d013bbd45d7989dc6acf62e3c9d9eefe0587060c4488fbc648ecf5ece'
assert sha(OLD)=='0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635'
program=Path('/usr/bin/blender')
assert program.is_file() and not program.is_symlink()
assert sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
rows=json.loads(M.read_bytes())['current_system_runtime']
for r in rows:
 p=Path(r['path']);resolved=p.resolve(strict=True)
 assert str(resolved)==r['resolved'] and resolved.is_file() and resolved.stat().st_size==r['bytes']
 assert sha(resolved)==r['sha256']
libname=ctypes.util.find_library('seccomp')
if not libname:raise SystemExit('libseccomp missing: refuse current full mathutils source run')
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
 if n>=0 and sec.seccomp_rule_add(ctx,0x00050000|errno.EPERM,n,0):raise SystemExit(f'Failed to block {name}; refusing system source run')
if sec.seccomp_load(ctx):raise SystemExit('Failed to load seccomp: refuse system source run')
sec.seccomp_release(ctx)
# Same old guard hard resource limits; no increased time/memory/file caps.
resource.setrlimit(resource.RLIMIT_AS,(7*1024**3,7*1024**3))
resource.setrlimit(resource.RLIMIT_CPU,(280,300))
resource.setrlimit(resource.RLIMIT_FSIZE,(512*1024**2,512*1024**2))
resource.setrlimit(resource.RLIMIT_NOFILE,(512,512))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.closerange(3,512)
args=[str(program),'--background','--factory-startup','--disable-autoexec','--threads','1','--python-exit-code','17','--python',str(P),'--',sp,str(out),str(state),compat]
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}}
env['PYTHONDONTWRITEBYTECODE']='1'
os.execve(str(program),args,env)
