"""Bounded actual whole mature draft, unchanged native security/resource guard."""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'render_dec28_system_silk_fresh_mature_leafy_whole_undenoised_draft_v1.py'
M=D/'DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
O=D/'dec28-silk-fresh-mature-leafy-whole-diagnostic-native-v1'
I=D/'dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3'
OUT=D/'dec28-silk-fresh-mature-leafy-whole-undenoised-draft-v1'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5 and sys.argv[4]=='ROOT_COORDINATED_DEC28_SILK_FRESH_MATURE_LEAFY_WHOLE_UNDENOISED_DRAFT_V1_ONLY'
ms,ass,ss,permit=sys.argv[1:];assert all(len(x)==64 and all(c in '0123456789abcdef'for c in x)for x in (ms,ass,ss));assert OUT.is_dir()and not OUT.is_symlink()and not any(OUT.iterdir())
program=Path('/usr/bin/blender');assert not program.is_symlink()and sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']).resolve(strict=True);assert str(p)==r['resolved']and p.is_file()and p.stat().st_size==r['bytes']and sha(p)==r['sha256']
master=O/'Persian-Silk-Fresh-Mature-Leafy-Whole-Diagnostic-v1.blend'
assert (ms,ass,ss)==('7897b1c0008fb378da84233b3815766255df66486fd7f4f40b89e1ee374895a4','c568f62de16d8b1ba7e121346f0a897b4c7a1bb9dbd81a9d9f8182592ac0284c','ec1aa24c823151dc85154fb62e0a75c23ad401d2a3e876f841b79e5ffa294add')
for p,h in ((P,'264a612edc0cef32af95f9760e72feb6a9ec72f8f818c6e9dd5e5b85fd8fb37b'),(master,ms),(O/'fresh-native-author-receipt.json',ass),(O/'fresh-native-stock-receipt.json',ss),(I/'fresh-silk-complete-adult-seasonal-source-assembly.npz','2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32')):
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
