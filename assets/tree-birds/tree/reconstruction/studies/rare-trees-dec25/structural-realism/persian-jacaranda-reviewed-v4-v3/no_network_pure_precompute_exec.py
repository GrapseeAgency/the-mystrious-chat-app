"""Strict standalone offline pure-source precompute launcher; never invokes Blender."""
from pathlib import Path
import ctypes,errno,hashlib,os,resource,sys
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==6
script=Path(sys.argv[1]).resolve();slug=sys.argv[2];master=Path(sys.argv[3]);helper=Path(sys.argv[4]);out=Path(sys.argv[5])
RUNTIME=Path('/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12')
assert script.name=='precompute_structural_native_keys.py' and not script.is_symlink() and sha(script)=='965546af651742578d04ab961487610c73cff12812420c67bb39b2947166da4a'
assert sha(script.with_name('living_structural_axes.py'))=='3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4'
assert not RUNTIME.is_symlink()and sha(RUNTIME)=='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
assert not helper.is_symlink()and sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
pins={'persian-silk-tree':('846b6d42d5de0778e64668da617f6cc09e4498b41cd52569b291b74d638e3dd3','cdfaf6f0f9ad16931fbb8b7934738618f596e28d642c6d51a2ea48b3c2204583','persian-v4-offline-precompute-attempt1'),
'cerrado-jacaranda-study':('99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3','jacaranda-v3-offline-precompute-attempt1')}
assert slug in pins
mh,ah,on=pins[slug];assert not master.is_symlink()and sha(master)==mh and sha(master.with_suffix('.author.json'))==ah
assert out.name==on and out.parent.resolve()==script.parent and not out.exists() and not out.is_symlink()
assert os.access(out.parent,os.W_OK)
# A deliberately separate pure computation guard; the official native
# Blender guard and its limits remain byte-identical and untouched.
libc=ctypes.CDLL(None,use_errno=True);sec=ctypes.CDLL('libseccomp.so.2')
if libc.prctl(38,1,0,0,0):raise SystemExit('PR_SET_NO_NEW_PRIVS failed: refuse')
sec.seccomp_init.argtypes=(ctypes.c_uint32,);sec.seccomp_init.restype=ctypes.c_void_p
sec.seccomp_syscall_resolve_name.argtypes=(ctypes.c_char_p,);sec.seccomp_syscall_resolve_name.restype=ctypes.c_int
sec.seccomp_rule_add.argtypes=(ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint)
sec.seccomp_load.argtypes=(ctypes.c_void_p,);sec.seccomp_release.argtypes=(ctypes.c_void_p,)
ctx=sec.seccomp_init(0x7fff0000)
if not ctx:raise SystemExit('Cannot initialize kernel offline filter')
for n in ('socket','socketpair','socketcall','connect','bind','listen','accept','accept4','recvfrom','recvmsg','recvmmsg','sendto','sendmsg','sendmmsg','io_uring_setup','io_uring_enter','io_uring_register','ptrace','bpf'):
 syscall=sec.seccomp_syscall_resolve_name(n.encode('ascii'))
 if syscall>=0 and sec.seccomp_rule_add(ctx,0x00050000|errno.EPERM,syscall,0):
  raise SystemExit('Offline kernel filter rule failed')
if sec.seccomp_load(ctx):raise SystemExit('Offline kernel filter load failed')
sec.seccomp_release(ctx)
# Single pure core, no giant native allocations or open-ended process.
aff=os.sched_getaffinity(0);assert aff;os.sched_setaffinity(0,{min(aff)})
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
resource.setrlimit(resource.RLIMIT_CPU,(480,510))
resource.setrlimit(resource.RLIMIT_FSIZE,(256*1024**2,256*1024**2))
resource.setrlimit(resource.RLIMIT_NOFILE,(128,128))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.closerange(3,128)
env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8','HOME':str(script.parent),'TMPDIR':str(script.parent),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONNOUSERSITE':'1'}
os.execve(str(RUNTIME),[str(RUNTIME),'-B',str(script),slug,str(master),str(helper),str(out)],env)
