#!/usr/bin/python3
"""Strict root-only source evaluator. Distinct source child, no Blender.
No network and no subprocess/native exec after the additional live filter.
One CPU, 4GiB AS, 240s CPU, 80MiB per-file cap supplied externally.
"""
import ctypes as C,errno,json,os,platform,resource,runpy,socket,sys,hashlib
from pathlib import Path
AS=4*1024**3;CPU=240;FS=80*1024**2
KEYS={'PATH','LANG','HOME','TMPDIR','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','PYTHONDONTWRITEBYTECODE'}
DENY=('socket','socketpair','connect','bind','listen','accept','accept4','sendto','sendmsg','sendmmsg','recvfrom','recvmsg','recvmmsg','shutdown','getsockname','getpeername','setsockopt','getsockopt','io_uring_setup','io_uring_enter','io_uring_register','pidfd_getfd','ptrace','bpf','setns','unshare','execve','execveat')
SHA='5d4a18f79a135762fe0b99122930dfc29e647dda1092230a19731f17b4923e36'
def need(c,m):
 if not c:raise SystemExit('SOURCE OFFLINE HOLD: '+m)
def status():
 return {k:int(v) for l in Path('/proc/self/status').read_text().splitlines() if l.startswith(('NoNewPrivs:','Seccomp:','Seccomp_filters:')) for k,v in [l.split(':',1)]}
def install():
 need(platform.system()=='Linux' and platform.machine() in ('x86_64','amd64'),'exact Linux ABI')
 need(set(os.environ)==KEYS,'exact clean source-only environment')
 need(resource.getrlimit(resource.RLIMIT_AS)==(AS,AS) and resource.getrlimit(resource.RLIMIT_CPU)==(CPU,CPU) and resource.getrlimit(resource.RLIMIT_FSIZE)==(FS,FS) and resource.getrlimit(resource.RLIMIT_CORE)==(0,0),'source resource limits')
 need(len(os.sched_getaffinity(0))==1 and status().get('Seccomp')==2,'outer managed filtering and one CPU')
 for n in os.listdir('/proc/self/fd'):
  if int(n)<3:continue
  try:os.fstat(int(n))
  except OSError:continue
  need(False,'unexpected inherited file descriptor')
 old=status();lib=C.CDLL('libseccomp.so.2',use_errno=True);libc=C.CDLL(None,use_errno=True);libc.prctl.argtypes=[C.c_int,C.c_ulong,C.c_ulong,C.c_ulong,C.c_ulong];libc.prctl.restype=C.c_int
 need(libc.prctl(38,1,0,0,0)==0,'no-new-privileges')
 lib.seccomp_init.argtypes=[C.c_uint32];lib.seccomp_init.restype=C.c_void_p;lib.seccomp_release.argtypes=[C.c_void_p];lib.seccomp_load.argtypes=[C.c_void_p];lib.seccomp_load.restype=C.c_int;lib.seccomp_syscall_resolve_name.argtypes=[C.c_char_p];lib.seccomp_syscall_resolve_name.restype=C.c_int;lib.seccomp_rule_add.argtypes=[C.c_void_p,C.c_uint32,C.c_int,C.c_uint];lib.seccomp_rule_add.restype=C.c_int
 t=lib.seccomp_init(0x7fff0000);need(bool(t),'filter context')
 try:
  for name in DENY:
   nr=lib.seccomp_syscall_resolve_name(name.encode());need(nr>=0 and lib.seccomp_rule_add(t,0x00050000|errno.EPERM,nr,0)==0,'mandatory deny '+name)
  need(lib.seccomp_load(t)==0,'mandatory source filter')
 finally:lib.seccomp_release(t)
 new=status();need(new['NoNewPrivs']==1 and new['Seccomp']==2 and new['Seccomp_filters']==old['Seccomp_filters']+1,'exact additional filter')
 probes={}
 for name,fn in [('IPv4',lambda:socket.socket(socket.AF_INET,socket.SOCK_STREAM)),('IPv6',lambda:socket.socket(socket.AF_INET6,socket.SOCK_STREAM)),('AF_UNIX',lambda:socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)),('socketpair',lambda:socket.socketpair()),('execve',lambda:os.execve('/usr/bin/false',['false'],dict(os.environ)))]:
  try:x=fn()
  except OSError as e:need(e.errno==errno.EPERM,'unexpected probe result '+name);probes[name]=e.errno
  else:
   if isinstance(x,tuple):
    for q in x:q.close()
   else:x.close()
   need(False,'unexpected allowed '+name)
 proof={'noNewPrivileges':new['NoNewPrivs'],'seccompMode':new['Seccomp'],'outerFilters':old['Seccomp_filters'],'childFilters':new['Seccomp_filters'],'probes':probes,'ASBytes':AS,'CPUSeconds':CPU,'fileBytes':FS,'cpuIDs':sorted(os.sched_getaffinity(0)),'nativeStarted':False}
 print('SECOND_FLUSH_SOURCE_OFFLINE '+json.dumps(proof,sort_keys=True),flush=True)
def main():
 need(sys.flags.isolated and not sys.flags.optimize and sys.dont_write_bytecode,'isolated source child mode')
 need(len(sys.argv)==6 and sys.argv[1] in ('rising-sun-redbud','copper-beech'),'explicit one species')
 species=sys.argv[1];out=Path(sys.argv[2]);script=Path(sys.argv[3]);receipt=Path(sys.argv[4]);bundle=Path(sys.argv[5]);need(script==Path(__file__).resolve().parent/'replay_cercis_fagus_actual_f166_late_juvenile_coverage_source_dec29_v1.py' and not script.is_symlink() and hashlib.sha256(script.read_bytes()).hexdigest()==SHA and out.is_absolute() and not out.exists(),'exact source script and new output')
 need(receipt.is_file() and bundle.is_file(),'exact original anchor files')
 install()
 sys.path.insert(0,str(script.parent));sys.argv=[str(script),species,str(receipt),str(bundle),str(out),'--permit','ROOT_COORDINATED_CERCIS_FAGUS_LATE_JUVENILE_COVERAGE_SOURCE_ONLY'];runpy.run_path(str(script),run_name='__main__')
if __name__=='__main__':main()
