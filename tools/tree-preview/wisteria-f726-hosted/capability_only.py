"""Standalone capability-only proposal; no Blender executable or project input."""
import ctypes as ct, errno, json, os, platform, resource, subprocess, sys
from pathlib import Path
from tempfile import TemporaryDirectory
VA=7*2**30

def need(ok,msg):
    if not ok:raise RuntimeError(msg)

def _u64(v):return ct.c_uint64(v)

def _landlock_only_output(run):
    # Linux x86-64 syscall numbers validated against managed host architecture.
    # ABI 3 is required for TRUNCATE (including pre-existing file truncation).
    lib=ct.CDLL(None,use_errno=True);sy=lib.syscall;sy.restype=ct.c_long
    need(sy(444,ct.c_void_p(),ct.c_size_t(0),ct.c_uint32(1))>=3,"Landlock ABI3 unavailable")
    need(lib.prctl(38,1,0,0,0)==0,"Cannot set no-new-privileges")
    handled=(1<<1)|sum(1<<i for i in range(4,15))
    allowed=(1<<1)|(1<<4)|(1<<5)|(1<<7)|(1<<8)|(1<<13)|(1<<14)
    attr=_u64(handled)
    fd=sy(444,ct.byref(attr),ct.c_size_t(ct.sizeof(attr)),ct.c_uint32(0));need(fd>=0,"Cannot create read-only-source Landlock policy")
    class PathRule(ct.Structure):
        _pack_=1
        _fields_=[("rights",ct.c_uint64),("parent",ct.c_int)]
    d=os.open(run,os.O_PATH|os.O_DIRECTORY|os.O_CLOEXEC|os.O_NOFOLLOW)
    try:
        rule=PathRule(allowed,d)
        need(sy(445,ct.c_int(fd),ct.c_int(1),ct.byref(rule),ct.c_uint32(0))==0,"Cannot confine writes to isolated output directory")
        need(sy(446,ct.c_int(fd),ct.c_uint32(0))==0,"Cannot restrict native file writes")
    finally:os.close(d);os.close(fd)

def _block_network_and_metadata():
    lib=ct.CDLL("libseccomp.so.2",use_errno=True)
    lib.seccomp_init.restype=ct.c_void_p;lib.seccomp_init.argtypes=(ct.c_uint32,)
    lib.seccomp_syscall_resolve_name.argtypes=(ct.c_char_p,);lib.seccomp_syscall_resolve_name.restype=ct.c_int
    lib.seccomp_rule_add.argtypes=(ct.c_void_p,ct.c_uint32,ct.c_int,ct.c_uint)
    lib.seccomp_load.argtypes=(ct.c_void_p,);lib.seccomp_release.argtypes=(ct.c_void_p,)
    ctx=lib.seccomp_init(0x7fff0000);need(bool(ctx),"Cannot create seccomp policy")
    try:
        for s in ("socket","socketpair","connect","accept","accept4","bind","listen","sendto","sendmsg","sendmmsg",
                  "recvfrom","recvmsg","recvmmsg","io_uring_setup","mount","umount2","setns","unshare","ptrace",
                  "chmod","fchmod","fchmodat","chown","fchown","lchown","fchownat","utime","utimes","utimensat",
                  "futimesat","setxattr","lsetxattr","fsetxattr","removexattr","lremovexattr","fremovexattr"):
            n=lib.seccomp_syscall_resolve_name(s.encode())
            need(n>=0 and lib.seccomp_rule_add(ctx,0x50000|errno.EPERM,n,0)==0,"Cannot set required seccomp deny:"+s)
        need(lib.seccomp_load(ctx)==0,"Cannot load offline policy")
    finally:lib.seccomp_release(ctx)

def child_lock_reported(run,errfd):
    # Python Popen's own error pipe hides preexec exceptions. This separate,
    # bounded local pipe reports the failing mandatory step without changing it.
    step="limits.as"
    try:
        resource.setrlimit(resource.RLIMIT_AS,(VA,VA))
        step="limits.core"
        resource.setrlimit(resource.RLIMIT_CORE,(0,0))
        step="limits.fsize"
        resource.setrlimit(resource.RLIMIT_FSIZE,(42*2**20,42*2**20))
        step="landlock"
        _landlock_only_output(run)
        step="seccomp"
        _block_network_and_metadata()
    except BaseException as e:
        # Only fixed guard messages/class/errno, never permit/path/environment contents.
        detail=str(e) if isinstance(e,RuntimeError) else type(e).__name__
        number=e.errno if isinstance(e,OSError) else None
        line=f"{step}|{detail}|errno={number}".encode("ascii","backslashreplace")[:768]
        try:os.write(errfd,line)
        except OSError:pass
        raise
    finally:
        os.close(errfd)

def guarded_popen(command,run,env):
    readfd,errfd=os.pipe2(os.O_CLOEXEC|os.O_NONBLOCK)
    try:
        try:
            return subprocess.Popen(command,cwd=run,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                env=env,close_fds=True,pass_fds=(errfd,),start_new_session=True,preexec_fn=lambda:child_lock_reported(run,errfd))
        except subprocess.SubprocessError as e:
            try:detail=os.read(readfd,769).decode("ascii","replace")
            except BlockingIOError:detail=""
            raise RuntimeError("Preexec stopped before native exec: "+(detail or "guard diagnostic unavailable")) from e
    finally:
        os.close(errfd);os.close(readfd)
def main():
    need(platform.system()=="Linux" and platform.machine()=="x86_64","Linux x86-64 capability is required")
    lib=ct.CDLL(None,use_errno=True);lib.syscall.restype=ct.c_long
    ct.set_errno(0)
    abi=lib.syscall(444,ct.c_void_p(),ct.c_size_t(0),ct.c_uint32(1))
    print(json.dumps({"synthetic_only":True,"landlock_abi":abi,"landlock_probe_errno":ct.get_errno()}),flush=True)
    need(abi>=3,"Host or execution policy does not expose required ABI>=3")
    test='''import errno,json,os,resource,socket,sys
from pathlib import Path
guarded=Path(sys.argv[1])
assert guarded.read_bytes()==b'guard sentinel'
assert resource.getrlimit(resource.RLIMIT_AS)==(7*2**30,7*2**30)
assert resource.getrlimit(resource.RLIMIT_CORE)==(0,0)
assert resource.getrlimit(resource.RLIMIT_FSIZE)==(42*2**20,42*2**20)
r={}
for label,flags in (('outside_write',os.O_WRONLY),('outside_truncate',os.O_WRONLY|os.O_TRUNC)):
 try: fd=os.open(guarded,flags|os.O_NOFOLLOW)
 except OSError as e:
  assert e.errno in (errno.EACCES,errno.EPERM),e
  r[label]=e.errno
 else:
  os.close(fd);raise RuntimeError(label+' passed unexpectedly')
for family in (socket.AF_UNIX,socket.AF_INET):
 try: sock=socket.socket(family,socket.SOCK_STREAM)
 except OSError as e:
  assert e.errno==errno.EPERM,e
  r[family.name]=e.errno
 else:
  sock.close();raise RuntimeError('socket unexpectedly permitted')
Path('allowed-write').write_bytes(b'allowed')
print(json.dumps(dict(r,rlimits=True,source_read=True,isolated_write=True),sort_keys=True))
'''
    with TemporaryDirectory(prefix="wisteria-synthetic-only-") as d:
        root=Path(d);out=root/"only-output";out.mkdir(mode=0o700);protected=root/"outside-sentinel"
        protected.write_bytes(b"guard sentinel")
        child=guarded_popen([sys.executable,"-B","-c",test,str(protected)],out,{"PATH":"/usr/bin:/bin","HOME":str(out),"LANG":"C.UTF-8"})
        try:
            body,_=child.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            child.kill();child.wait();raise
        need(child.returncode==0 and len(body)<2048,"Required synthetic child did not pass: "+body[:1024].decode("utf-8","replace"))
        need(protected.read_bytes()==b"guard sentinel" and (out/"allowed-write").read_bytes()==b"allowed","Parent sentinel readback failed")
        print(body.decode("ascii").strip())
        print("PASS: isolated writes, read-only source, socket denial, and exact process limits; no native input.")
if __name__=="__main__":main()
