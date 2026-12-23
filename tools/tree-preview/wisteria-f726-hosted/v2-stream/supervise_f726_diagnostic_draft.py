"""Disarmed unless an independently approved EXTERNAL exact one-time permit is supplied.

A future root review must supply the actual permit and its SHA-256 only after
explicit f726 authorization. This source does not create a permit or run itself.
"""
import argparse
import contextlib
import ctypes as ct
import errno
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import selectors
import shutil
import signal
import subprocess
import time

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
RUNTIME="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
WORKER="164d7f63fed219341c0cc5970f8bf57920cefb4cc7c0dbd2311a60b35fcc8121"
STREAM="14c45ada1fbb4b4d408fc27283ef01677c3022e960c876a328cbf6ced8cc34c0"
WALKER="df4986d8cbe086c2b7d142c33235ad080e69e27166e4479de21864ab2b116e56"
SCOPE="one-wisteria-r10-f726-native-evaluated-capture-v2"
START_KIB=5_950_000
FLOOR_KIB=1_450_000
RSS_KIB=4_700_000
VA=7*2**30
RUN_MAX=210
OUTER_MAX=235
LOG_MAX=96*1024
FREE=1024**3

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

def filekey(path):
    s=path.stat();return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

def digest(p,ceiling,expected):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=ceiling,"Missing exact supervisor input")
    k=filekey(p)
    with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
    need(h==expected and filekey(p)==k,"Supervisor input bytes changed")
    return k

def mem():
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):return int(line.split()[1])
    raise RuntimeError("No trustworthy host headroom counter")

def rss(pid):
    p=Path(f"/proc/{pid}/status")
    try:
        for r in p.read_text().splitlines():
            if r.startswith("VmRSS:"):return int(r.split()[1])
    except ProcessLookupError:return 0
    except FileNotFoundError:return 0
    return 0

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

def authorized(p,expected,local):
    need(expected and len(expected)==64 and p.is_file() and not p.is_symlink() and p.stat().st_size<=8192,
         "UNARMED: no independently approved exact one-time f726 permit")
    raw=p.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==expected,"UNARMED: approval permit digest does not match")
    def uniq(pp):
        d={}
        for k,v in pp:
            need(k not in d,"Duplicate permit field");d[k]=v
        return d
    c=json.loads(raw,object_pairs_hook=uniq)
    keys={"scope","frame","expires_epoch","approval_reference","runtime","master","scratch_root","output",
          "roles","hide","camera","seeds","fibre_folder"}
    need(set(c)==keys and c["scope"]==SCOPE and c["frame"]==726 and type(c["expires_epoch"]) is int
         and time.time()<c["expires_epoch"]<=time.time()+900 and isinstance(c["approval_reference"],str)
         and 1<=len(c["approval_reference"])<=160,"UNARMED: wrong scope/frame, approval reference, or expiration")
    root=Path(c["scratch_root"]);out=Path(c["output"]);run=out.parent
    need(root.is_absolute() and root.is_dir() and root==root.resolve() and local.is_relative_to(root)
         and run.parent==root and not run.exists() and not run.is_symlink()
         and out.name=="Wisteria-R10-f726-exact-source.zip","Output must be a new isolated managed scratch directory")
    for k in ("runtime","master","roles","hide","camera","seeds","fibre_folder"):
        q=Path(c[k]);need(q.is_absolute() and q==q.resolve() and q.exists() and not q.is_symlink()
                               and not q.is_relative_to(run),"Input unsafe or in writable output scope: "+k)
    return c,root,out

def main(argv=None):
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--permit",type=Path,required=True)
    arg.add_argument("--independently-approved-permit-sha256",required=True)
    a=arg.parse_args(argv);here=Path(__file__).resolve().parent
    need(a.permit.is_file() and not a.permit.is_symlink(),"UNARMED: exact permit not present")
    permit=a.permit.resolve(strict=True)
    # Nothing creates output or starts Blender before the verified permit AND source checks.
    need(platform.system()=="Linux" and platform.machine()=="x86_64","Exact x86-64 isolation is unavailable")
    c,root,out=authorized(permit,a.independently_approved_permit_sha256,here)
    work=here/"native_f726_once.py"; codec=here/"f726_component_stream.py"
    digest(work,48*1024,WORKER);digest(codec,48*1024,STREAM)
    walk=here.parent/"v2-admission/walk_f726_original_scene_v2.py"
    digest(walk,48*1024,WALKER)
    wbytes=walk.read_bytes()
    need(hashlib.sha256(wbytes).hexdigest()==WALKER,"Pinned v2 walker changed during review")
    wk={"__name__":"wisteria_f726_supervised_input_review","__file__":str(walk)}
    exec(compile(wbytes,str(walk),"exec"),wk)
    pre,_,__,___,____=wk["verify_inputs"](
        role_path=c["roles"],seed_path=c["seeds"],camera=c["camera"],hide=c["hide"],
        fibre_folder=c["fibre_folder"],preflight=str(here.parent/"v2-admission/admit_f726_whole_bloom_v2.py"))
    camera=pre["read_pinned"](c["camera"],wk["CAMERA_PIN"],1457)
    expected_identity=dict(
        source_sha256=MASTER,scene=camera["scene"],mode="VIEWPORT",source_roster_sha256=wk["ROLE"],
        source_hide_sha256=wk["HIDE"],source_camera_sha256=wk["CAMERA_PIN"],
        authored_fibre_source_sha256=wk["FIBRE"],original_carrier_proof_sha256=wk["CARRIER"],
        camera=dict(owning_scene_camera=camera["original_camera"],inspection_camera=camera["original_camera"],
                    world=camera["matching_evaluated_f832_world_reference"],
                    projection=camera["matching_evaluated_f832_projection_reference"],raster=camera["stored_raster"]))
    master=Path(c["master"]);runtime=Path(c["runtime"])
    before=digest(master,104719949,MASTER)
    need(before[2]==104719949,"Wrong original master size")
    runtime_before=digest(runtime,300*2**20,RUNTIME)
    need(mem()>=START_KIB and shutil.disk_usage(root).free>=FREE,"Fresh minimum memory/disk headroom unavailable")
    run=out.parent;run.mkdir(mode=0o700)
    temp=run/"tmp";temp.mkdir(mode=0o700)
    partial=out.with_suffix(out.suffix+".partial")
    p=None; phase=None; count=0; maxrss=0; low=mem();buf=bytearray()
    try:
        # The one-shot path is consumed by exclusive directory creation. A
        # successful or failed review cannot reuse the same grant output path.
        start=time.monotonic();deadline=start+RUN_MAX;outer=start+OUTER_MAX
        need(low>=START_KIB and time.time()<c["expires_epoch"],"Fresh run admission changed")
        env={"PATH":"/usr/bin:/bin","LANG":"C.UTF-8","HOME":str(run),"TMPDIR":str(temp),
             "XDG_CACHE_HOME":str(run),"XDG_CONFIG_HOME":str(run),"BLENDER_USER_CONFIG":str(run),
             "F726_NATIVE_SUPERVISOR":"f726-wisteria-v2-armed","F726_PERMIT_SHA256":a.independently_approved_permit_sha256}
        p=guarded_popen([str(runtime),"--background","--factory-startup","--disable-autoexec","--threads","2",
                            "--python-exit-code","17","--python",str(work),"--",str(permit),str(deadline)],run,env)
        with selectors.DefaultSelector() as sel:
            sel.register(p.stdout,selectors.EVENT_READ)
            while sel.get_map():
                need(time.monotonic()<outer,"Absolute supervised f726 time cap")
                now=mem();r=rss(p.pid);low=min(low,now);maxrss=max(maxrss,r)
                need(low>=FLOOR_KIB and maxrss<=RSS_KIB,"Managed f726 memory hard floor/RSS cap")
                for key,_ in sel.select(0.15):
                    b=os.read(key.fd,8192)
                    if not b:
                        sel.unregister(key.fileobj);continue
                    count+=len(b);need(count<=LOG_MAX,"Native diagnostic cap")
                    buf.extend(b)
                    while b"\n" in buf:
                        i=buf.index(10);line=bytes(buf[:i]);del buf[:i+1]
                        if line.startswith(b'{"'):
                            v=json.loads(line)
                            if v.get("phase")=="f726_archive_candidate":
                                need(phase is None,"Multiple f726 candidate outputs");phase=v
                        print(line.decode("utf8","replace"),flush=True)
        need(p.wait(timeout=max(.15,outer-time.monotonic()))==0 and phase is not None,"Native admission held or produced no candidate")
        need(time.monotonic()<outer and filekey(runtime)==runtime_before and filekey(master)==before,
             "Signed runtime, source stat or remaining supervised time changed")
        need(digest(master,104719949,MASTER)==before,"Original post-run readback failed")
        need(not out.exists() and not out.is_symlink(),"Archive final destination already exists")
        digest(partial,42*2**20,phase["archive_sha256"])
        # Audit parent side, independently of the in-Blender ZIP digest.
        body=codec.read_bytes()
        need(hashlib.sha256(body).hexdigest()==STREAM,"Archive auditor changed")
        mod={"__name__":"f726_independent_archive_review","__file__":str(codec)}
        exec(compile(body,str(codec),"exec"),mod)
        need(all(phase["identity"].get(k)==v for k,v in expected_identity.items()),"Independent exact source/camera identity drift")
        proof=mod["audit"](partial,outer,expected_identity)
        need(all(phase[k]==v for k,v in proof.items()) and time.monotonic()<outer,"Independent verification differs or timed out")
        os.link(partial,out,follow_symlinks=False)
        print(json.dumps(dict(status="exact f726 capture; not a render",sha256=phase["archive_sha256"],
                              maximum_rss_kib=maxrss,minimum_host_kib=low,**proof),sort_keys=True),flush=True)
    finally:
        if p is not None and p.poll() is None:
            with contextlib.suppress(ProcessLookupError):os.killpg(p.pid,signal.SIGKILL)
            with contextlib.suppress(subprocess.TimeoutExpired):p.wait(timeout=4)
        partial.unlink(missing_ok=True)

if __name__=="__main__":
    main()

