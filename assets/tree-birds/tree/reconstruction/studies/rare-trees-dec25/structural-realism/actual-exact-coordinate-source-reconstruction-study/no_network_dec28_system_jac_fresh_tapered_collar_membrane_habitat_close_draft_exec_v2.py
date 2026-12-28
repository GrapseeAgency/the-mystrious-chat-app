"""Distinct installed-system f15 undenoised early-specimen draft. Same
kernel no-network/resource policy, no arbitrary native invocation."""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'render_dec28_system_jac_fresh_tapered_collar_membrane_habitat_close_undenoised_draft_v2.py'
M=D/'DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
O=D/'dec28-jac-fresh-tapered-collar-membrane-habitat-native-v2'
I=D/'dec28-jac-fresh-tapered-collar-membrane-native-source-input-v1'
OUT=D/'dec28-jac-fresh-tapered-collar-membrane-habitat-close-undenoised-draft-v2'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5 and sys.argv[4]=='ROOT_COORDINATED_DEC28_JAC_FRESH_TAPERED_COLLAR_MEMBRANE_HABITAT_CLOSE_UNDENOISED_DRAFT_V2_ONLY'
ms,ass,ss,permit=sys.argv[1:];assert all(len(x)==64 and all(c in '0123456789abcdef'for c in x)for x in (ms,ass,ss));assert OUT.is_dir()and not OUT.is_symlink()and not any(OUT.iterdir())
program=Path('/usr/bin/blender');assert not program.is_symlink()and sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']).resolve(strict=True);assert str(p)==r['resolved']and p.is_file()and p.stat().st_size==r['bytes']and sha(p)==r['sha256']
master=O/'Jacaranda-Fresh-Tapered-Collar-Membrane-Habitat-v2.blend'
assert sha(I/'fresh-jac-tapered-collar-membrane-native-source-input-receipt.json')=='975181ece8190aacbdc2f067faa3afdd8778e312f6b9ab55465f49d689fa28b9'
assert sha(D/'native_dec28_jac_fresh_tapered_collar_membrane_habitat_author_stock_v2.py')=='63f5607006d491770f1a505838578fc31ede87fbc78cd1975973b550ae71d6f7'
for p,h in ((P,'2a86934cc47f06aef18081c767cf312d1d9e4447a0a774e5beee2e1c520feb59'),(master,ms),(O/'fresh-native-author-receipt.json',ass),(O/'fresh-native-stock-receipt.json',ss),(I/'fresh-jac-tapered-collar-membrane-native-source-input.npz','df8b4cb9511d5fd0ac5c7601dc119234b0ad26c59e75ae0c5061050d30aebe8b')):
 assert p.is_file()and not p.is_symlink()and sha(p)==h
libname=ctypes.util.find_library('seccomp')
if not libname:raise SystemExit('libseccomp missing: refuse current mathutils probe')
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
 if n>=0 and sec.seccomp_rule_add(ctx,0x00050000|errno.EPERM,n,0):raise SystemExit(f'Failed to block {name}; refusing system probe')
if sec.seccomp_load(ctx):raise SystemExit('Failed to load seccomp: refuse system probe')
sec.seccomp_release(ctx)
# Same old guard hard resource limits; no increased time/memory/file caps.
resource.setrlimit(resource.RLIMIT_AS,(7*1024**3,7*1024**3))
resource.setrlimit(resource.RLIMIT_CPU,(280,300))
resource.setrlimit(resource.RLIMIT_FSIZE,(512*1024**2,512*1024**2))
resource.setrlimit(resource.RLIMIT_NOFILE,(512,512))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.closerange(3,512)
args=[str(program),'--background','--disable-autoexec','--threads','1',str(master),'--python-exit-code','17','--python',str(P),'--',str(OUT),ms,ass,ss,permit]
env={k:v for k,v in os.environ.items()if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}}
env['PYTHONDONTWRITEBYTECODE']='1';os.execve(str(program),args,env)
