#!/usr/bin/env python3
"""One art-proof or six genuine native V2 film frames. Exact clean master, no network."""
import argparse,ctypes as C,errno,hashlib,json,os,re,resource,selectors,shutil,signal,socket,stat,struct,subprocess,sys,time
from pathlib import Path

import zlib
RUNTIME=Path("/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64")
BINS={
 "blender":(149268904,"23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"),
 "lib/libOpenImageDenoise.so.2.3.0":(115272,"008de166cfbaa56740891569fb61b22c8561aa8ff2ef9ec603647b54e13c2be8"),
 "lib/libOpenImageDenoise_core.so.2.3.0":(46988104,"09b308ca836ffc8dfc8500cc72702d147ed161da587ac6934c7dff94f5d1db64"),
 "lib/libOpenImageDenoise_device_cpu.so.2.3.0":(527928,"5ef78fa226bddb5c961f345cea7581aaa53807e4c7dbad9950dcd30e57a28d3c")}
NATIVE_SHA=BINS["blender"][1];STOCK_SHA="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
PLAN=("rare_v2_frame_plan.py",2038,"5f6cc89da62b12cc1b0bec3f4649bb35fb0ad1d652fa73e7fe3e2656aad53f9f")
RENDER=("rare_v2_native_film.py",8655,"6e9a248308bd5a0a0c7825f046251d8fc60293ecdac70317e9820e6a8db4b77f")
AS={"proof":6*1024**3,"film":6*1024**3};FILES={"proof":4_000_000,"film":4_000_000}
WALL={"proof":150,"film":330}
STAMP="anuxeve.rare-trees.v2.guarded-native-frames"
TOKENS={"proof":"rare-v2-clean-native-proof-only","film":"rare-v2-clean-native-film-after-art-review"}
VISITS=[1,82,233,382,447,506,552,585,615,640]
W,H=384,682
RECEIPT="Rare-V2-Native-Frames.json"
GUARD_RECEIPT="Rare-V2-Native-Film-Guard-Receipt.json"
CONFIG={
 "sweetgum":{"name":"American-Sweetgum-The-First-Star-Opens-v2.blend","raw":(7708577,"633ee9b9b3bd330d7279c07120fbbbe07ad7f2341573c11cbf3cec689c4513cb"),
 "author":(1542,"b3d8df009bb29ed0b08a8ca8beb6a27a3195e0f4c6f7d7ca3133590e30bb9fc3"),"clean":(7708502,"aadb96b13b43b2a48e194db3951fa2b77177e5069884aa9baa15191da700cc5a"),
 "meta":(1825,"8215f77ddd2261451c9c5d66d191d2cb5ee5f02f660db04b873386910a3c79a6"),"manifest":(2286,"85d6519ef5cbcb5ac85b8572141e4707e8127dfe423def95d821157ad70be7f6")},
 "ginkgo":{"name":"Autumn-Gold-Ginkgo-Short-Shoots-Clear-Light-v2.blend","raw":(9799520,"92a298c4fc6c4fec06e77738f5ee56a53c73f58e1f7748b1256ccb1d63f6a1d9"),
 "author":(1550,"cfe2d4456fb827bac8e489c70061a0e624420f8ec5b8659fb705a357883dacb8"),"clean":(9799448,"11ae721aea6f60b776340352f0126bd4071457360a7b4f468abbb793f8fb743a"),
 "meta":(1823,"a32c67b8ade1f0df90790214f20d8cc58d6637afd3d65dadc4d9a2b33463cab5"),"manifest":(2342,"b0441c09445c4fea3f86d8857462e6bc5c5ca1121866755ec4553421dd6f12ce")}}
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
 r=RUNTIME.resolve(strict=True);need(r==RUNTIME,"exact official runtime location")
 for n,x in BINS.items():bite(r/n,*x)
 p=r/"lib"
 for n in ("libOpenImageDenoise.so","libOpenImageDenoise.so.2"):
    q=p/n;need(q.is_symlink() and q.resolve(strict=True)==p/"libOpenImageDenoise.so.2.3.0","exact official OIDN loader alias")
 return r/"blender"
def info(v):return {"bytes":v[0],"sha256":v[1]}
def pinned(p,sz,h):
 p=safe_file(p);bite(p,sz,h);return p
def record(p,h):
 p=safe_file(p);need(hex_ok(h) and p.stat().st_size<96*1024 and sha(p)==h,"independently pinned clean receipt")
 return p,json.loads(p.read_bytes())
def main():
 if len(sys.argv)>=4 and sys.argv[1]=="--_guarded-child":
    child([int(x) for x in sys.argv[3].split(",")],sys.argv[2],sys.argv[4:],probe=False);return
 p=argparse.ArgumentParser();p.add_argument("--root-approved-slot",required=True);p.add_argument("--species",choices=tuple(CONFIG),required=True);p.add_argument("--mode",choices=tuple(AS),required=True)
 p.add_argument("--start",type=int,default=0);p.add_argument("--count",type=int,default=0);p.add_argument("--proof-view")
 for n in ("stage","out","state","clean-master","source-manifest","metadata-receipt","author-receipt","reopen-receipt","readback"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--reopen-receipt-sha",required=True);p.add_argument("--readback-sha",required=True)
 p.add_argument("--proof-receipt",type=Path);p.add_argument("--proof-receipt-sha")
 a=p.parse_args();need(a.root_approved_slot==TOKENS[a.mode],"distinct coordinated proof or art-reviewed film slot")
 j=CONFIG[a.species];kind=a.species;stage=path_dir(a.stage);out=path_dir(a.out,True);work=path_dir(a.state,True)
 ds=[stage,out,work];need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(ds) for y in ds[i+1:]),"disjoint fresh source/output/state")
 need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2,"safe host floor")
 need(shutil.disk_usage(out).free>=450*1024**2 and shutil.disk_usage(work).free>=100*1024**2,"disk floor")
 exe=runtime();src=pinned(a.clean_master,*j["clean"]);need(src.name==j["name"],"exact clean V2 master")
 mp=pinned(a.source_manifest,*j["manifest"]);mk=pinned(a.metadata_receipt,*j["meta"]);ar=pinned(a.author_receipt,*j["author"])
 mr=json.loads(mk.read_bytes());aa=json.loads(ar.read_bytes())
 need(mr["original_compressed"]==info(j["raw"]) and mr["clean_compressed"]==info(j["clean"]) and mr["non_ui_decoded_bytes_equal"] is True and mr["absolute_host_paths_remaining"]==0 and aa["outputs"][src.name]==info(j["raw"]),"exact author to metadata-only clean chain")
 rp,rr=record(a.reopen_receipt,a.reopen_receipt_sha);rb,rd=record(a.readback,a.readback_sha);h=j["clean"][1]
 need(rr["schema"]=="anuxeve.rare-trees.v2.clean-native-reopen" and rr["mode"]=="reopen" and rr["result"]=="success" and rr["species"]==kind and
      rr["clean_master_sha256"]==h and rr["original_author_sha256"]==j["raw"][1] and rr["source_manifest_sha256"]==j["manifest"][1] and
      rr["ui_only_metadata_receipt_sha256"]==j["meta"][1] and rr["original_guarded_author_receipt_sha256"]==j["author"][1] and rr["blender_sha256"]==STOCK_SHA and
      rr["source_unchanged"] is True and rr["outputs"][rb.name]=={"bytes":rb.stat().st_size,"sha256":a.readback_sha},"only actual exact clean native reopen guard")
 need(rb.name=="Native-Lifecycle-Readback.json" and rd["species"]==kind and rd["edition"]=="native-v2" and rd["master_sha256"]==h and rd["source_unchanged"] is True and
      [x["frame"] for x in rd["frames"]]==VISITS and bool(rd["anatomy_in_editable"]),"exact actual native lifecycle readback")
 pl=pinned(stage/PLAN[0],*PLAN[1:]);render=pinned(stage/RENDER[0],*RENDER[1:]);ns={}
 exec(compile(pl.read_bytes(),pl.name,"exec"),ns)
 todo=ns["batch"](kind,a.mode,a.start,a.count,a.proof_view)
 pins={src:j["clean"],mp:j["manifest"],mk:j["meta"],ar:j["author"],rp:(rp.stat().st_size,a.reopen_receipt_sha),rb:(rb.stat().st_size,a.readback_sha),pl:PLAN[1:],render:RENDER[1:]}
 if a.mode=="film":
    pr,p0=record(a.proof_receipt,a.proof_receipt_sha)
    need(p0["schema"]==STAMP and p0["mode"]=="proof" and p0["result"]=="success" and p0["species"]==kind and p0["source_sha256"]==h and
         p0["source_readback_sha256"]==a.readback_sha and p0["source_reopen_receipt_sha256"]==a.reopen_receipt_sha and p0["renderer_sha256"]==RENDER[2] and
         p0["time_map_sha256"]==PLAN[2] and p0["frames"]==[[-1,ns["PROOF"][kind]["autumn"],"autumn"]],"approved exact autumn beauty required before film")
    pins[pr]=(pr.stat().st_size,a.proof_receipt_sha)
 else:need(a.proof_receipt is None and a.proof_receipt_sha is None,"proof does not alias another run")
 need(all(out not in q.parents and work not in q.parents for q in pins),"immutable inputs outside output/state")
 for q,(sz,sh) in pins.items():bite(q,sz,sh)
 raw=work/"original-native-pngs";raw.mkdir(mode=0o700)
 cmd=[str(exe),"--background","--factory-startup","--disable-autoexec","-t","2",str(src),"--python-exit-code","17","--python",str(render),"--","--species",kind,"--mode",a.mode,"--start",str(a.start),"--count",str(a.count),"--out",str(out),"--raw",str(raw)]
 if a.proof_view is not None:cmd+=["--proof-view",a.proof_view]
 fail=None
 try:lg,t,rss=run(cmd,a.mode,work)
 except BaseException as ex:fail=ex
 for q,(sz,sh) in pins.items():bite(q,sz,sh)
 runtime()
 if fail is not None:raise fail
 expect={ns["fn"](kind,i,f,v) for i,f,v in todo};r=out/RECEIPT
 need({q.name for q in out.iterdir()}==expect|{r.name} and {q.name for q in raw.iterdir()}==expect and safe_file(r)==r,"only native raw/private and matched sanitized files")
 all_j=json.loads(r.read_bytes())
 need(all_j["schema"]=="anuxeve.rare-trees.v2.native-sanitized-frames" and all_j["species"]==kind and all_j["mode"]==a.mode and all_j["source_sha256"]==h and
      all_j["source_unchanged"] is True and (all_j["width"],all_j["height"],all_j["fps"],all_j["samples"],all_j["denoiser"])==(384,682,16,16,"OPENIMAGEDENOISE") and
      [(x["film_index"],x["source_frame"],x["view"]) for x in all_j["frames"]]==todo,"native source frame receipt")
 shots=[];outputs={}
 for row in all_j["frames"]:
  i,f,v=row["film_index"],row["source_frame"],row["view"];n=ns["fn"](kind,i,f,v);d=safe_file(raw/n);q=safe_file(out/n)
  b=d.read_bytes();x=q.read_bytes();san,idat,scan,mt=clean_png(b)
  need(x==san and clean_png(x)==(x,idat,scan,[]) and row["file"]==n and
       row["original"]=={"bytes":len(b),"sha256":digest(b)} and row["sanitized"]=={"bytes":len(x),"sha256":digest(x)} and
       row["original_idat_chunks_crc_sha256"]==idat and row["same_filtered_scanline_sha256"]==scan and row["removed_chunks"]==mt,"actual native PNG and preserved raster")
  need((v=="detail" and row["camera"]=="Detail | supported leaf and reproductive stations" and row["macro"] and row["macro"]["reference_source_frame"]==ns["DETAIL_REF"][kind]) or
       (v!="detail" and row["camera"]=="Portrait | tracking one same rooted specimen" and row["macro"] is None),"actual native camera")
  outputs[q.name]=row["sanitized"];shots.append({"film_index":i,"frame":f,"file":n,"sha256":digest(x)})
 need(lg.shots==shots,"native declared exact rendering order")
 outputs[r.name]={"bytes":r.stat().st_size,"sha256":sha(r)}
 need(sum(x["bytes"] for x in outputs.values())<=24_096_000,"bounded total sanitized chunk")
 j0={"schema":STAMP,"species":kind,"mode":a.mode,"result":"success","source_sha256":h,"source_unchanged":True,
     "source_reopen_receipt_sha256":a.reopen_receipt_sha,"source_readback_sha256":a.readback_sha,"native_binary_sha256":NATIVE_SHA,"renderer_sha256":RENDER[2],"time_map_sha256":PLAN[2],"frames":todo,
     "art_reviewed_proof_sha256":a.proof_receipt_sha,"outputs":outputs,"guards":lg.guard,"native_wall_seconds":t,"peak_sampled_descendant_rss_kib":rss,
     "scope":"True native evaluated frames only; source unchanged; raw metadata removed with exact IDAT/CRC/raster preservation. No app, music or interpolation."}
 g=work/GUARD_RECEIPT
 with g.open("x") as file:json.dump(j0,file,sort_keys=True,indent=2)
 print(json.dumps({"receipt_sha256":sha(g),"native_wall_seconds":t,"species":kind,"mode":a.mode,"outputs":outputs},sort_keys=True))
if __name__=="__main__":main()
