"""One bounded native reopen/finish + OIDN proof; never run a master."""
import ctypes as C
import errno, hashlib, json, os, re, resource, signal, subprocess, sys, time
from pathlib import Path

BIN=Path("/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender")
BIN_SHA="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
OIDN={'libOpenImageDenoise.so.2.3.0': '008de166cfbaa56740891569fb61b22c8561aa8ff2ef9ec603647b54e13c2be8', 'libOpenImageDenoise_core.so.2.3.0': '09b308ca836ffc8dfc8500cc72702d147ed161da587ac6934c7dff94f5d1db64', 'libOpenImageDenoise_device_cpu.so.2.3.0': '5ef78fa226bddb5c961f345cea7581aaa53807e4c7dbad9950dcd30e57a28d3c'}
RSS_KIB=2621440
MIN_GO=5500000
HOST_FLOOR=1500000
AS=5*2**30
MAX_FILE=128*2**20
FS={"finish_maple.py"}
V4=Path("/workspace/shared/maple-v4-native-crown-dec23/Maple-Through-Its-Years-Native.blend")
V4_SHA="f841eb1d308f0e8efd068b33db32a73961bcd6cd7500ed42cfb6d821cf19b4e8"
def must(ok,why):
    if not ok:raise ValueError(why)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def host():
    with open("/proc/meminfo",encoding="ascii") as f:
        return int(next(l.split()[1] for l in f if l.startswith("MemAvailable:")))
def no_network_2cpu(cpu):
    # No inherited network descriptors; socket creation is refused before original
    # process executes. Exit fail-closed if library, rule, or affinity unavailable.
    os.sched_setaffinity(0,cpu)
    resource.setrlimit(resource.RLIMIT_AS,(AS,AS))
    resource.setrlimit(resource.RLIMIT_FSIZE,(MAX_FILE,MAX_FILE))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    n=C.CDLL("libseccomp.so.2",use_errno=True)
    n.seccomp_init.argtypes=[C.c_uint32];n.seccomp_init.restype=C.c_void_p
    n.seccomp_syscall_resolve_name.argtypes=[C.c_char_p];n.seccomp_syscall_resolve_name.restype=C.c_int
    n.seccomp_rule_add.argtypes=[C.c_void_p,C.c_uint32,C.c_int,C.c_uint]
    n.seccomp_load.argtypes=[C.c_void_p]
    n.seccomp_release.argtypes=[C.c_void_p]
    ctx=n.seccomp_init(0x7fff0000)
    if not ctx:raise OSError("seccomp init")
    try:
        for call in (b"socket",b"socketpair",b"connect",b"bind",b"listen",b"accept",b"accept4",
                     b"io_uring_setup",b"bpf"):
            syscall=n.seccomp_syscall_resolve_name(call)
            if syscall<0 or n.seccomp_rule_add(ctx,0x00050000|errno.EPERM,syscall,0)!=0:
                raise OSError("seccomp rule")
        if n.seccomp_load(ctx)!=0:raise OSError("seccomp load")
    finally:n.seccomp_release(ctx)
def launch(src,receipt,approve,out,mode):
    must(re.fullmatch(r"[0-9a-f]{64}",approve) and receipt.stat().st_size<=8192 and sha(receipt)==approve,
         "NO_INDEPENDENT_APPROVED_RECEIPT")
    info=json.loads(receipt.read_bytes())
    must(info["scope"]=="maple-native-v4-finish-one-proof-habitat-cap-r3" and info["mode"]==mode=="finish-summer-review-r3",
         "unapproved mode")
    must(info["blender_sha256"]==BIN_SHA and sha(BIN)==BIN_SHA,"official Blender pin")
    runtime=BIN.parent/"lib"
    must(info["official_oidn_cpu_lib_sha256"]==OIDN and
         all((runtime/a).is_file() and not (runtime/a).is_symlink() and sha(runtime/a)==h
             for a,h in OIDN.items()),"official OIDN CPU components")
    must((runtime/"libOpenImageDenoise.so.2").resolve(strict=True)==runtime/"libOpenImageDenoise.so.2.3.0",
        "official CPU linked OIDN pin")
    must(info["rss_kib"]==RSS_KIB and info["threads"]==2 and set(info["inputs"])==FS,"caps/pin manifest")
    must(src.is_dir() and not src.is_symlink() and out.parent.is_dir() and not out.exists() and not out.is_symlink(),"new output only")
    for f,h in info["inputs"].items():
        q=src/f
        must(q.is_file() and not q.is_symlink() and re.fullmatch(r"[0-9a-f]{64}",h) and sha(q)==h,"exact input pin")
    must(V4.is_file() and not V4.is_symlink() and V4.stat().st_size==6760127 and info["source_sha256"]==V4_SHA and sha(V4)==V4_SHA,"immutable V4 author scene")
    cpu=sorted(os.sched_getaffinity(0))[:2]
    must(len(cpu)==2 and host()>=MIN_GO,"host preflight")
    out.mkdir(mode=0o700);home=out/"isolated-home";home.mkdir(mode=0o700)
    env={"PATH":"/usr/bin:/bin","HOME":str(home),"XDG_CONFIG_HOME":str(home),
         "BLENDER_USER_CONFIG":str(home),"BLENDER_USER_SCRIPTS":str(home),"TMPDIR":str(home),
         "LANG":"C.UTF-8","OMP_NUM_THREADS":"2","OPENBLAS_NUM_THREADS":"2","MKL_NUM_THREADS":"2"}
    argv=[str(BIN),"-b","--factory-startup","--disable-autoexec","-t","2","--python-exit-code","17",
          "--python",str(src/"finish_maple.py"),"--",str(V4),str(out)]
    max_s=155
    began=time.monotonic();rss=0;minimum=host();stop=None
    last_progress=0;last_change=began
    with (out/"author-private.log").open("xb") as log:
        sp=subprocess.Popen(argv,env=env,cwd=out,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,
                            start_new_session=True,close_fds=True,preexec_fn=lambda:no_network_2cpu(cpu))
        while sp.poll() is None:
            now=time.monotonic()
            try:
                status=Path(f"/proc/{sp.pid}/status").read_text()
                cur=[int(x.split()[1]) for x in status.splitlines() if x.startswith(("VmHWM:","VmRSS:"))]
                if cur:rss=max(rss,max(cur))
            except FileNotFoundError:pass
            minimum=min(minimum,host());ls=log.tell()
            if ls!=last_progress:last_progress,last_change=ls,now
            if rss>RSS_KIB:stop="RSS_CAP"
            elif minimum<HOST_FLOOR:stop="HOST_RESERVE"
            elif now-began>max_s:stop="HARD_TIMEOUT"
            elif now-last_change>115:stop="NO_PROGRESS"
            elif ls>4*2**20:stop="LOG_CAP"
            if stop:
                try:os.killpg(sp.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                break
            time.sleep(.18)
        rc=sp.wait()
    unchanged=sha(V4)==V4_SHA and all(sha(src/p)==h for p,h in info["inputs"].items()) and sha(BIN)==BIN_SHA and all(sha(runtime/a)==h for a,h in OIDN.items())
    print(json.dumps({"mode":mode,"rc":rc,"HOLD":stop,"peak_rss_kib":rss,"min_host_kib":minimum,
                      "seconds":round(time.monotonic()-began,3),"inputs_unchanged":unchanged},sort_keys=True))
    must(rc==0 and not stop and unchanged,"NATIVE_AUTHOR_HOLD")
    names=["Maple-Through-Its-Years-Final-Garden.blend","Maple-Final-Garden-f484.png"]
    for q in names:
        p=out/q
        must(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=MAX_FILE,"missing output")
        print(q,p.stat().st_size,sha(p))
if __name__=="__main__":
    if len(sys.argv)!=6:raise SystemExit("SOURCE APPROVED_JSON IMMUTABLE_SHA NEW_OUTPUT MODE")
    launch(Path(sys.argv[1]).resolve(strict=True),Path(sys.argv[2]).resolve(strict=True),sys.argv[3],
           Path(sys.argv[4]).absolute(),sys.argv[5])
