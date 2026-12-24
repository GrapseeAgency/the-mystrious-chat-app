#!/usr/bin/env python3
"""One exact native V3 scout, or at most four dense actual V3 lifecycle frames."""
import argparse,ctypes as C,errno,hashlib,json,os,re,resource,selectors,shutil,signal,socket,stat,struct,subprocess,sys,time,zlib
from pathlib import Path
RUNTIME=Path("/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64")
BINS={
 "blender":(149268904,"23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"),
 "lib/libOpenImageDenoise.so.2.3.0":(115272,"008de166cfbaa56740891569fb61b22c8561aa8ff2ef9ec603647b54e13c2be8"),
 "lib/libOpenImageDenoise_core.so.2.3.0":(46988104,"09b308ca836ffc8dfc8500cc72702d147ed161da587ac6934c7dff94f5d1db64"),
 "lib/libOpenImageDenoise_device_cpu.so.2.3.0":(527928,"5ef78fa226bddb5c961f345cea7581aaa53807e4c7dbad9950dcd30e57a28d3c")}
NATIVE_SHA=BINS["blender"][1];STOCK_SHA="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
PLAN=("rare_v3_frame_plan.py",2042,"21a8c137a401d88d08371b3a3fdb60f90370ffe6149c44c42d157abd6e0f35f4")
RENDER=("rare_v3_native_film.py",9394,"4fbf665a4fc5056ae1fc4270aa27907d5fe080f773afd21fee8558efc5567c58")
AS={"proof":6*1024**3,"film":6*1024**3};FILES={"proof":4_000_000,"film":4_000_000};WALL={"proof":150,"film":330}
STAMP="anuxeve.rare-trees.v3.guarded-native-frames"
AUTH_SCHEMA="anuxeve.rare-tree-pair-author-native-slot.v3"
CLEAN_META="anuxeve.rare-trees.v3.lossless-ui-portability"
CLEAN_REOPEN="anuxeve.rare-trees.v3.clean-native-reopen"
TOKENS={"proof":"rare-v3-native-one-scout-after-reopen","film":"rare-v3-native-four-film-frames-after-art-review"}
CONFIG={
 "sweetgum":{"manifest":(2620,"09f47530968479b546fae8179371614eef92239f7f7dc409d5892f8e52e0f1a9"),"name":"American-Sweetgum-Crown-of-Embers-v3.blend",
  "visits":[1,82,233,382,447,506,552,566,585,615,640],"peak":566,"threshold":35000},
 "ginkgo":{"manifest":(2668,"918c086433c6afe4d08c10a97625b87eb199e810d2423ec1311a8dd397e44c38"),"name":"Autumn-Gold-Ginkgo-A-Canopy-of-Gold-v3.blend",
  "visits":[1,82,233,382,447,506,552,572,585,615,640],"peak":572,"threshold":40000}}
W,H=384,682
RECEIPT="Rare-V3-Native-Frames.json";GUARD_RECEIPT="Rare-V3-Native-Film-Guard-Receipt.json"
RSS_EARLY_KIB=2368*1024
RAW_LIMIT=16*1024**2
HEAD_LIMIT=12*1024
TAIL_LIMIT=64*1024
PREFIXES=(b"RARE_GUARD_EXEC",b"RARE_NATIVE_FILM_SAMPLE")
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
    print("RARE_GUARD_EXEC "+json.dumps(guard,separators=(",",":")),flush=True)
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
            print("Guarded rare-tree Blender started: two CPUs, network blocked.",flush=True)
        elif b.startswith(PREFIXES[1]+b" "):
            self.shots.append(json.loads(b.split(b" ",1)[1]))
            print("Verified native sample: f"+str(self.shots[-1]["frame"]),flush=True)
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
SIG=b"\x89PNG\r\n\x1a\n"
# Preserve numerical sample/color/aspect chunks if present; no opaque ancillary content.
NUM={b"cHRM":32,b"gAMA":4,b"sRGB":1,b"sBIT":3,b"pHYs":9,b"bKGD":6}
DROP={b"tEXt",b"zTXt",b"iTXt",b"eXIf",b"tIME",b"oFFs"}
PRE=8
LIMIT=4_000_000
def digest(b):return hashlib.sha256(b).hexdigest()
def clean_png(buf):
    """Return copied retained chunks, their IDAT CRC-window SHA and filtered scanline SHA."""
    need(1024<len(buf)<LIMIT and buf.startswith(SIG),"unexpected PNG size/signature")
    p=PRE;header=False;end=False;phase=0
    output=[SIG];image=[];comp=[];meta=[];seen=set()
    while p<len(buf):
        need(p+12<=len(buf) and not end,"PNG framing or trailing data")
        n,k=struct.unpack_from(">I4s",buf,p);q=p+n+12
        need(q<=len(buf) and re.fullmatch(b"[A-Za-z][A-Za-z][A-Z][A-Za-z]",k) is not None,"PNG chunk length/type")
        payload=buf[p+8:q-4]
        need(zlib.crc32(k+payload)==struct.unpack_from(">I",buf,q-4)[0],"PNG chunk CRC mismatch")
        whole=buf[p:q];p=q
        need(header or k==b"IHDR","PNG header must be first")
        if k==b"IHDR":
            need(not header and n==13 and struct.unpack(">IIBBBBB",payload)==(W,H,8,2,0,0,0),"not the exact native RGB8 dimensions/layout")
            header=True
        elif k==b"IDAT":
            need(phase<2 and n>0,"PNG IDAT ordering")
            phase=1;image.append(whole);comp.append(payload)
        elif k==b"IEND":
            need(phase>=1 and n==0 and p==len(buf),"PNG end or appended data")
            end=True
        elif k in NUM:
            need(phase==0 and k not in seen and n==NUM[k],"unsupported numerical ancillary PNG structure")
            seen.add(k)
        elif k in DROP:
            if phase==1:phase=2
            meta.append(k.decode("ascii"));continue
        else:
            # New color profiles (including iCCP), oversized/unknown ancillary, alpha and APNG
            # are outside the proved authored PNG format. Do not export on their appearance.
            raise RuntimeError("Unexpected PNG chunk not safe to remove or publish")
        output.append(whole)
    need(end and bool(comp),"PNG missing complete image")
    stream=b"".join(comp);expected=H*(1+3*W);z=zlib.decompressobj()
    raw=z.decompress(stream,expected+1)
    need(len(raw)==expected and z.eof and not z.unused_data and not z.unconsumed_tail and
         all(raw[i]<=4 for i in range(0,expected,1+3*W)),"PNG scanlines invalid, truncated or excessive")
    return b"".join(output),digest(b"".join(image)),digest(raw),meta
def runtime():
 r=RUNTIME.resolve(strict=True);need(r==RUNTIME,"exact official installed runtime")
 for n,x in BINS.items():bite(r/n,*x)
 p=r/"lib"
 for n in ("libOpenImageDenoise.so","libOpenImageDenoise.so.2"):
    q=p/n;need(q.is_symlink() and q.resolve(strict=True)==p/"libOpenImageDenoise.so.2.3.0","exact OIDN CPU library loader")
 return r/"blender"
def pinned(p,sz,h):
 p=safe_file(p);bite(p,sz,h);return p
def record(p,h):
 p=safe_file(p);need(hex_ok(h) and p.stat().st_size<96*1024 and sha(p)==h,"exact independently supplied actual receipt SHA")
 return p,json.loads(p.read_bytes())
def payload(q):
 need(set(q)=={"bytes","sha256"} and type(q["bytes"])==int and 1_000_000<q["bytes"]<80_000_000 and hex_ok(q["sha256"]),"actual native master output identity")
 return q
def main():
 if len(sys.argv)>=4 and sys.argv[1]=="--_guarded-child":
    child([int(x) for x in sys.argv[3].split(",")],sys.argv[2],sys.argv[4:],probe=False);return
 p=argparse.ArgumentParser();p.add_argument("--root-approved-slot",required=True);p.add_argument("--species",choices=tuple(CONFIG),required=True);p.add_argument("--mode",choices=tuple(AS),required=True)
 p.add_argument("--source-kind",choices=("authored-private","portable-clean"),required=True)
 p.add_argument("--start",type=int,default=0);p.add_argument("--count",type=int,default=0);p.add_argument("--proof-view")
 for n in ("stage","out","state","master","source-manifest","author-receipt","reopen-receipt","readback"):p.add_argument("--"+n,type=Path,required=True)
 for n in ("master-sha","author-receipt-sha","reopen-receipt-sha","readback-sha"):p.add_argument("--"+n,required=True)
 for n in ("metadata-receipt","proof-receipt"):p.add_argument("--"+n,type=Path)
 for n in ("metadata-receipt-sha","proof-receipt-sha"):p.add_argument("--"+n)
 a=p.parse_args();need(a.root_approved_slot==TOKENS[a.mode],"distinct root-coordinated native scout or reviewed native film slot")
 j=CONFIG[a.species];kind=a.species;stage=path_dir(a.stage);out=path_dir(a.out,True);work=path_dir(a.state,True)
 ds=[stage,out,work];need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(ds) for y in ds[i+1:]),"disjoint new source/output/state")
 need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2,"safe host floor")
 need(shutil.disk_usage(out).free>=450*1024**2 and shutil.disk_usage(work).free>=100*1024**2,"disk space floor")
 exe=runtime();mp=pinned(a.source_manifest,*j["manifest"]);source=json.loads(mp.read_bytes())
 ar,aa=record(a.author_receipt,a.author_receipt_sha)
 source_pins={k:source["files"][k]["sha256"] for k in ("botanical_geometry.py","botanical_presets.py","botanical_nodes.py","author_rare_tree.py","reopen_rare_tree.py")}
 need(aa["schema"]==AUTH_SCHEMA and aa["mode"]=="author" and aa["species"]==kind and aa["result"]=="success" and aa["input_bytes_unchanged"] is True and aa["blender_sha256"]==STOCK_SHA and aa["source_pins"]==source_pins,"exact actual V3 author receipt/source closure")
 original=payload(aa["outputs"][j["name"]]);master=original
 rp,rr=record(a.reopen_receipt,a.reopen_receipt_sha);rb,rd=record(a.readback,a.readback_sha)
 need(rb.name=="Native-Lifecycle-Readback.json" and rr["outputs"][rb.name]=={"bytes":rb.stat().st_size,"sha256":a.readback_sha},"actual independently pinned native readback output")
 pins={}
 if a.source_kind=="authored-private":
    need(a.metadata_receipt is None and a.metadata_receipt_sha is None,"no unproven alternate source")
    need(rr["schema"]==AUTH_SCHEMA and rr["mode"]=="reopen" and rr["species"]==kind and rr["result"]=="success" and rr["source_pins"]==source_pins and rr["input_bytes_unchanged"] is True and rr["blender_sha256"]==STOCK_SHA,"exact V3 authored-private native reopen")
 else:
    mk,mr=record(a.metadata_receipt,a.metadata_receipt_sha);pins[mk]=(mk.stat().st_size,a.metadata_receipt_sha)
    need(mr["schema"]==CLEAN_META and mr["species"]==kind and mr["original_compressed"]==original and mr["non_ui_decoded_bytes_equal"] is True and
         mr["absolute_host_paths_remaining"]==0 and mr["ui_field"]["structure"]=="FileSelectParams" and mr["ui_field"]["member"].startswith("dir[") and mr["replacement"]=="//",
         "only separately exact-replayed UI-directory-only clean native derivative")
    master=payload(mr["clean_compressed"])
    need(rr["schema"]==CLEAN_REOPEN and rr["mode"]=="reopen" and rr["species"]==kind and rr["result"]=="success" and rr["source_unchanged"] is True and rr["blender_sha256"]==STOCK_SHA and
         rr["source_pins"]==source_pins and rr["original_author_sha256"]==original["sha256"] and rr["clean_master_sha256"]==master["sha256"] and rr["original_guarded_author_receipt_sha256"]==a.author_receipt_sha and
         rr["ui_only_metadata_receipt_sha256"]==a.metadata_receipt_sha and rr["source_manifest_sha256"]==j["manifest"][1],"exact actual portable clean native reopen")
 need(a.master_sha==master["sha256"],"exact source file SHA must be independently supplied")
 src=pinned(a.master,master["bytes"],master["sha256"]);h=master["sha256"]
 need(src.name==j["name"] and rd["species"]==kind and rd["edition"]=="native-v3" and rd["master_sha256"]==h and rd["source_unchanged"] is True and
      [q["frame"] for q in rd["frames"]]==j["visits"] and bool(rd["anatomy_in_editable"]),"matched V3 native eleven-date readback")
 counts={q["frame"]:q["native_organ_counts"].get("leaf",0) for q in rd["frames"]}
 need(counts[506]>j["threshold"] and counts[j["peak"]]>=.95*counts[506] and counts[615]<=350 and counts[640]>j["threshold"],"actual dense crown, retained peak autumn, rest and spring return must already have reopened")
 pl=pinned(stage/PLAN[0],*PLAN[1:]);render=pinned(stage/RENDER[0],*RENDER[1:]);ns={}
 exec(compile(pl.read_bytes(),pl.name,"exec"),ns);todo=ns["batch"](kind,a.mode,a.start,a.count,a.proof_view)
 pins.update({src:(master["bytes"],h),mp:j["manifest"],ar:(ar.stat().st_size,a.author_receipt_sha),rp:(rp.stat().st_size,a.reopen_receipt_sha),rb:(rb.stat().st_size,a.readback_sha),pl:PLAN[1:],render:RENDER[1:]})
 if a.mode=="film":
    pr,p0=record(a.proof_receipt,a.proof_receipt_sha)
    need(p0["schema"]==STAMP and p0["mode"]=="proof" and p0["result"]=="success" and p0["species"]==kind and p0["source_manifest_sha256"]==j["manifest"][1] and
         p0["author_receipt_sha256"]==a.author_receipt_sha and p0["renderer_sha256"]==RENDER[2] and p0["time_map_sha256"]==PLAN[2] and
         p0["frames"]==[[-1,j["peak"],"autumn"]],"one actual accepted peak-autumn scout first")
    same=(p0["source_sha256"]==h and p0["source_readback_sha256"]==a.readback_sha and p0["source_reopen_receipt_sha256"]==a.reopen_receipt_sha and p0["metadata_receipt_sha256"]==a.metadata_receipt_sha)
    # Avoid re-rendering an identical visible scene if the only subsequent difference is the proven UI path.
    ui=(a.source_kind=="portable-clean" and p0["source_kind"]=="authored-private" and p0["source_sha256"]==original["sha256"] and p0["metadata_receipt_sha256"] is None and
        hex_ok(p0["source_readback_sha256"]) and hex_ok(p0["source_reopen_receipt_sha256"]))
    need(same or ui,"scout must be same exact scene, or proven UI-only original→clean without artistic change")
    pins[pr]=(pr.stat().st_size,a.proof_receipt_sha)
 else:need(a.proof_receipt is None and a.proof_receipt_sha is None,"one separate proof, not prior proof reuse")
 need(all(out not in q.parents and work not in q.parents for q in pins),"immutable inputs outside touched dirs")
 for q,(sz,sh) in pins.items():bite(q,sz,sh)
 raw=work/"original-native-pngs";raw.mkdir(mode=0o700)
 cmd=[str(exe),"--background","--factory-startup","--disable-autoexec","-t","2",str(src),"--python-exit-code","17","--python",str(render),"--","--species",kind,"--mode",a.mode,
      "--master-sha",h,"--master-bytes",str(master["bytes"]),"--start",str(a.start),"--count",str(a.count),"--raw",str(raw),"--out",str(out)]
 if a.proof_view is not None:cmd+=["--proof-view",a.proof_view]
 fail=None
 try:lg,t,rss=run(cmd,a.mode,work)
 except BaseException as ex:fail=ex
 for q,(sz,sh) in pins.items():bite(q,sz,sh)
 runtime()
 if fail is not None:raise fail
 expect={ns["fn"](kind,i,f,v) for i,f,v in todo};r=out/RECEIPT
 need({q.name for q in out.iterdir()}==expect|{r.name} and {q.name for q in raw.iterdir()}==expect and safe_file(r)==r,"actual native raw and privacy-safe public copies only")
 all_j=json.loads(r.read_bytes())
 need(all_j["schema"]=="anuxeve.rare-trees.v3.native-sanitized-frames" and all_j["species"]==kind and all_j["mode"]==a.mode and all_j["source_sha256"]==h and all_j["source_unchanged"] is True and
      (all_j["width"],all_j["height"],all_j["fps"],all_j["samples"],all_j["denoiser"])==(384,682,16,16,"OPENIMAGEDENOISE") and
      [(x["film_index"],x["source_frame"],x["view"]) for x in all_j["frames"]]==todo,"same exact source-time native receipts")
 shots=[];outputs={}
 for row in all_j["frames"]:
  i,f,v=row["film_index"],row["source_frame"],row["view"];n=ns["fn"](kind,i,f,v);d=safe_file(raw/n);q=safe_file(out/n)
  b=d.read_bytes();x=q.read_bytes();san,idat,scan,mt=clean_png(b)
  need(x==san and clean_png(x)==(x,idat,scan,[]) and row["file"]==n and row["original"]=={"bytes":len(b),"sha256":digest(b)} and
       row["sanitized"]=={"bytes":len(x),"sha256":digest(x)} and row["original_idat_chunks_crc_sha256"]==idat and row["same_filtered_scanline_sha256"]==scan and row["removed_chunks"]==mt,"actual native image and lossless metadata removal")
  need((v=="detail" and row["camera"]=="Detail | supported leaf and reproductive stations" and row["macro"] and row["macro"]["reference_source_frame"]==ns["DETAIL_REF"][kind]) or
       (v!="detail" and row["camera"]=="Portrait | tracking one same rooted specimen" and row["macro"] is None),"native camera identity")
  if a.mode=="proof" and v=="autumn":need(row["native_peak_leaf_instances"]==counts[f],"native scout matches actual peak readback instance count")
  else:need(row["native_peak_leaf_instances"] is None,"no ambiguous peak count")
  outputs[q.name]=row["sanitized"];shots.append({"film_index":i,"frame":f,"file":n,"sha256":digest(x)})
 need(lg.shots==shots,"guarded native rendering sequence witness")
 outputs[r.name]={"bytes":r.stat().st_size,"sha256":sha(r)}
 need(sum(x["bytes"] for x in outputs.values())<=16_096_000,"bounded four-frame total size")
 result={"schema":STAMP,"species":kind,"mode":a.mode,"result":"success","source_kind":a.source_kind,"source_sha256":h,"source_unchanged":True,
     "source_manifest_sha256":j["manifest"][1],"source_reopen_receipt_sha256":a.reopen_receipt_sha,"source_readback_sha256":a.readback_sha,
     "author_receipt_sha256":a.author_receipt_sha,"metadata_receipt_sha256":a.metadata_receipt_sha,
     "native_binary_sha256":NATIVE_SHA,"renderer_sha256":RENDER[2],"time_map_sha256":PLAN[2],"frames":todo,
     "art_reviewed_proof_sha256":a.proof_receipt_sha,"outputs":outputs,"guards":lg.guard,"native_wall_seconds":t,"peak_sampled_descendant_rss_kib":rss,
     "scope":"Only genuine V3 source-native evaluation, immutable authored/clean source, strict privacy-safe raster copies, no app or interpolation."}
 g=work/GUARD_RECEIPT
 with g.open("x") as file:json.dump(result,file,sort_keys=True,indent=2)
 print(json.dumps({"receipt_sha256":sha(g),"native_wall_seconds":t,"species":kind,"mode":a.mode,"outputs":outputs},sort_keys=True))
if __name__=="__main__":main()
