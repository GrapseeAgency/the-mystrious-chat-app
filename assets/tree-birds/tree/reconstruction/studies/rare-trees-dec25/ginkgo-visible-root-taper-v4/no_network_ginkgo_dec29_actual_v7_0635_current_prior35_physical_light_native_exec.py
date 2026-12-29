"""Root-only actual mature wood macro native source launcher. No worker native launch. Same reviewed installed Blender/no-network/caps; fresh state."""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent;G=D.parent/'ginkgo-visible-root-taper-v4';M=D.parent/'structural-realism/actual-exact-coordinate-source-reconstruction-study/DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json';A=D/'author_ginkgo_dec29_actual_v7_0635_current_prior35_physical_light_native.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==6
mode,sp=sys.argv[1:3];w=Path(sys.argv[3]);state=Path(sys.argv[4]);permit=sys.argv[5]
assert mode in ('author','reopen') and sp=='ginkgo' and permit=='ROOT_COORDINATED_GINKGO_DEC29_ACTUAL_V7_0635_CURRENT_PRIOR35_PHYSICAL_LIGHT_DIAGNOSTIC_ONLY'
assert w.is_dir()and not w.is_symlink()and state==w/f'ginkgo-dec29-actual-v7-0635-current-prior35-physical-light-native-{mode}' and state.is_dir() and not state.is_symlink();master=w/f'ginkgo-dec29-actual-v7-0635-current-prior35-physical-light-native-author'/f'actual-autumn-gold-v7-0635-current-prior35-physical-light.blend';receipt=state/'receipt.json';assert not receipt.exists()
assert sha(A)=='2c877d66ba7dd427f6552a615d97bc893cb7747337ceb24297194ce4e8a464d7'
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1';program=Path('/usr/bin/blender');assert program.is_file()and not program.is_symlink()and sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']);resolved=p.resolve(strict=True);assert str(resolved)==r['resolved']and resolved.is_file()and resolved.stat().st_size==r['bytes']and sha(resolved)==r['sha256']
expected={D/'Ginkgo-Dec29-Actual-V7-0635-Living-Native-Source.json':'ee82521454c7130ba05d4c3d8e5162bafdfe0631776d1244a408e05037489050',D/'Ginkgo-Dec29-Actual-V7-0635-Living-Anatomical-Crown-Source.json':'bf4a314318f56f53a5f2c2350c79ae965b4d6d60969f1174e4346b65adbfa95b',D/'Ginkgo-Dec29-Actual-V7-0635-Prior35-Current-Radial-Lineage-Source.json':'e9ca1fdff7c697d055aa88033d34ba056b7a113e94ae34737539726c3bcf8bba',D/'Ginkgo-Dec29-Actual-V7-0635-Current-Radial-Lineage-Crown-Light-Material-Source.json':'bd99783731e3476c584f3185b342cf6aa3b08910552c404d36756db337c21af9',D/'Ginkgo-Dec29-Actual-V7-0635-Full-Rooted-Yard-Source.json':'35b0bc7d47dc69aff54c8e300e21a77367ad13b3f105d0b1b2f01204610cb4b8',D/'ginkgo_dec28_actual_primary_grain_projector_native_nodes.py':'4606c8cb7938a790dea652b9f0b38ed95faf90871e322608b12fd42b56ad079e',D.parent/'autumn-gold-ginkgo-v51-cambial-crown/botanical_presets.py':'5e93cdef93fb6f8a27ba070d703ded6cf38a36e5465bd84d9999993d8fef4d74'}
for p,h in expected.items():assert p.is_file()and not p.is_symlink()and sha(p)==h
extra=[]
if mode=='author':assert not master.exists()
else:
 j=json.loads(master.with_name('receipt.json').read_bytes());assert j['schema']=='anuxeve.ginkgo.dec29.actual_v7_0635.current_prior35_physical_light_native_diagnostic'and j['mode']=='author'and j['master_sha256']==sha(master);extra=['--master-sha',j['master_sha256']]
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
args=[str(program),'--background','--factory-startup','--disable-autoexec','--threads','2','--python-exit-code','17','--python',str(A),'--','--mode',mode,'--workspace',str(w),'--master',str(master),'--receipt',str(receipt),*extra]
env={k:v for k,v in os.environ.items()if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}};env['PYTHONDONTWRITEBYTECODE']='1';os.execve(str(program),args,env)
