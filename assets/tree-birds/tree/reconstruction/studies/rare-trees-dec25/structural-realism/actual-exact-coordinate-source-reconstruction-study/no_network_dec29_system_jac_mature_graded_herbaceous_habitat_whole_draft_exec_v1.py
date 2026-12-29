"""Bounded actual whole mature draft, unchanged native security/resource guard."""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'render_dec29_system_jac_mature_graded_herbaceous_habitat_whole_undenoised_draft_v1.py'
M=D/'DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
O=D/'dec29-jac-mature-graded-herbaceous-habitat-native-v1'
I=D/'dec29-jac-fresh-mature-whole-specimen-source-v1'
OUT=D/'dec29-jac-mature-graded-herbaceous-habitat-whole-undenoised-draft-v1'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5 and sys.argv[4]=='ROOT_COORDINATED_DEC29_JAC_MATURE_GRADED_HERBACEOUS_HABITAT_WHOLE_UNDENOISED_DRAFT_V1_ONLY'
ms,ass,ss,permit=sys.argv[1:];assert all(len(x)==64 and all(c in '0123456789abcdef'for c in x)for x in (ms,ass,ss));assert OUT.is_dir()and not OUT.is_symlink()and not any(OUT.iterdir())
program=Path('/usr/bin/blender');assert not program.is_symlink()and sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']).resolve(strict=True);assert str(p)==r['resolved']and p.is_file()and p.stat().st_size==r['bytes']and sha(p)==r['sha256']
master=O/'Provisional-Jac-Mature-Graded-Herbaceous-Habitat-v1.blend'
assert (ms,ass,ss)==('1ce805d09cd67ba02907285a3bbd450c2d774ed2ec32c39376e48536b2e00a52','d49da5b641194bbfbcb37d3ac8ed4d8b2a9951f71fa57aa30587a14777f0ffcb','64ba0a07a0c3e750710105db5b3273ff94a84de993b42015c6e3f3f809a63330')
for p,h in ((P,'ccf77f451a7af2dd32b66b33ef10da3000fd673e2b683f81f477da8e51ecd71c'),(master,ms),(O/'fresh-native-author-receipt.json',ass),(O/'fresh-native-stock-receipt.json',ss),(I/'fresh-jac-mature-whole-specimen-source.npz','3da08d91419e8973bf87980a9b08714864cf90145d748c8f07fa2ceec39b33f9')):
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
