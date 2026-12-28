import ctypes,ctypes.util,errno,hashlib,os,resource,sys
from pathlib import Path
program=Path('/usr/bin/blender');assert program.is_file() and not program.is_symlink() and program.stat().st_size==94967000
with program.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
libname=ctypes.util.find_library('seccomp');assert libname
libc=ctypes.CDLL(None,use_errno=True);assert libc.prctl(38,1,0,0,0)==0
sec=ctypes.CDLL(libname,use_errno=True);sec.seccomp_init.argtypes=(ctypes.c_uint32,);sec.seccomp_init.restype=ctypes.c_void_p;sec.seccomp_syscall_resolve_name.argtypes=(ctypes.c_char_p,);sec.seccomp_syscall_resolve_name.restype=ctypes.c_int;sec.seccomp_rule_add.argtypes=(ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint);sec.seccomp_load.argtypes=(ctypes.c_void_p,);sec.seccomp_release.argtypes=(ctypes.c_void_p,)
ctx=sec.seccomp_init(0x7fff0000);assert ctx
for name in ('socket','socketpair','socketcall','connect','bind','listen','accept','accept4','recvfrom','recvmsg','recvmmsg','sendto','sendmsg','sendmmsg','io_uring_setup','io_uring_enter','io_uring_register','ptrace','bpf'):
 n=sec.seccomp_syscall_resolve_name(name.encode('ascii'))
 if n>=0:assert sec.seccomp_rule_add(ctx,0x00050000|errno.EPERM,n,0)==0,name
assert sec.seccomp_load(ctx)==0;sec.seccomp_release(ctx)
resource.setrlimit(resource.RLIMIT_AS,(7*1024**3,7*1024**3));resource.setrlimit(resource.RLIMIT_CPU,(280,300));resource.setrlimit(resource.RLIMIT_FSIZE,(512*1024**2,512*1024**2));resource.setrlimit(resource.RLIMIT_NOFILE,(512,512));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
import socket
for f in (lambda:socket.socket(socket.AF_INET,socket.SOCK_STREAM),lambda:socket.socket(socket.AF_INET6,socket.SOCK_STREAM),lambda:socket.socket(socket.AF_UNIX,socket.SOCK_STREAM),socket.socketpair):
 try:f();raise RuntimeError('offline socket probe unexpectedly opened')
 except OSError as ex:assert ex.errno==errno.EPERM
print('FRESH_INSTALLED432_EUC_OFFLINE_GUARD_OK',flush=True);os.closerange(3,512)
os.execve(str(program),[str(program)]+sys.argv[1:],{k:v for k,v in os.environ.items()if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}})
