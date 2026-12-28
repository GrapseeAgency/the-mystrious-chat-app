"""Distinct installed-system native author/reopen only for bounded Silk early
source specimen. Historical portable and numerical probe guards unchanged."""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'native_dec28_silk_fresh_mature_habitat_whole_author_stock_v1.py'
M=D/'DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
I=D/'dec28-silk-fresh-mature-graded-habitat-v4'
O=D/'dec28-silk-fresh-mature-habitat-whole-native-v1'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5 and sys.argv[1] in ('author','stock')
mode,ms,rs,permit=sys.argv[1:];assert permit=='ROOT_COORDINATED_DEC28_SILK_FRESH_MATURE_HABITAT_WHOLE_V1_'+mode.upper()+'_ONLY'
assert len(ms)==len(rs)==64 and all(c in '0123456789abcdef'for c in ms+rs)
assert O.is_dir()and not O.is_symlink()
assert sha(P)=='80fd2762cafc0d9dbb71ed9d94e117e57796761717357937b6481de63182f1f6'
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1'
assert sha(I/'fresh-silk-mature-graded-habitat-receipt.json')=='976614db647d2b040871c18be106b06876fc06736985edcbe0eccf28fac29f82'
assert sha(I/'fresh-silk-mature-graded-habitat.npz')=='c8b7609a42df5374c657c1c4232f976966d6233e5b0f5a9f01e9e6979ca02c3a'
prior=D/'dec28-silk-early-green-one-pair-native-v1'
for pp,hh in ((prior/'Persian-Silk-Early-Green-One-Pair-v1.blend','c8f119040a8399f93a3ec203f52ab83f1bb018cead594060e25e87915b1aae2f'),(prior/'early-source-specimen-author-receipt.json','652702e895ef565eddd01fab50291374cf377ec552d6362241785a638d3f29d2'),(prior/'early-source-specimen-stock-receipt.json','30c0cd3d04f7910b82a8a49c76605c3a64a7c9aa697edfe9798d4c8ea18e178d')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
prior2=D/'dec28-silk-f22-apex-five-juvenile-native-v1'
for pp,hh in ((prior2/'Persian-Silk-f22-Apex-Five-Juvenile-v1.blend','bea5bae6c31aecf913bb10a39cd15517eeb4f814cbc3c9713145c3defcd7235e'),(prior2/'fresh-native-author-receipt.json','204c572a7fed94545f7ec90f60a6f0ade0d0ab3f2ad729f2f60b17b8da22eb7b'),(prior2/'fresh-native-stock-receipt.json','a4b355b3841dfeb9ea531fbc12d0b07fee8a6e3f6ff3754fa2af6e042e2eb60b')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
program=Path('/usr/bin/blender');assert not program.is_symlink()and sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']).resolve(strict=True);assert str(p)==r['resolved'] and p.is_file() and p.stat().st_size==r['bytes']and sha(p)==r['sha256']
master=O/'Persian-Silk-Fresh-Mature-Habitat-Whole-v1.blend';ar=O/'fresh-native-author-receipt.json'
if mode=='author':assert ms==rs=='0'*64 and not any(O.iterdir())
else:assert master.is_file()and not master.is_symlink()and sha(master)==ms and ar.is_file()and sha(ar)==rs and not (O/'fresh-native-stock-receipt.json').exists()
base=D/'dec28-silk-fresh-mature-leafy-whole-diagnostic-native-v1';base_master=base/'Persian-Silk-Fresh-Mature-Leafy-Whole-Diagnostic-v1.blend'
for pp,hh in ((base_master,'7897b1c0008fb378da84233b3815766255df66486fd7f4f40b89e1ee374895a4'),(base/'fresh-native-author-receipt.json','c568f62de16d8b1ba7e121346f0a897b4c7a1bb9dbd81a9d9f8182592ac0284c'),(base/'fresh-native-stock-receipt.json','ec1aa24c823151dc85154fb62e0a75c23ad401d2a3e876f841b79e5ffa294add')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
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
if mode=='author':args+=[str(base_master)]
else:args+=[str(master)]
args+=['--python-exit-code','17','--python',str(P),'--',mode,str(O),ms,rs,permit]
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}}
env['PYTHONDONTWRITEBYTECODE']='1';os.execve(str(program),args,env)
