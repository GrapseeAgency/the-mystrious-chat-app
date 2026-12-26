"""Exact guarded one-core upper cambial pure source plan/chunk. No Blender,
no native files written, no network/ptrace, same prior pure resource caps.
Root must stage exact readable source closure and explicitly assign slot.
"""
from pathlib import Path
import ctypes,errno,hashlib,os,resource,sys
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv) in (5,9)
script=Path(sys.argv[1]);base=Path(sys.argv[2]);slug=sys.argv[3];mode=sys.argv[4]
assert slug in ('jac','silk')and mode in ('plan','chunk')
assert script.name=='plan_verify_actual_upper_cambium_stagger_v3.py' and sha(script)=='2fb7a0552ae902d2b54e50dfd037cadf30c31e4fd6c071ff6d6daef36b7288ca'
assert script.parent.parent.parent.resolve()==base.resolve()
folder=script.parent;assert sha(folder/'upper_cambial_staggered_growth_kernel_v3.py')=='058effd4c98a565f7904a2c64caeb0f6436d95a87b90df0215c269bf9abd0cb6'
assert sha(folder/'native_changed_triangle_collision_kernel.py')=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8'
p={'jac':('jacaranda-v33','c4793862a452ecdad252c52944fb05b4e42fcc30a76c26adfe5a578c34b5f318','7114b3ff5f75fc2ac8e777d45c41264d2b7d64fbc5a2a96cc7e29ce9167e53c7','b407130925d64b38ac559b4dda74c31889404a73108bbe747c61c9bfb0af2bdb'),
'silk':('persian-v42','91088187fb2b2afb6ba9851d1de790dc753c78eca9681314d530711d035c2187','9eb04381698ae9d77e3b241c13f561ec4a3150abf37616cb672593e6ee857b4b','1de344d4e0a2cbe6f03668df0d45404467e24b397b5a3c1b3713930b2beebb07')}[slug]
assert sha(folder/(p[0]+'-actual-trunk-organ-gate-census.json'))==p[1] and sha(folder/(p[0]+'-actual-all-wood-topology.json'))==p[2]
if mode=='plan':assert len(sys.argv)==5
else:
 assert len(sys.argv)==9
 pl=Path(sys.argv[5]);assert pl==folder/('stagger-v3-'+slug+'-plan-attempt1')/'actual-readable-source-plan.json' and sha(pl)==p[3]==sys.argv[6]
 assert tuple(map(int,sys.argv[7:9]))in ((339,401),(402,464),(465,527),(528,590),(591,653),(654,716),(717,779),(780,840))
RUNTIME=Path('/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12')
assert sha(RUNTIME)=='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
libc=ctypes.CDLL(None,use_errno=True);sec=ctypes.CDLL('libseccomp.so.2')
if libc.prctl(38,1,0,0,0):raise SystemExit('PR_SET_NO_NEW_PRIVS failed: refuse')
sec.seccomp_init.argtypes=(ctypes.c_uint32,);sec.seccomp_init.restype=ctypes.c_void_p
sec.seccomp_syscall_resolve_name.argtypes=(ctypes.c_char_p,);sec.seccomp_syscall_resolve_name.restype=ctypes.c_int
sec.seccomp_rule_add.argtypes=(ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint)
sec.seccomp_load.argtypes=(ctypes.c_void_p,);sec.seccomp_release.argtypes=(ctypes.c_void_p,)
ctx=sec.seccomp_init(0x7fff0000)
if not ctx:raise SystemExit('Cannot initialize kernel offline filter')
for n in ('socket','socketpair','socketcall','connect','bind','listen','accept','accept4','recvfrom','recvmsg','recvmmsg','sendto','sendmsg','sendmmsg','io_uring_setup','io_uring_enter','io_uring_register','ptrace','bpf'):
 n0=sec.seccomp_syscall_resolve_name(n.encode('ascii'))
 if n0>=0 and sec.seccomp_rule_add(ctx,0x00050000|errno.EPERM,n0,0):raise SystemExit('Offline kernel filter rule failed')
if sec.seccomp_load(ctx):raise SystemExit('Offline kernel filter load failed')
sec.seccomp_release(ctx)
aff=os.sched_getaffinity(0);assert aff;os.sched_setaffinity(0,{min(aff)})
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3));resource.setrlimit(resource.RLIMIT_CPU,(480,510));resource.setrlimit(resource.RLIMIT_FSIZE,(256*1024**2,256*1024**2));resource.setrlimit(resource.RLIMIT_NOFILE,(128,128));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.closerange(3,128)
env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8','HOME':str(folder),'TMPDIR':str(folder),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONNOUSERSITE':'1'}
os.execve(str(RUNTIME),[str(RUNTIME),'-B',str(script),str(base),slug,mode]+sys.argv[5:],env)
