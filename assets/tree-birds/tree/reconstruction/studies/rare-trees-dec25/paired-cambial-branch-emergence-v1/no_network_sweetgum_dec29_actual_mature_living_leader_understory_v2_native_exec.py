"""Root-only actual mature wood macro native source launcher. No worker native launch. Same reviewed installed Blender/no-network/caps; fresh state."""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent;G=D.parent/'ginkgo-visible-root-taper-v4';M=D.parent/'structural-realism/actual-exact-coordinate-source-reconstruction-study/DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json';A=D/'author_sweetgum_dec29_actual_mature_living_leader_understory_native.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==6
mode,sp=sys.argv[1:3];w=Path(sys.argv[3]);state=Path(sys.argv[4]);permit=sys.argv[5]
assert mode in ('author','reopen') and sp=='sweetgum' and permit=='ROOT_COORDINATED_SWEETGUM_DEC29_ACTUAL_MATURE_LIVING_LEADER_UNDERSTORY_V2_ONLY'
assert w.is_dir()and not w.is_symlink()and state==w/f'sweetgum-dec29-actual-mature-living-leader-understory-v2-native-{mode}' and state.is_dir() and not state.is_symlink();master=w/f'sweetgum-dec29-actual-mature-living-leader-understory-v2-native-author'/f'actual-sweetgum-mature-living-leader-understory-v2.blend';receipt=state/'receipt.json';assert not receipt.exists()
assert sha(A)=='c3c26415b54b7ebb209ec9acf44fc3fa97a53b58f8bb4a4a4a71b82e767f006a'
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1';program=Path('/usr/bin/blender');assert program.is_file()and not program.is_symlink()and sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']);resolved=p.resolve(strict=True);assert str(resolved)==r['resolved']and resolved.is_file()and resolved.stat().st_size==r['bytes']and sha(resolved)==r['sha256']
expected={D/'Sweetgum-Dec29-Actual-Mature-Whole-Source.json':'79e7357c65b561a42aea93bc873ebe58c2685aa1b76fd0ab390bb9a86ed8cea9',D/'Sweetgum-Dec29-Actual-Mature-Anatomical-Canopy-Instances-Source.json':'3edd02f7ddc8c13e40464ca84728c57beb3d58f3962df7ddab092835d441520f',D/'Sweetgum-Dec28-Actual-Mature-Original-Yard-Meadow-Source.json':'9ba11777e9e6c3a5e294a5f053b62560bcc78d4c71d26c3af038b931878c185c',D/'Sweetgum-Dec28-Actual-Mature-Wood-Bark-Native-Source-Composition.json':'9e222a94e90e7093b1f346306cf25a9430dcfc4d02286d90f6c3683fd87189ec',D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json':'ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9',D/'sweetgum_dec29_actual_mature_full_canopy_native_instancer.py':'e4a7c44bd19ee11372b586d258cc332c52ecce86aa99a3ccc4d28789f25c678f',D/'author_actual_mature_wood_bark_macro_native_explicit_source_import.py':'ac001239390b19a2cad83e93eda10cb1cd6f02967b8d52774cf0d140dd0bb11d',D/'compose_actual_mature_wood_bark_patch_native_source_sweetgum_pin_v2.py':'14ae381ace421427999eb25aa8dbb1f87f9e3efd0bf174aadb609ee06b74eef2'}
expected.update({D/'Sweetgum-Dec29-Actual-Mature-Terminal-Yard-Native-Source.json':'53f13c086ba7474be47ab7d9d89497be83390912edc7bfb4b8a6b1bfa4b24c5f',D/'Sweetgum-Dec29-Actual-Mature-Full-Rooted-Yard-V2-Source.json':'d6ee4c83489bfa0b515077a54faf506170c24b53e2f7a3b1b56ab52284769f9f',D/'Sweetgum-Dec29-Actual-Mature-Living-Leader-Crown-Light-Variation-Source.json':'58e8b99dd0518b957fc68509ed3fab8ed05516c6d5130b7bb3fb28cd7ac23520',D/'sweetgum_dec29_actual_mature_living_leader_light_native_instancer.py':'d6ffddd6be34b02a0d29b08b5906cc7857ce03cfb37b5fcc8cff4e4c348cff65'})
expected.update({D/'Sweetgum-Dec29-Actual-Mature-Living-Leader-Actors-Hull-Source.json':'764c24e90f2e5395c038db5b56ac5d9d88070110cd0970c33f9caee39fccb0ee',D/'Sweetgum-Dec29-Actual-Mature-Rooted-Understory-Native-Source.json':'7de666888de4ce7960e933090cc54c4327f7b0cf2c3bad0e9ed1e14d6ccdf649',D/'Sweetgum-Dec29-Actual-Mature-Living-Leader-Curve-Float-Material-Repair-Two-Source.json':'94ba65853e5a8e612a6cd21682f7afc1cae05ba19cef9001fc9e62fcfee76990'})
for p,h in expected.items():assert p.is_file()and not p.is_symlink()and sha(p)==h
extra=[]
if mode=='author':assert not master.exists()
else:
 j=json.loads(master.with_name('receipt.json').read_bytes());assert j['schema']=='anuxeve.sweetgum.dec29.actual_mature_living_leader_understory_native'and j['mode']=='author'and j['species']==sp and j['master_sha256']==sha(master);extra=['--master-sha',j['master_sha256']]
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
# Preserve root-coordinated tighter native author/reopen caps.
limit=5*1024**3 if mode=='author' else 6*1024**3
filelim=80_000_000 if mode=='author' else 1_000_000
cpu=210 if mode=='author' else 135
resource.setrlimit(resource.RLIMIT_AS,(limit,limit))
resource.setrlimit(resource.RLIMIT_CPU,(cpu,cpu))
resource.setrlimit(resource.RLIMIT_FSIZE,(filelim,filelim))
resource.setrlimit(resource.RLIMIT_NOFILE,(512,512))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.closerange(3,512)
args=[str(program),'--background','--factory-startup','--disable-autoexec','--threads','2','--python-exit-code','17','--python',str(A),'--','--mode',mode,'--species',sp,'--workspace',str(w),'--master',str(master),'--receipt',str(receipt),*extra]
env={k:v for k,v in os.environ.items()if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}};env['PYTHONDONTWRITEBYTECODE']='1';os.execve(str(program),args,env)
