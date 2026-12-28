"""Distinct root-authorized actual stock-matched static draft render launcher.
Exact installed-system runtime and same offline kernel syscall restrictions.
Fixed one-camera scope, same author limits, no source scene save or OIDN.
"""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
M=D.parent/'structural-realism/actual-exact-coordinate-source-reconstruction-study/DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
A=D/'render_ginkgo_dec28_actual_young236_initial_static_draft.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==4 and sys.argv[1] in ('whole','root','collar')
camera=sys.argv[1];w=Path(sys.argv[2]);state=Path(sys.argv[3])
assert w.is_dir() and not w.is_symlink()
assert state==w/f'ginkgo-dec28-young236-native-initial-draft-{camera}' and state.is_dir() and not state.is_symlink()
out=state/'draft.png';receipt=state/'receipt.json';assert not out.exists() and not receipt.exists()
assert sha(A)=='128bcc444e7b7861c271a7cf6d2f2a8f5fee1044c09d9289f6e1b1308044259e'
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1'
program=Path('/usr/bin/blender')
assert program.is_file() and not program.is_symlink()
assert sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']);resolved=p.resolve(strict=True)
 assert str(resolved)==r['resolved'] and resolved.is_file() and resolved.stat().st_size==r['bytes'] and sha(resolved)==r['sha256']
a=w/'ginkgo-dec28-young236-native-author';r=w/'ginkgo-dec28-young236-native-reopen'
for p,h in ((a/'actual-autumn-gold-young236.blend','4f0ea6fe7ebd0357cfb81cfca529b698630a3d6b410f14a815261c96f0656068'),(a/'receipt.json','e701f5291c87ca3f59e00c09cd0ce5324b676d227b0ae2219dc5cd160f014a0e'),(a/'guard.json','487f9211873ab643e28222ac0377cdabfd5cffcdcd33273e1215d42e32588a5a'),(r/'receipt.json','1599a48651016aef9884cca7442318892e2dae340a92de9a477b896bb273bdc2'),(r/'guard.json','9696fb72fa97b7e390d3ba71ad7d8ea9a3523d85a6c1169ca03349b609d3aad5')):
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
