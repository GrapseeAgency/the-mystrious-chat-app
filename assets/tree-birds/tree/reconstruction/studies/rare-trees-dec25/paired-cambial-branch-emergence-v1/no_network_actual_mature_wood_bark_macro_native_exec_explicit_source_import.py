"""Root-only actual mature wood macro native source launcher. No worker native launch. Same reviewed installed Blender/no-network/caps; fresh state."""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent;G=D.parent/'ginkgo-visible-root-taper-v4';M=D.parent/'structural-realism/actual-exact-coordinate-source-reconstruction-study/DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json';A=D/'author_actual_mature_wood_bark_macro_native_explicit_source_import.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==6
mode,sp=sys.argv[1:3];w=Path(sys.argv[3]);state=Path(sys.argv[4]);permit=sys.argv[5]
assert mode in ('author','reopen') and sp in ('ginkgo','sweetgum') and permit=='ROOT_COORDINATED_ACTUAL_MATURE_BARK_MACRO_EXPLICIT_SOURCE_IMPORT_ONLY'
assert w.is_dir()and not w.is_symlink()and state==w/f'mature-bark-macro-explicit-source-import-{sp}-{mode}' and state.is_dir() and not state.is_symlink();master=w/f'mature-bark-macro-explicit-source-import-{sp}-author'/f'actual-mature-{sp}-wood-bark-macro.blend';receipt=state/'receipt.json';assert not receipt.exists()
assert sha(A)=='ac001239390b19a2cad83e93eda10cb1cd6f02967b8d52774cf0d140dd0bb11d'
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1';program=Path('/usr/bin/blender');assert program.is_file()and not program.is_symlink()and sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']);resolved=p.resolve(strict=True);assert str(resolved)==r['resolved']and resolved.is_file()and resolved.stat().st_size==r['bytes']and sha(resolved)==r['sha256']
if sp=='ginkgo':
 expected={G/'Ginkgo-Dec28-Actual-Mature-Wood-Bark-Native-Source-Composition.json':'08ab786821cca115ff01a5b02439173e1d648dfffac244dfdc0935125d51d03b',w/'ginkgo-dec28-young236-native-v3-author'/'actual-autumn-gold-young236-v3.blend':'ffd4c0a6978f4b1b839b0d5c3a0d6ec43a952ef32c9eb4335de542df1ee513f3',w/'ginkgo-dec28-young236-native-v3-draft-whole'/'draft.png':'717a0687127201a2b7011a129cf5e54e028cb6352403053833ea0a1f1188d78f',D/'compose_actual_mature_wood_bark_patch_native_source.py':'bffe0abbea9712e182aebb75f66815770c08c44b247a8f2d528be1bce62303e9'}
else:
 expected={D/'Sweetgum-Dec28-Actual-Mature-Wood-Bark-Native-Source-Composition.json':'9e222a94e90e7093b1f346306cf25a9430dcfc4d02286d90f6c3683fd87189ec',w/'sweetgum-dec28-native-static-0236-v6-author'/'actual-sweetgum-juvenile-v6.blend':'758d979146c5b1d279756d2fe7e214ac7fcd8ed4807be5ceb912c265b1abdaec',w/'sweetgum-dec28-native-static-0236-v6-draft-whole'/'draft.png':'388d5714aadc50eb1914f3e7e4f2a574442ef3f67e0d80410bb9a03d4cb702ec',D/'compose_actual_mature_wood_bark_patch_native_source_sweetgum_pin_v2.py':'14ae381ace421427999eb25aa8dbb1f87f9e3efd0bf174aadb609ee06b74eef2'}
for p,h in expected.items():assert p.is_file()and not p.is_symlink()and sha(p)==h
extra=[]
if mode=='author':assert not master.exists()
else:
 j=json.loads(master.with_name('receipt.json').read_bytes());assert j['schema']=='anuxeve.rare_trees.dec28.actual_mature_wood_bark_macro_native'and j['mode']=='author'and j['species']==sp and j['master_sha256']==sha(master);extra=['--master-sha',j['master_sha256']]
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
