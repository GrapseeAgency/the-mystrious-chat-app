"""One root-approved pure source crest integer proof. No native Blender,
no network/ptrace, exact existing source and plans, unchanged pure limits.
"""
from pathlib import Path
import ctypes,errno,hashlib,os,resource,sys
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==9
script=Path(sys.argv[1]);base=Path(sys.argv[2]);slug=sys.argv[3];mode=sys.argv[4]
assert slug in ('jac','silk')and mode=='chunk'
assert script.name=='plan_verify_actual_root_crest_relief_v2.py' and sha(script)=='f81e35943e8b5ea48c8a3f4dd848ceede235324040425160db70deef3d467fde'
assert script.parent.parent.parent.resolve()==base.resolve()
folder=script.parent
assert sha(folder/'actual_root_crest_relief_focal_candidate.py')=='b43028c0bd87759626a0ea87ff7823e6dac46e0c18eb40a1b49d51cd18b7f897'
p={'jac':('jacaranda-v33','4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c','24788899bf6a483c476ac22b75d58f5acbc40b8848f390545a421c033c155ab0','e02234e087a05964a55f2719177df4ed0cb17fac7f226b376dcdcd6a349ebe12'),
'silk':('persian-v42','36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666','c8d4ff9e0cfcf6cbd388c88487594f7694de3a422cc207ff881a2bf7219c9853','24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc')}[slug]
assert sha(folder/(p[0]+'-root-safe-trunk-cap-readable-patch.json'))==p[1]
assert sha(folder/'actual-root-crest-relief-focal-attempt1'/(slug+'-root-crest-relief-focal.json'))==p[2]
pl=Path(sys.argv[5]);assert pl==folder/'root-crest-readable-plan-and-focal-attempt1'/(slug+'-readable-root-crest-plan.json')and sha(pl)==p[3]==sys.argv[6]
assert tuple(map(int,sys.argv[7:9]))in ((221,283),(284,346),(347,409),(410,472),(473,535),(536,598),(599,661),(662,724),(725,787),(788,840))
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
