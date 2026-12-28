"""Distinct installed-system native author/reopen only for bounded fresh Jac early
source specimen. Historical portable and numerical probe guards unchanged."""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'native_dec28_jac_f15_curved_grounded_habitat_author_stock_v1.py'
M=D/'DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
I=D/'dec28-jac-f15-curved-native-source-input-v1'
O=D/'dec28-jac-f15-curved-grounded-habitat-native-v1'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5 and sys.argv[1] in ('author','stock')
mode,ms,rs,permit=sys.argv[1:];assert permit=='ROOT_COORDINATED_DEC28_JAC_F15_CURVED_GROUNDED_HABITAT_V1_'+mode.upper()+'_ONLY'
assert len(ms)==len(rs)==64 and all(c in '0123456789abcdef'for c in ms+rs)
assert O.is_dir()and not O.is_symlink()
assert sha(P)=='a53be2b34d4db88af47a568df0265d1353e5f5ec87bd6e1f158f4c9c5b56ba14'
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1'
assert sha(I/'fresh-jac-f15-native-source-input-receipt.json')=='8322e373d37ebe2cc1e0b930964cf4ef3a97b926517cd761d0eeb7e5c5eab42b'
assert sha(I/'fresh-jac-f15-native-source-input.npz')=='52971a23a891ed9821493811986b95a8bcf427acc51e5b6c3fce213b81ba4127'
H=D/'dec28-jac-f15-grounded-soil-aggregate-source-v3'
assert sha(H/'fresh-jac-f15-grounded-soil-aggregates-source.npz')=='b9c2a2a2c50e4fcbe73e95a16a310a5542e67620ce0b0889eeaf467c6d0085e8'
assert sha(H/'fresh-jac-f15-grounded-soil-aggregates-source-receipt.json')=='abff7d8d1177942a52502213f632c40039d065156af18668193d8524f69b7675'
program=Path('/usr/bin/blender');assert not program.is_symlink()and sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']).resolve(strict=True);assert str(p)==r['resolved'] and p.is_file() and p.stat().st_size==r['bytes']and sha(p)==r['sha256']
master=O/'Jacaranda-Fresh-Curved-Grounded-Habitat-f15-v1.blend';ar=O/'fresh-native-author-receipt.json'
if mode=='author':assert ms==rs=='0'*64 and not any(O.iterdir())
else:assert master.is_file()and not master.is_symlink()and sha(master)==ms and ar.is_file()and sha(ar)==rs and not (O/'fresh-native-stock-receipt.json').exists()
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
args=[str(program),'--background','--disable-autoexec','--threads','1']
if mode=='author':args+=['--factory-startup']
else:args+=[str(master)]
args+=['--python-exit-code','17','--python',str(P),'--',mode,str(O),ms,rs,permit]
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}}
env['PYTHONDONTWRITEBYTECODE']='1';os.execve(str(program),args,env)
