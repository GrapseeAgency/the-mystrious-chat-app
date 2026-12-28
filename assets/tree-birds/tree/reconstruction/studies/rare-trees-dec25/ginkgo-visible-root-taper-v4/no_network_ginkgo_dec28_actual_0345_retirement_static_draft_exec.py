"""Distinct root-authorized actual stock-matched static draft render launcher.
Exact installed-system runtime and same offline kernel syscall restrictions.
Fixed one-camera scope, same author limits, no source scene save or OIDN.
"""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
M=D.parent/'structural-realism/actual-exact-coordinate-source-reconstruction-study/DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
A=D/'render_ginkgo_dec28_actual_0345_retirement_static_draft.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==4 and sys.argv[1] in ('whole',)
camera=sys.argv[1];w=Path(sys.argv[2]);state=Path(sys.argv[3])
assert w.is_dir() and not w.is_symlink()
assert state==w/f'ginkgo-dec28-actual-native-larger-0345-retirement-draft-{camera}' and state.is_dir() and not state.is_symlink()
out=state/'draft.png';receipt=state/'receipt.json';assert not out.exists() and not receipt.exists()
assert sha(A)=='5c19834fa88b7aa1a29e416ffd50950a701280f4d5dd5d54ccd3014158688cc7'
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1'
program=Path('/usr/bin/blender')
assert program.is_file() and not program.is_symlink()
assert sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']);resolved=p.resolve(strict=True)
 assert str(resolved)==r['resolved'] and resolved.is_file() and resolved.stat().st_size==r['bytes'] and sha(resolved)==r['sha256']
a=w/'ginkgo-dec28-actual-native-larger-0345-retirement-explicit-source-import-author';r=w/'ginkgo-dec28-actual-native-larger-0345-retirement-explicit-source-import-reopen'
for p,h in ((a/'actual-autumn-gold-larger-0345.blend','491c43fbc4cf64359802001da9c2e2727f1ad052c526bdb5f17a786dd223f65e'),(a/'receipt.json','b80565551b8bce56b50a7c9328f6f8aeddafb14eb1c3598c7e0f9371b96d6113'),(a/'guard.json','9f0fe1709a825912006afbb36904c21c60769ab0c72fbbde10fa4632ce9ab663'),(r/'receipt.json','e7952796c38810986bfd5ddff483b9fea31c0df9fb279aa96d5be341a390837c'),(r/'guard.json','b70fdbfb23bf8ce6772b187cb3f36a3bfa9e904e22c221842d99b114c5291043')):
 assert p.is_file() and not p.is_symlink() and sha(p)==h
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
# Same tighter Ginkgo author caps; no expansion for render.
resource.setrlimit(resource.RLIMIT_AS,(5*1024**3,5*1024**3))
resource.setrlimit(resource.RLIMIT_CPU,(210,210))
resource.setrlimit(resource.RLIMIT_FSIZE,(80_000_000,80_000_000))
resource.setrlimit(resource.RLIMIT_NOFILE,(512,512))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.closerange(3,512)
args=[str(program),'--background','--factory-startup','--disable-autoexec','--threads','2','--python-exit-code','17','--python',str(A),'--','--workspace',str(w),'--camera',camera,'--out',str(out),'--receipt',str(receipt)]
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}}
env['PYTHONDONTWRITEBYTECODE']='1'
os.execve(str(program),args,env)
