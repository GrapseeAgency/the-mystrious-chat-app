#!/usr/bin/python3
"""Install no-network seccomp, or capability-only proof. Never fall back."""
import ctypes as C
import errno,json,os,platform,resource,socket,sys
from pathlib import Path
LIMIT=5*1024**3//2
KEYS={
 'HOME','PATH','LANG','LC_ALL','XDG_CONFIG_HOME','XDG_CACHE_HOME','XDG_DATA_HOME',
 'XDG_RUNTIME_DIR','TMPDIR','TMP','TEMP','BLENDER_USER_CONFIG','BLENDER_USER_SCRIPTS',
 'BLENDER_USER_DATAFILES','PYTHONNOUSERSITE','PYTHONDONTWRITEBYTECODE',
 'PYTHONOPTIMIZE','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','MALLOC_ARENA_MAX'}
DENY=(
 'socket','socketpair','connect','bind','listen','accept','accept4','sendto','sendmsg','sendmmsg',
 'recvfrom','recvmsg','recvmmsg','shutdown','getsockname','getpeername','setsockopt','getsockopt',
 'io_uring_setup','io_uring_enter','io_uring_register','pidfd_getfd','ptrace','bpf','setns','unshare',
)
def require(c,m):
 if not c:raise SystemExit('OFFLINE HOLD: '+m)
def status():
 r={}
 for line in Path('/proc/self/status').read_text().splitlines():
  if line.startswith(('NoNewPrivs:', 'Seccomp:', 'Seccomp_filters:')):
   k,v=line.split(':',1);r[k]=int(v)
 return r
def install():
 require(platform.system()=='Linux' and platform.machine() in ('x86_64','amd64'), 'Only signed stock Linux x86_64 execution is compatible')
 require(set(os.environ)==KEYS,'Environment was not exactly the constructed allowlist; key identities only, no values shown')
 require(resource.getrlimit(resource.RLIMIT_AS)==(LIMIT,LIMIT),'2.5 GiB strict AS guard missing')
 require(len(os.sched_getaffinity(0))==2,'two-CPU affinity was not enforced')
 r=status();require(r.get('Seccomp')==2,'outer managed process filtering not present')
 for n in os.listdir('/proc/self/fd'):
  try:
   i=int(n)
   if i>=3:os.fstat(i);require(False,'inherited fd beyond standard I/O')
  except OSError:pass  # only the short-lived /proc enumeration fd itself
 lib=C.CDLL('libseccomp.so.2',use_errno=True)
 libc=C.CDLL(None,use_errno=True);libc.prctl.argtypes=[C.c_int,C.c_ulong,C.c_ulong,C.c_ulong,C.c_ulong]
 libc.prctl.restype=C.c_int
 require(libc.prctl(38,1,0,0,0)==0,'set no-new-privileges')
 lib.seccomp_init.argtypes=[C.c_uint32];lib.seccomp_init.restype=C.c_void_p
 lib.seccomp_release.argtypes=[C.c_void_p];lib.seccomp_release.restype=None
 lib.seccomp_load.argtypes=[C.c_void_p];lib.seccomp_load.restype=C.c_int
 lib.seccomp_syscall_resolve_name.argtypes=[C.c_char_p];lib.seccomp_syscall_resolve_name.restype=C.c_int
 lib.seccomp_rule_add.argtypes=[C.c_void_p,C.c_uint32,C.c_int,C.c_uint];lib.seccomp_rule_add.restype=C.c_int
 t=lib.seccomp_init(0x7fff0000)
 require(bool(t),'seccomp_init returned no context')
 try:
  for name in DENY:
   nr=lib.seccomp_syscall_resolve_name(name.encode())
   require(nr>=0,name+' syscall could not be resolved on the pinned ABI')
   r0=lib.seccomp_rule_add(t,0x00050000|errno.EPERM,nr,0)
   require(r0==0,name+' rule installation failed return '+str(r0))
  require(lib.seccomp_load(t)==0,'seccomp_load refused (no subprocess started)')
 finally:lib.seccomp_release(t)
 n=status()
 require(n.get('NoNewPrivs')==1 and n.get('Seccomp')==2 and n.get('Seccomp_filters',0)==r.get('Seccomp_filters',0)+1,'Linux did not expose exactly one added live filter')
 probe={}
 for n0,f in [('IPv4',lambda:socket.socket(socket.AF_INET,socket.SOCK_STREAM)),('IPv6',lambda:socket.socket(socket.AF_INET6,socket.SOCK_STREAM)),('AF_UNIX',lambda:socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)),('socketpair',lambda:socket.socketpair())]:
  try:
   x=f()
   if isinstance(x,tuple):
    for y in x:y.close()
   else:x.close()
  except OSError as e:
   require(e.errno==errno.EPERM,n0+' did not fail specifically by the offline filter')
   probe[n0]=e.errno;continue
  require(False,n0+' unexpectedly allowed; no native execution')
 rusage=resource.getrusage(resource.RUSAGE_SELF)
 out={'outerFilters':r['Seccomp_filters'],'childFilters':n['Seccomp_filters'],'seccompMode':n['Seccomp'],
      'noNewPrivileges':n['NoNewPrivs'],'twoCPUIds':sorted(os.sched_getaffinity(0)),
      'rawAddressLimitBytes':list(resource.getrlimit(resource.RLIMIT_AS)),'environmentKeyCount':len(KEYS),'deniedNativeSyscalls':list(DENY),
      'ordinarySocketProbesErrno':probe,'capabilityRSSKiB':rusage.ru_maxrss,'nativeStarted':False}
 print('MAGNOLIA_OFFLINE_CAPABILITY '+json.dumps(out,separators=(',',':')),flush=True)
 return out
if __name__=='__main__':
 if sys.flags.optimize:raise SystemExit('OFFLINE HOLD: optimized mode is not allowed')
 require(len(sys.argv)>=2,'missing isolated gate')
 r=install()
 if sys.argv[1]=='--capability-only':
  require(len(sys.argv)==2,'capability proof cannot exec Blender')
  sys.exit(0)
 require(sys.argv[1]=='--exec' and len(sys.argv)>=4,'expected explicit parent-controlled exec')
 exe=sys.argv[2]
 require(Path(exe).is_absolute() and Path(exe).name=='blender','unexpected binary')
 os.execve(exe,[exe]+sys.argv[3:],dict(os.environ))
