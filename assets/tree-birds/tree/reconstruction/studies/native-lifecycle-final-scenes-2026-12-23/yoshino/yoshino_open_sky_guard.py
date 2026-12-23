#!/usr/bin/env python3
"""Yoshino native-production only. Pinned source, two CPUs and offline guarded execution.
No original files or gates are changed. No retries. Do not invocation without coordinated approval.
"""
import argparse,ctypes as C,errno,hashlib,json,os,re,resource,selectors,shutil,signal,socket,stat,struct,subprocess,sys,time
from pathlib import Path

RUNTIME=Path("/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64")
BINS={
 "blender":(149268904,"23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"),
 "lib/libOpenImageDenoise.so.2.3.0":(115272,"008de166cfbaa56740891569fb61b22c8561aa8ff2ef9ec603647b54e13c2be8"),
 "lib/libOpenImageDenoise_core.so.2.3.0":(46988104,"09b308ca836ffc8dfc8500cc72702d147ed161da587ac6934c7dff94f5d1db64"),
 "lib/libOpenImageDenoise_device_cpu.so.2.3.0":(527928,"5ef78fa226bddb5c961f345cea7581aaa53807e4c7dbad9950dcd30e57a28d3c"),
}
NATIVE_SHA=BINS["blender"][1]
SCRIPT="yoshino_open_sky.py"
SOURCE_PIN=(16459,"519cd77dcfbd6f7e1d4cc3d0f08db04f15471b146f669bc25864e9d4caa5d47f")
PARENT_PIN=(13835426,"04e5c04c32d94966ad3c625e76d1721eca5401344bffda96653df6a5fa4eeb0f")
PARENT_ORDER_SHA="39761ee2e3b2435489f9023b2f7650ac6a912708021bb007400574af66f217b7"
PARENT_NAME="Yoshino-One-Root-Many-Springs-Garden-Light.blend"
EDIT_NAME="Yoshino-One-Root-Many-Springs-Open-Sky.blend"
MODE_TOKEN={"author":"yoshino-open-sky-v3-only","proof":"yoshino-open-sky-v3-only","film":"yoshino-open-sky-v3-film-after-art-review"}
STAMP="anuxeve.yoshino.open-sky-native-slot.v3"
FRAME_FILE="Yoshino-Open-Sky-Native-Frames.json"
AS={"author":5*1024**3,"proof":6*1024**3,"film":6*1024**3}
FILES={"author":90_000_000,"proof":4_000_000,"film":4_000_000}
WALL={"author":210,"proof":120,"film":330}
FPS=16
W,H=384,682
PROOF_F=510
FRAMES=tuple(f for n,lo,hi in ((72,1,400),(36,401,508),(18,509,526),(42,527,658),(48,659,793),(36,794,865),(36,866,960))
             for f in (lo+round((hi-lo)*i/(n-1)) for i in range(n)))
assert len(FRAMES)==288 and all(a<b for a,b in zip(FRAMES,FRAMES[1:]))
RSS_EARLY_KIB=2368*1024
RAW_LIMIT=16*1024**2
HEAD_LIMIT=12*1024
TAIL_LIMIT=64*1024
PREFIXES=(b"YOSHINO_GUARD_EXEC",b"YOSHINO_NATIVE_WOOD_READY",b"YOSHINO_NATIVE_SCENE_PRE_SAVE",b"YOSHINO_NATIVE_EDITABLE_SAVED",b"YOSHINO_NATIVE_NEW_VARIANT_BEAUTY")
def need(x,m):
    if not x:raise RuntimeError(m)
def hex_ok(x):
    return isinstance(x,str) and bool(re.fullmatch(r"[0-9a-f]{64}",x))
def sha(x):
    with Path(x).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def bite(p,n,s):
    need(p.is_file() and not p.is_symlink() and p.stat().st_size==n and sha(p)==s,"Pin mismatch: "+p.name)
def no_network():
    # Loaded once in the exec child, before any Blender native code runs.
    # Block all address families and io_uring equivalents; launch with no inherited sockets.
    lib=C.CDLL("libseccomp.so.2",use_errno=True); libc=C.CDLL(None,use_errno=True)
    libc.prctl.argtypes=[C.c_int,C.c_ulong,C.c_ulong,C.c_ulong,C.c_ulong]
    libc.prctl.restype=C.c_int
    need(libc.prctl(38,1,0,0,0)==0,"PR_SET_NO_NEW_PRIVS not available")
    lib.seccomp_init.argtypes=[C.c_uint32];lib.seccomp_init.restype=C.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes=[C.c_char_p];lib.seccomp_syscall_resolve_name.restype=C.c_int
    # seccomp_rule_add has varargs; no comparison arguments are passed.
    lib.seccomp_rule_add.argtypes=[C.c_void_p,C.c_uint32,C.c_int,C.c_uint]
    lib.seccomp_rule_add.restype=C.c_int
    lib.seccomp_load.argtypes=[C.c_void_p];lib.seccomp_load.restype=C.c_int
    lib.seccomp_release.argtypes=[C.c_void_p];lib.seccomp_release.restype=None
    names=("socket","socketpair","connect","bind","listen","accept","accept4","sendto","sendmsg","sendmmsg","recvfrom",
      "recvmsg","recvmmsg","getpeername","getsockname","shutdown","setsockopt","getsockopt",
      "io_uring_setup","io_uring_enter","io_uring_register")
    ctx=lib.seccomp_init(0x7fff0000);need(ctx,"seccomp filter unavailable")
    try:
        for n in names:
            sn=lib.seccomp_syscall_resolve_name(n.encode())
            need(sn>=0 and lib.seccomp_rule_add(ctx,0x00050000|errno.EPERM,sn,0)==0,"seccomp deny rule unavailable: "+n)
        need(lib.seccomp_load(ctx)==0,"network seccomp install failed")
    finally:lib.seccomp_release(ctx)
    for family in (socket.AF_INET,socket.AF_INET6,socket.AF_UNIX):
        try:
            with socket.socket(family,socket.SOCK_STREAM): pass
        except OSError as x:
            need(x.errno==errno.EPERM,"seccomp socket proof not EPERM")
        else:raise RuntimeError("seccomp proof admitted a socket")
    return len(names)
def child(cpu,mode,cmd,probe=False):
    need(mode in AS and len(set(cpu))==2 and set(cpu)<=os.sched_getaffinity(0),"wrong child CPU topology")
    os.sched_setaffinity(0,cpu)
    for k,n in [(resource.RLIMIT_CORE,0),(resource.RLIMIT_AS,AS[mode]),(resource.RLIMIT_FSIZE,FILES[mode]),(resource.RLIMIT_NOFILE,256)]:
        resource.setrlimit(k,(n,n))
        need(resource.getrlimit(k)==(n,n),"resource limit not installed")
    n=no_network()
    guard={"cpus":sorted(os.sched_getaffinity(0)),"mode":mode,"address_space_bytes":AS[mode],"per_file_bytes":FILES[mode],
           "network_seccomp_deny_rules":n,"socket_eperm_proofs":3,"no_new_privileges":True}
    print("YOSHINO_GUARD_EXEC "+json.dumps(guard,separators=(",",":")),flush=True)
    if probe:return
    need(cmd and cmd[0]==str(RUNTIME/"blender") and sha(Path(cmd[0]))==NATIVE_SHA,"exec outside pinned Blender blocked")
    os.execve(cmd[0],cmd,os.environ)
def from_pct(p):
    try:s=Path(f"/proc/{p}/status").read_text()
    except (FileNotFoundError,ProcessLookupError):return (0,0)
    def q(k):
        x=re.search(r"^"+k+r":\s+(\d+)\s+kB$",s,re.M);return int(x.group(1)) if x else 0
    return q("VmRSS"),q("VmHWM")
def sample_rss(pid):
    seen=set();walk=[pid];rss=0;hwm=0
    while walk:
        t=walk.pop()
        if t in seen:continue
        seen.add(t)
        a,b=from_pct(t);rss+=a;hwm+=b
        try:
            p=Path(f"/proc/{t}/task/{t}/children");walk.extend(int(i) for i in p.read_text().split())
        except (FileNotFoundError,ProcessLookupError):pass
    return max(rss,hwm)
def stop(p):
    # Only the exact owned process group created with start_new_session.
    try:os.killpg(p.pid,signal.SIGTERM)
    except ProcessLookupError:pass
    try:p.wait(timeout=3)
    except subprocess.TimeoutExpired:
        try:os.killpg(p.pid,signal.SIGKILL)
        except ProcessLookupError:pass
        p.wait(timeout=4)
class NativeLog:
    def __init__(self):
        self.head=bytearray();self.tail=bytearray();self.partial=bytearray();self.n=0
        self.guard=None;self.artist=None;self.shots=[];self.long_line=False
    def feed(self,b):
        self.n+=len(b)
        self.head.extend(b[:max(0,HEAD_LIMIT-len(self.head))])
        self.tail.extend(b)
        if len(self.tail)>TAIL_LIMIT:del self.tail[:-TAIL_LIMIT]
        for i,c in enumerate(b.split(b"\n")):
            if i>0:
                if not self.long_line:self.parse(bytes(self.partial))
                self.partial.clear();self.long_line=False
            if self.long_line:continue
            if len(self.partial)+len(c)>10000:self.long_line=True;self.partial.clear()
            else:self.partial.extend(c)
        need(self.n<=RAW_LIMIT,"Native raw-log hard limit exceeded")
    def parse(self,b):
        if b.startswith(PREFIXES[0]+b" "):
            self.guard=json.loads(b.split(b" ",1)[1])
            print("Yoshino guarded Blender started: two CPUs, network blocked.",flush=True)
        elif b.startswith(PREFIXES[1]):
            print("Yoshino original-wood shape keys staged.",flush=True)
        elif b.startswith(PREFIXES[3]+b" "):
            parts=b.split();need(len(parts)==3,"invalid author save receipt")
            self.artist=(int(parts[1]),parts[2].decode("ascii"))
            print("Yoshino native editable saved; verifying exact bytes.",flush=True)
        elif b.startswith(PREFIXES[4]+b" "):
            q=json.loads(b.split(b" ",1)[1]);self.shots.append(q["frame"])
            print("Yoshino native beauty PNG: f"+str(q["frame"]),flush=True)
    def save(self,p):
        with p.open("xb") as f:
            f.write(f"Raw bytes observed: {self.n}; first/last slices bounded independently.\n".encode())
            if self.n<=TAIL_LIMIT:f.write(self.tail)
            else:f.write(bytes(self.head)+b"\n\n[bounded middle omitted]\n\n"+bytes(self.tail))
def envdir(work):
    sub={}
    for key,child in {"HOME":"home","TMPDIR":"tmp","XDG_CACHE_HOME":"cache","XDG_CONFIG_HOME":"config",
                      "XDG_DATA_HOME":"data","BLENDER_USER_CONFIG":"blender-user-config",
                      "BLENDER_USER_SCRIPTS":"blender-user-scripts"}.items():
        d=work/child;d.mkdir(mode=0o700);sub[key]=str(d)
    return dict(PATH="/usr/bin:/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",TZ="UTC",PYTHONNOUSERSITE="1",
                PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="2",MKL_NUM_THREADS="1",MALLOC_ARENA_MAX="2",**sub)
def run(cmd,mode,work):
    cpus=sorted(os.sched_getaffinity(0))[:2]
    need(len(cpus)==2,"two CPUs not available")
    launch=[str(Path(sys.executable).resolve()),"-I",str(Path(__file__).resolve()),"--_guarded-child",mode,",".join(map(str,cpus))]+cmd
    e=envdir(work);lg=NativeLog();elapsed=0.;rss=0;fail=None
    t=time.monotonic()
    p=subprocess.Popen(launch,env=e,cwd=work,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                       close_fds=True,start_new_session=True)
    with selectors.DefaultSelector() as sel:
        sel.register(p.stdout,selectors.EVENT_READ);os.set_blocking(p.stdout.fileno(),False)
        eof=False
        try:
            while not eof or p.poll() is None:
                elapsed=time.monotonic()-t
                rss=max(rss,sample_rss(p.pid))
                if rss>RSS_EARLY_KIB:raise RuntimeError(f"Conservative RSS stop {rss} KiB; no retry")
                if elapsed>WALL[mode]:raise RuntimeError("Native wall limit; no retry")
                if not eof:
                    for key,_ in sel.select(timeout=.08):
                        try:z=os.read(key.fd,32768)
                        except BlockingIOError:continue
                        if z:lg.feed(z)
                        else:sel.unregister(key.fileobj);eof=True
                elif p.poll() is None:time.sleep(.045)
            if lg.partial and not lg.long_line:lg.parse(bytes(lg.partial))
        except BaseException as ex:
            fail=ex;stop(p)
        finally:
            lg.save(work/"native-bounded-private.log")
    if fail is not None:raise fail
    need(p.returncode==0 and lg.guard is not None,"Native process failed or did not report effective guards; see bounded private log")
    need(lg.guard["cpus"]==cpus and lg.guard["address_space_bytes"]==AS[mode] and lg.guard["network_seccomp_deny_rules"]==21
         and lg.guard["per_file_bytes"]==FILES[mode] and lg.guard["socket_eperm_proofs"]==3,"Unexpected exec guard receipt")
    return lg,round(time.monotonic()-t,3),rss
def path_dir(d,empty=False):
    need(d.is_dir() and not d.is_symlink(),"Required real directory")
    q=d.resolve(strict=True)
    need(not empty or not list(q.iterdir()),"Expected entirely fresh directory: "+q.name)
    return q
def safe_file(p):
    need(p and p.is_file() and not p.is_symlink() and stat.S_ISREG(p.stat().st_mode),"Expected real file")
    return p.resolve(strict=True)
def file_id(x):return (x.stat().st_size,sha(x))
def runtime():
    r=RUNTIME.resolve(strict=True);need(r==RUNTIME and r.is_dir(),"exact official runtime root")
    for name,(n,h) in BINS.items():bite(r/name,n,h)
    p=r/"lib"
    for name in ("libOpenImageDenoise.so","libOpenImageDenoise.so.2"):
        q=p/name
        need(q.is_symlink() and q.resolve(strict=True)==p/"libOpenImageDenoise.so.2.3.0","exact official OIDN loader alias")
    return r/"blender"
def known_receipt(p,h):
    p=safe_file(p);need(hex_ok(h) and 100<p.stat().st_size<96*1024 and sha(p)==h,"independent guarded receipt pin")
    return p,json.loads(p.read_bytes())
def prior_author(p,src):
    p,j=known_receipt(p,PARENT_ORDER_SHA)
    need(j["mode"]=="author" and j["result"]=="success" and j["source_unchanged"] is True and
         j["outputs"][PARENT_NAME]=={"bytes":PARENT_PIN[0],"sha256":PARENT_PIN[1]} and src.name==PARENT_NAME,"wrong V2b parent author receipt")
    return p
def author_receipt(p,h,src,variant):
    p,j=known_receipt(p,h)
    need(j["schema"]==STAMP and j["mode"]=="author" and j["result"]=="success" and
         j["native_binary_sha256"]==NATIVE_SHA and j["source_script_sha256"]==SOURCE_PIN[1] and
         j["outputs"][EDIT_NAME]=={"bytes":src.stat().st_size,"sha256":variant},"author receipt does not match exact variant")
    return p
def proof_receipt(p,h,root_pin):
    p,j=known_receipt(p,h)
    need(j["schema"]==STAMP and j["mode"]=="proof" and j["result"]=="success" and j["editable_sha256"]==root_pin and
         j["native_binary_sha256"]==NATIVE_SHA and j["source_script_sha256"]==SOURCE_PIN[1] and j["frames"]==[PROOF_F] and
         "Yoshino-Open-Sky-Proof-f0510.png" in j["outputs"],"official one-frame art proof first")
    return p
def validate_frames(out,mode,variant,items,trace):
    names={i:(f"Yoshino-Open-Sky-Proof-f{f:04d}.png" if i<0 else f"Yoshino-Open-Sky-{i:04d}.png") for i,f in items}
    p=safe_file(out/FRAME_FILE)
    need({x.name for x in out.iterdir()}==set(names.values())|{p.name} and tuple(trace)==tuple(f for i,f in items),"wrong exact native frame set")
    j=json.loads(p.read_bytes())
    need(j["schema"]=="anuxeve.yoshino.open-sky-frames.v3" and j["mode"]==mode and j["editable_sha256"]==variant and
         j["owner_source_unchanged"] is True and j["denoiser"]=="OPENIMAGEDENOISE" and j["samples"]==16 and
         (j["width"],j["height"],j["frame_rate"])==(W,H,FPS) and [(a["film_index"],a["frame"]) for a in j["frames"]]==items,"native witness inconsistent")
    ans={}
    for a in j["frames"]:
        i=a["film_index"];f=a["frame"];fn=names[i]
        cam=("Yoshino III | A living corymb" if i>=0 and 509<=f<=526 else "Yoshino II | Rooted garden perspective")
        need(a["camera"]==cam and a["file"]==fn,"wrong actual native camera or file")
        q=safe_file(out/fn);b,h=file_id(q)
        with q.open("rb") as file:d=file.read(24)
        need(1024<b<4_000_000 and b==a["bytes"] and h==a["sha256"] and d[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack_from(">II",d,16)==(W,H),"invalid hashed native PNG")
        ans[q.name]={"bytes":b,"sha256":h}
    b,h=file_id(p);ans[p.name]={"bytes":b,"sha256":h}
    return ans
def main():
    if len(sys.argv)>=4 and sys.argv[1]=="--_guarded-child":
        child([int(v) for v in sys.argv[3].split(",")],sys.argv[2],sys.argv[4:],probe=False)
        return
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root-approved-slot",required=True)
    p.add_argument("--mode",choices=tuple(AS),required=True)
    for k in ("stage","out","state","blend","author-receipt"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--sha",required=True);p.add_argument("--author-receipt-sha")
    p.add_argument("--proof-receipt",type=Path);p.add_argument("--proof-receipt-sha")
    p.add_argument("--start",type=int,default=0);p.add_argument("--count",type=int,default=0)
    a=p.parse_args()
    need(a.root_approved_slot==MODE_TOKEN[a.mode],"only the separately authorized native slot")
    need(a.mode=="film" or (a.start,a.count)==(0,0),"no extra proof or author frames")
    stage=path_dir(a.stage);out=path_dir(a.out,True);work=path_dir(a.state,True)
    ds=(stage,out,work);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(ds) for y in ds[i+1:]),
      "source stage, native output and guarded state are disjoint")
    need(shutil.disk_usage(out).free>=450*1024**2 and shutil.disk_usage(work).free>=100*1024**2,"native fresh space floor")
    need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2,
      "new additive render lane requires 6 GiB free host")
    exe=runtime();src=safe_file(a.blend);unit=stage/SCRIPT;pins={unit:SOURCE_PIN};items=[]
    if a.mode=="author":
        need(a.sha==PARENT_PIN[1] and a.author_receipt_sha is None and a.proof_receipt is None and a.proof_receipt_sha is None,
             "additive optics author must open only exact V2b")
        q=prior_author(a.author_receipt,src);pins[src]=PARENT_PIN;pins[q]=(q.stat().st_size,PARENT_ORDER_SHA)
    else:
        need(src.name==EDIT_NAME and hex_ok(a.sha) and sha(src)==a.sha,"official native accepts only exact Open Sky editable")
        q=author_receipt(a.author_receipt,a.author_receipt_sha,src,a.sha);pins[src]=(src.stat().st_size,a.sha);pins[q]=(q.stat().st_size,a.author_receipt_sha)
        if a.mode=="proof":
            need(a.proof_receipt is None and a.proof_receipt_sha is None,"single independent f510 proof only")
            items=[(-1,PROOF_F)]
        else:
            need(0<=a.start<len(FRAMES) and 1<=a.count<=8 and a.start+a.count<=len(FRAMES),"film owns at most eight exact native frames")
            q=proof_receipt(a.proof_receipt,a.proof_receipt_sha,a.sha);pins[q]=(q.stat().st_size,a.proof_receipt_sha)
            items=[(j,FRAMES[j]) for j in range(a.start,a.start+a.count)]
    need(all(out not in q.parents and work not in q.parents for q in pins),"only fresh outputs, never underlying sources")
    for q,(n,h) in pins.items():bite(q,n,h)
    cmd=[str(exe),"--background","--factory-startup","--disable-autoexec","-t","2",str(src),"--python-exit-code","17","--python",str(unit),"--",
         "--mode",a.mode,"--out",str(out),"--sha",a.sha,"--start",str(a.start),"--count",str(a.count)]
    fail=None
    try:lg,elapsed,rss=run(cmd,a.mode,work)
    except BaseException as e:fail=e
    for q,(n,h) in pins.items():bite(q,n,h)
    runtime()
    if fail is not None:raise fail
    if a.mode=="author":
        q=safe_file(out/EDIT_NAME);b,h=file_id(q)
        need({x.name for x in out.iterdir()}=={EDIT_NAME} and lg.artist==(b,h) and 1_000_000<b<FILES[a.mode],"bounded exact author save")
        outputs={q.name:{"bytes":b,"sha256":h}}
    else:
        outputs=validate_frames(out,a.mode,a.sha,items,lg.shots)
        need(sum(e["bytes"] for e in outputs.values())<=(4_096_000 if a.mode=="proof" else 32_096_000),"native chunk output cap")
    rec={"schema":STAMP,"mode":a.mode,"result":"success","native_binary_sha256":NATIVE_SHA,
         "native_libpins":{q:h for q,(b,h) in BINS.items()},"source_script_sha256":SOURCE_PIN[1],"source_unchanged":True,
         "parent_sha256":PARENT_PIN[1],"editable_sha256":outputs[EDIT_NAME]["sha256"] if a.mode=="author" else a.sha,
         "frames":[f for i,f in items],"indices":[i for i,f in items],"outputs":outputs,"guards":lg.guard,
         "native_wall_seconds":elapsed,"peak_sampled_descendant_rss_kib":rss,"raw_native_log_bytes":lg.n,
         "scope":"Open Sky only. Genuine 4.3.2 Cycles CPU/OIDN; no original, prior approvals, app or V2b mutation."}
    q=work/"Yoshino-Open-Sky-Guard-Receipt.json"
    with q.open("x") as z:json.dump(rec,z,sort_keys=True,indent=2)
    print(json.dumps({"receipt_sha256":sha(q),"native_wall_seconds":elapsed,"mode":a.mode,"rss_kib":rss,"outputs":outputs},sort_keys=True))
if __name__=="__main__":main()
