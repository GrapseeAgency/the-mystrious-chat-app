"""Strict one-core offline Persian V4.1 pure materialization supervisor; no Blender process."""
from pathlib import Path
import ctypes,errno,hashlib,os,resource,sys
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==6
script=Path(sys.argv[1]);master=Path(sys.argv[2]);helper=Path(sys.argv[3]);arrays=Path(sys.argv[4]);out=Path(sys.argv[5])
runtime=Path('/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12')
assert sha(runtime)=='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
assert script.name=='pure_supported_emergence.py' and sha(script)=='8bbb035f4c1185e6483649436643c65f6e41c13a88558d34d581ac685bcb0eb9'
assert sha(master)=='bc5db4765cee193f3cbcd136cdce977d9c70efa31a1890c18152826da1339a28'
assert sha(master.with_suffix('.author.json'))=='0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe'
assert sha(master.parent/'neutral-factory-ui-identity-proof.json')=='42974c94ad8272a34ee4781075536c3d73300e3d3f2dfed4ebb2ca7fd4565f2b'
assert sha(master.parent/'independent-stock-v4-keys-attempt1/native-v4-keys-reopen.json')=='8eee0f10a5286fba7bb975a2df1a293a7a2e52bd45478bfb07d63152cbe804d1'
assert sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
assert sha(arrays)=='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a'
assert out.parent.resolve()==script.parent.resolve() and out.name=='persian-v41-offline-emergence-attempt1'
assert not out.exists()and not out.is_symlink()and os.access(out.parent,os.W_OK)
libc=ctypes.CDLL(None,use_errno=True);sec=ctypes.CDLL('libseccomp.so.2')
if libc.prctl(38,1,0,0,0):raise SystemExit('PR_SET_NO_NEW_PRIVS failed')
sec.seccomp_init.argtypes=(ctypes.c_uint32,);sec.seccomp_init.restype=ctypes.c_void_p
sec.seccomp_syscall_resolve_name.argtypes=(ctypes.c_char_p,);sec.seccomp_syscall_resolve_name.restype=ctypes.c_int
sec.seccomp_rule_add.argtypes=(ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint)
sec.seccomp_load.argtypes=(ctypes.c_void_p,);sec.seccomp_release.argtypes=(ctypes.c_void_p,)
ctx=sec.seccomp_init(0x7fff0000)
if not ctx:raise SystemExit('Offline kernel filter initialization failed')
for n in ('socket','socketpair','socketcall','connect','bind','listen','accept','accept4','recvfrom','recvmsg','recvmmsg','sendto','sendmsg','sendmmsg','io_uring_setup','io_uring_enter','io_uring_register','ptrace','bpf'):
 nr=sec.seccomp_syscall_resolve_name(n.encode('ascii'))
 if nr>=0 and sec.seccomp_rule_add(ctx,0x00050000|errno.EPERM,nr,0):raise SystemExit('Offline kernel filter rule failed')
if sec.seccomp_load(ctx):raise SystemExit('Offline kernel filter load failed')
sec.seccomp_release(ctx)
aff=os.sched_getaffinity(0);assert aff;os.sched_setaffinity(0,{min(aff)})
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
resource.setrlimit(resource.RLIMIT_CPU,(130,145))
resource.setrlimit(resource.RLIMIT_FSIZE,(256*1024**2,256*1024**2))
resource.setrlimit(resource.RLIMIT_NOFILE,(128,128))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.closerange(3,128)
env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8','HOME':str(script.parent),'TMPDIR':str(script.parent),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONNOUSERSITE':'1'}
os.execve(str(runtime),[str(runtime),'-B',str(script),'--materialize',str(master),str(helper),str(arrays),str(out)],env)
