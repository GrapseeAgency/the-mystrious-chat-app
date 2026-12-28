"""Root-only distinct current installed Ginkgo static specimen native execution.
Same established system identity and kernel no-network syscall deny list.
Actual source input pins, fresh output only, no native render or old master.
"""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
M=R/'structural-realism/actual-exact-coordinate-source-reconstruction-study/DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
A=D/'author_ginkgo_dec28_actual_young236_native_static_specimen.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5 and sys.argv[1]in ('author','reopen')
mode=sys.argv[1];w=Path(sys.argv[2]);state=Path(sys.argv[3]);permit=sys.argv[4]
assert permit=='ROOT_COORDINATED_GINKGO_DEC28_YOUNG236_STATIC_NATIVE_ONLY'
assert w.is_dir() and not w.is_symlink()
assert state==w/f'ginkgo-dec28-young236-native-{mode}' and state.is_dir() and not state.is_symlink()
cache=w/'ginkgo-dec28-v3-cache-cold';key=w/'Ginkgo-Dec28-Actual-Young236-Rounded-Root-Shoulder.f32le';bark=w/'ginkgo-dec28-young236-bark-fields-v2';master=w/'ginkgo-dec28-young236-native-author'/'actual-autumn-gold-young236.blend';receipt=state/'receipt.json'
assert not receipt.exists() and sha(A)=='5bc6704c933d465205f346b5bb7f5d0cd3bef30fd68b0a18df48f7b2874fbfa4'
for p,h in (
 (cache/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'),(key,'b9c06678c79266de182119521f91cfb738feb783ce64b1cdae55eeb590d2e9d0'),(bark/'Ginkgo-Dec28-Actual-Young236-Bark-Silhouette-Source-Manifest.json','63854b8faf9ce41390de53f6d30dbb008a463bd185d30ae0e46ed41e60d9d6d3'),
 (D/'Ginkgo-Dec28-Actual-Young236-Rounded-Root-Shoulder-Source-Candidate.json','ee3069a3fa070f136980c5de9ce1e952a9ea5ce605ddf080b02ecfcfb78c3370'),(D/'Ginkgo-Dec28-Actual-Young236-Rounded-Root-Shoulder-Local-Clearance.json','8f996edfd190ca4344583b3df9678bbf79a34baa83e2796210f3827f53a9e539'),(R/'ginkgo-tagged-shoot-anatomy-v1/Ginkgo-Dec28-Actual-Young236-All-Fan-Crown-Physical-Source-Screen.json','f1ba79c2de1e84b759e169e273d0d5c0a23ad99abdcd3c53c940c30c87dafdf3'),(R/'ginkgo-tagged-shoot-anatomy-v1/Ginkgo-Dec28-Actual-Young236-Targeted-Fan-Radial-Rest-Source-Candidate.json','39a688a6353b2ad2b45c09949ef6a283e4d36ac712bd8ab8bba7ed33febb0a72'),(D/'Ginkgo-Dec28-Actual-Young236-Original-Near-Meadow-Source.json','f21a3d1718446e7d577ee363ffa5a800ae0f069d5e64843393398df9b86ed497'),(D/'Ginkgo-Dec28-Actual-Young236-Original-Near-Meadow-Compact-Receipt.json','61aa16ac136ccea839b638ec50f44d7e8df183f21eb5c8d2fb68d55c08653f3b')):
 assert p.is_file() and not p.is_symlink() and sha(p)==h
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1'
program=Path('/usr/bin/blender');assert program.is_file() and not program.is_symlink() and sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']);resolved=p.resolve(strict=True)
 assert str(resolved)==r['resolved'] and resolved.is_file() and resolved.stat().st_size==r['bytes'] and sha(resolved)==r['sha256']
tail=[]
if mode=='author':assert not master.exists()
else:
 p=master.with_name('receipt.json');j=json.loads(p.read_bytes())
 assert j['schema']=='anuxeve.ginkgo.dec28.actual_young236.native_static_specimen' and j['mode']=='author' and j['master_sha256']==sha(master)
 tail=['--master-sha',j['master_sha256']]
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
args=[str(program),'--background','--factory-startup','--disable-autoexec','--threads','2','--python-exit-code','17','--python',str(A),'--','--mode',mode,'--cache',str(cache),'--bark',str(bark),'--key',str(key),'--master',str(master),'--receipt',str(receipt),*tail]
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}}
env['PYTHONDONTWRITEBYTECODE']='1'
os.execve(str(program),args,env)
