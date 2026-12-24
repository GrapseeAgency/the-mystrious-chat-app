#!/usr/bin/env python3
"""One separately coordinated official Blender V2 beauty, no network or raw public metadata."""
import argparse,ctypes as C,errno,hashlib,json,os,re,resource,selectors,shutil,signal,socket,stat,struct,subprocess,sys,time
from pathlib import Path

import zlib
RUNTIME=Path("/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64")
BINS={
 "blender":(149268904,"23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"),
 "lib/libOpenImageDenoise.so.2.3.0":(115272,"008de166cfbaa56740891569fb61b22c8561aa8ff2ef9ec603647b54e13c2be8"),
 "lib/libOpenImageDenoise_core.so.2.3.0":(46988104,"09b308ca836ffc8dfc8500cc72702d147ed161da587ac6934c7dff94f5d1db64"),
 "lib/libOpenImageDenoise_device_cpu.so.2.3.0":(527928,"5ef78fa226bddb5c961f345cea7581aaa53807e4c7dbad9950dcd30e57a28d3c"),
}
NATIVE_SHA=BINS["blender"][1]
STOCK_SHA="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
SOURCE=("visual_rare_v2.py",8130,"8fa9e04ffc6de0ae86b359ec2a30e8a5fa77d483ace6b518300392cdfff318cb")
NAMES={"sweetgum":"American-Sweetgum-The-First-Star-Opens-v2.blend","ginkgo":"Autumn-Gold-Ginkgo-Short-Shoots-Clear-Light-v2.blend"}
AS={"beauty":6*1024**3};FILES={"beauty":4_000_000};WALL={"beauty":150}
SCOPE="rare-v2-one-beauty-after-native-reopen"
STAMP="anuxeve.rare-tree-pair-author-native-slot.v2"
ART_MANIFEST_PIN={
 "sweetgum":(2286,"85d6519ef5cbcb5ac85b8572141e4707e8127dfe423def95d821157ad70be7f6"),
 "ginkgo":(2342,"b0441c09445c4fea3f86d8857462e6bc5c5ca1121866755ec4553421dd6f12ce")}
VIEWS=("nursery","summer","autumn","winter","return","detail")
VISITS=[1,82,233,382,447,506,552,585,615,640]
W,H=384,682
RSS_EARLY_KIB=2368*1024
RAW_LIMIT=16*1024**2
HEAD_LIMIT=12*1024
TAIL_LIMIT=64*1024
PREFIXES=(b"RARE_GUARD_EXEC",b"RARE_VISUAL_PROOF")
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
            need(self.artist is None,"only one native image")
            self.artist=json.loads(b.split(b" ",1)[1])
            print("Native rare-tree beauty proof rendered and privacy-sanitized.",flush=True)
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
 r=RUNTIME.resolve(strict=True);need(r==RUNTIME and r.is_dir(),"exact approved official runtime root")
 for n,(b,h) in BINS.items():bite(r/n,b,h)
 p=r/"lib"
 for n in ("libOpenImageDenoise.so","libOpenImageDenoise.so.2"):
    s=p/n;need(s.is_symlink() and s.resolve(strict=True)==p/"libOpenImageDenoise.so.2.3.0","exact OIDN aliases")
 return r/"blender"
def record(p,h):
 p=safe_file(p);need(hex_ok(h) and p.stat().st_size<96*1024 and sha(p)==h,"exact independently pinned receipt")
 return p,json.loads(p.read_bytes())
def check_receipt(j,kind,mode,sources):
 need(j["schema"]==STAMP and j["species"]==kind and j["mode"]==mode and j["result"]=="success" and
      j["source_pins"]==sources and j["input_bytes_unchanged"] is True and j["blender_sha256"]==STOCK_SHA,"source-author/reopen receipt mismatch")
def main():
 if len(sys.argv)>=4 and sys.argv[1]=="--_guarded-child":
    child([int(x) for x in sys.argv[3].split(",")],sys.argv[2],sys.argv[4:],probe=False);return
 p=argparse.ArgumentParser();p.add_argument("--approved-native-slot",choices=[SCOPE],required=True)
 p.add_argument("--species",choices=tuple(NAMES),required=True);p.add_argument("--view",choices=VIEWS,required=True)
 for n in ("stage","out","state","master","source-manifest","author-receipt","reopen-receipt","readback"):p.add_argument("--"+n,type=Path,required=True)
 for n in ("master-sha","author-receipt-sha","reopen-receipt-sha","readback-sha"):p.add_argument("--"+n,required=True)
 a=p.parse_args();stage=path_dir(a.stage);out=path_dir(a.out,True);work=path_dir(a.state,True)
 ds=[stage,out,work];need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(ds) for y in ds[i+1:]),"fresh disjoint visual input/output/state")
 need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2,"6 GiB safe host floor")
 need(shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2,"private output space floor")
 exe=runtime();name=NAMES[a.species];src=safe_file(a.master);need(src.name==name and hex_ok(a.master_sha) and sha(src)==a.master_sha,"exact approved new editable")
 manifest=safe_file(a.source_manifest);mp=ART_MANIFEST_PIN[a.species];bite(manifest,*mp);m=json.loads(manifest.read_bytes())
 pins={stage/SOURCE[0]:tuple(SOURCE[1:]),manifest:mp,src:(src.stat().st_size,a.master_sha)}
 sources={k:m["files"][k]["sha256"] for k in ("botanical_geometry.py","botanical_presets.py","botanical_nodes.py","author_rare_tree.py","reopen_rare_tree.py")}
 a0,ar=record(a.author_receipt,a.author_receipt_sha);check_receipt(ar,a.species,"author",sources)
 need(ar["outputs"][name]=={"bytes":src.stat().st_size,"sha256":a.master_sha},"author output pin mismatch")
 a1,rr=record(a.reopen_receipt,a.reopen_receipt_sha);check_receipt(rr,a.species,"reopen",sources)
 rb,vis=record(a.readback,a.readback_sha)
 need(rb.name=="Native-Lifecycle-Readback.json" and rr["outputs"][rb.name]=={"bytes":rb.stat().st_size,"sha256":a.readback_sha},"exact native readback seal")
 need(vis["edition"]=="native-v2" and vis["species"]==a.species and vis["source_unchanged"] is True and vis["master_sha256"]==a.master_sha and [x["frame"] for x in vis["frames"]]==VISITS,"actual ten-date V2 readback gate")
 for x,h in ((a0,a.author_receipt_sha),(a1,a.reopen_receipt_sha),(rb,a.readback_sha)):pins[x]=(x.stat().st_size,h)
 need(all(out not in q.parents and work not in q.parents for q in pins),"inputs outside output/state")
 for q,(n,h) in pins.items():bite(q,n,h)
 raw=work/"original-native-png";raw.mkdir(mode=0o700)
 cmd=[str(exe),"--background","--factory-startup","--disable-autoexec","-t","2",str(src),
      "--python-exit-code","17","--python",str(stage/SOURCE[0]),"--","--species",a.species,"--view",a.view,"--master-sha",a.master_sha,"--raw",str(raw),"--out",str(out)]
 fail=None
 try:lg,t,rss=run(cmd,"beauty",work)
 except BaseException as e:fail=e
 for q,(n,h) in pins.items():bite(q,n,h)
 runtime()
 if fail is not None:raise fail
 af=566 if a.species=="sweetgum" else 572
 f={"nursery":26,"summer":506,"autumn":af,"winter":615,"return":640,"detail":af if a.species=="sweetgum" else 447}[a.view]
 fn=f"Rare-v2-{a.species}-{a.view}-f{f:04d}.png";q=out/fn;seal=out/"Rare-V2-Beauty-Receipt.json"
 need({x.name for x in out.iterdir()}=={q.name,seal.name} and {x.name for x in raw.iterdir()}=={q.name},"only actual native image and claimed privacy seal")
 for h in (q,seal,raw/fn):safe_file(h)
 original=(raw/fn).read_bytes();actual=q.read_bytes()
 v,idat,scan,meta=clean_png(original)
 need(v==actual and clean_png(actual)==(actual,idat,scan,[]),"exact public raster and metadata boundary")
 j=json.loads(seal.read_bytes())
 need(j["species"]==a.species and j["view"]==a.view and j["frame"]==f and j["source_sha256"]==a.master_sha and j["source_unchanged"] is True and
      j["image_file"]==q.name and j["samples"]==16 and j["denoiser"]=="OPENIMAGEDENOISE" and
      (j["native_image_bytes"],j["native_image_sha256"])==(len(original),digest(original)) and
      (j["sanitized_image_bytes"],j["sanitized_image_sha256"])==(len(actual),digest(actual)) and
      j["metadata_types_removed"]==meta and j["original_idat_chunks_with_crc_sha256"]==idat and j["unchanged_filtered_scanline_sha256"]==scan and
      lg.artist=={"file":q.name,"sha256":digest(actual),"bytes":len(actual)},"actual native beauty and metadata proof mismatch")
 outputs={x.name:{"bytes":x.stat().st_size,"sha256":sha(x)} for x in (q,seal)}
 result={"schema":"anuxeve.rare-trees.guarded-one-native-v2-beauty","species":a.species,"mode":"beauty","frame":f,"view":a.view,
    "source_sha256":a.master_sha,"native_reopen_sha256":a.readback_sha,"native_binary_sha256":NATIVE_SHA,
    "source_unchanged":True,"outputs":outputs,"guards":lg.guard,"native_wall_seconds":t,"peak_sampled_rss_kib":rss,"scope":"One actual official CPU OIDN native still. Unchanged source and raster; metadata removed from published copy. Not app/film/automatic art approval."}
 receipt=work/"Rare-V2-Beauty-Guard-Receipt.json"
 with receipt.open("x") as h:json.dump(result,h,sort_keys=True,indent=2)
 print(json.dumps({"receipt_sha256":sha(receipt),"native_wall_seconds":t,"species":a.species,"view":a.view,"outputs":outputs},sort_keys=True))
if __name__=="__main__":main()
