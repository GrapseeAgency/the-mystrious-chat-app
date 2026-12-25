#!/usr/bin/env python3
"""Author/reopen asymmetric seated root and weathered bark under exact unchanged native source isolation. No rendering."""
import argparse,ctypes as C,errno,hashlib,json,os,re,resource,selectors,shutil,signal,socket,stat,struct,subprocess,sys,time
from pathlib import Path

NATIVE_SHA="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
S=Path("/usr/bin/blender")
AS={"author":5*1024**3,"reopen":6*1024**3};FILES={"author":80_000_000,"reopen":1_000_000};WALL={"author":210,"reopen":135}
TOKEN="rare-asymmetric-grounded-root-bark-native-no-render-v1"
SCHEMA="anuxeve.rare-tree.asymmetric-root-bark-native-slot.v1"
COMMON={
 "grounded_root_relief.py":(10653,"7dae240604da880ae041bf734400be7e90e8c427ec8c59afcb54a16d8361bf21"),
 "grounded_bark.py":(9867,"3165cb306535a35afc29c6e187a5b6a5f30b97caf7527ca63d391de99efdf3bc"),
 "author_grounded_cambial.py":(13813,"18050f775c89739cbf81554f6805d085a1ebd156c310e99d97842ba96089e999"),
 "reopen_grounded_cambial.py":(5690,"baa9f9adcc10a217df1969af4244da4cacaba71e867bcee962018b3c797144d1")}
CFG={
 "ginkgo":{"proof":(37809,"f8e6dd4c1e1bc5a174e7ea9da2ea577bbaebac71449e9b472e88e2b726dc6109"),"new_proof":(19459,"05bef6ec9e8e4401a2552f9e890c6dfcb0021f68ad8795b3cdc978696617639f"),"stage":(3301,"ffe48e8464b57645251ad246c9a33cc7aa6c69b4d747c2e0c2e42da0c32aa71d"),"cache_manifest":(4732,"2888154105dbeaa30751b839f484ecbfc9187ae308399b39dd5234c9cd095481"),"prior_name":"Autumn-Gold-Ginkgo-Grounded-Cambial-Crown-v5.2.blend","prior":(61767804,"22d1905496626235c58967fcb3e1582d29732ce4e187022d34f5871eba69f2b0"),"prior_reopen":(1624,"dc1b16240fe17616f7c81c1deb8515f5399eade2d8f8707972d7aa2606aaf35a"),"prior_readback":(19606,"149d8338a16c3f781997af42ab4041a3c849b141a343c161d88beefb8f8c3e45"),"prior_edition":"native-v5.2","new_edition":"native-v5.2r2","name":"Autumn-Gold-Ginkgo-Asymmetric-Grounded-Crown-v5.2r2.blend","nv":529964,"nf":572794,"sockets":19091,"peak":572},
 "sweetgum":{"proof":(35179,"31a3d104c512862d3a5398eec1b8059736b3e3985903ebdb72a2d791907b92ca"),"new_proof":(19260,"98b234bfe687fc0c3949908b46d2e0b4eae44ebf8cbaebd7ea9130fe9ee2cda2"),"stage":(3051,"c0b080f1e27f3cd13c918ee83d364c0c0ef6d1ff0257d2155270210d615f3555"),"prior_name":"American-Sweetgum-Grounded-Cambial-Crown-v4.1.blend","prior":(38007516,"179f29f741e117659e6870cca0391c50865b8a544d9a028fe1a4db0c24cc66ac"),"prior_reopen":(1626,"af1fd57c06d0fb5b9530ccfab9051efbb14829bde5fabd4259a62881af622531"),"prior_readback":(25394,"cd27bdb71acc8cd58a91114721bd5dd2a51b566076d73a9d7e1bc3cf8d71e137"),"prior_edition":"native-v4.1","new_edition":"native-v4.1r2","name":"American-Sweetgum-Asymmetric-Grounded-Crown-v4.1r2.blend","nv":290447,"nf":308379,"sockets":5864,"peak":566}}
ASYMMETRIC_MANIFEST=(4266,"f2fd9a8decbb491c838cbadcd6b500d5cf923c86ffa1100c653583a7994ea1e8")
TOPO=("Geometry-Metadata.json","Dense-Vertex-Map.i32le","Face-Offsets.i32le","Face-Indices.i32le","Face-Material-Roles.i32le","Original-Organ-Rows.json")
RSS_EARLY_KIB=2368*1024
RAW_LIMIT=16*1024**2
HEAD_LIMIT=12*1024
TAIL_LIMIT=64*1024
PREFIXES=(b"RARE_GUARD_EXEC",b"ASYMMETRIC_NATIVE_AUTHOR",b"ASYMMETRIC_NATIVE_REOPEN")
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
    need(cmd and cmd[0]=="/usr/bin/blender" and sha(Path(cmd[0]))==NATIVE_SHA,"exec outside pinned Blender blocked")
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
            need(self.artist is None,"multiple artist write declarations")
            self.artist=json.loads(b.split(b" ",1)[1])
            print("Native rare-tree editable authored.",flush=True)
        elif b.startswith(PREFIXES[2]+b" "):
            need(not self.shots,"multiple native reopen declarations")
            self.shots=json.loads(b.split(b" ",1)[1])["frames"]
            print("Native asymmetric rooted wood proved eleven evaluated dates.",flush=True)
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
def info(v):return {"bytes":v[0],"sha256":v[1]}
def pin(p,x):
 p=safe_file(p);bite(p,*x);return p
def receipt(p,h):
 p=safe_file(p);need(hex_ok(h) and 500<p.stat().st_size<96*1024 and sha(p)==h,"exact actual bounded receipt pin");return p,json.loads(p.read_bytes())
def main():
 if len(sys.argv)>=4 and sys.argv[1]=="--_guarded-child":
  child([int(x) for x in sys.argv[3].split(",")],sys.argv[2],sys.argv[4:],probe=False);return
 p=argparse.ArgumentParser();p.add_argument("--root-approved-slot",choices=[TOKEN],required=True);p.add_argument("--species",choices=tuple(CFG),required=True);p.add_argument("--mode",choices=("author","reopen"),required=True)
 for n in ("old-stage","grounded-stage","asymmetric-stage","cache","old-source-proof","new-source-proof","prior-readback","prior-reopen-guard","master","out","state"):
  p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--master-sha",required=True)
 for n in ("author-receipt","author-guard"):p.add_argument("--"+n,type=Path)
 for n in ("author-receipt-sha","author-guard-sha"):p.add_argument("--"+n)
 a=p.parse_args();c=CFG[a.species]
 old,ground,asymmetric,cache=(path_dir(q) for q in (a.old_stage,a.grounded_stage,a.asymmetric_stage,a.cache));out=path_dir(a.out,True);state=path_dir(a.state,True)
 dirs=(old,ground,asymmetric,cache,out,state);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs) for y in dirs[i+1:]),"disjoint exact sources and fresh native output/state")
 need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2,"unchanged 6GiB available floor")
 need(shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(state).free>=100*1024**2 and sha(S)==NATIVE_SHA,"unchanged stock runtime and disk floors")
 pins={pin(ground/n,v):v for n,v in COMMON.items()}
 proof=pin(a.old_source_proof,c["proof"]);pins[proof]=c["proof"];pr=json.loads(proof.read_bytes())
 newp=pin(a.new_source_proof,c["new_proof"]);pins[newp]=c["new_proof"];np0=json.loads(newp.read_bytes());bank=np0["final_key_and_midpoint_replay"];need(np0["species"]==a.species and np0["actual_prior_master_sha256"]==c["prior"][1] and len(bank["keys"])==20 and len(bank["midpoints"])==19,"exact new authenticated source key and midpoint proof")
 need(pr["species"]==a.species and pr["source_relief_sha256"]==COMMON["grounded_root_relief.py"][1] and pr["bark_source_sha256"]==COMMON["grounded_bark.py"][1],"exact grounded root and bark source closure")
 base=pin(old/"source-manifest.json",c["stage"]);pins[base]=c["stage"]
 for n,v in json.loads(base.read_bytes())["files"].items():pins[pin(old/n,(v["bytes"],v["sha256"]))]=(v["bytes"],v["sha256"])
 mf=pin(asymmetric/"source-manifest.json",ASYMMETRIC_MANIFEST);pins[mf]=ASYMMETRIC_MANIFEST;mj=json.loads(mf.read_bytes())
 need(mj["native_predecessors"][a.species]["sha256"]==c["prior"][1] and mj["native_predecessors"][a.species]["future_name"]==c["name"],"exact new additive asymmetric source manifest")
 for n,v in mj["files"].items():pins[pin(asymmetric/n,(v["bytes"],v["sha256"]))]=(v["bytes"],v["sha256"])
 if a.species=="ginkgo":
  cm=pin(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json",c["cache_manifest"]);pins[cm]=c["cache_manifest"];members=json.loads(cm.read_bytes())["members"];need(len(members)==34,"exact prior cache")
 else:members=pr["original_topology_members"];need(set(members)==set(TOPO),"exact same original Sweetgum topology cache")
 for n in TOPO:
  v=members[n];pins[pin(cache/n,(v["bytes"],v["sha256"]))]=(v["bytes"],v["sha256"])
 rr=pin(a.prior_reopen_guard,c["prior_reopen"]);rb=pin(a.prior_readback,c["prior_readback"]);pins.update({rr:c["prior_reopen"],rb:c["prior_readback"]})
 rj,bj=json.loads(rr.read_bytes()),json.loads(rb.read_bytes());w=bj["anatomy_in_editable"]
 need(rj["schema"]=="anuxeve.rare-tree.grounded-cambial-native-slot.v1" and rj["mode"]=="reopen" and rj["species"]==a.species and rj["edition"]==c["prior_edition"] and rj["result"]=="success" and rj["input_bytes_unchanged"] is True and
      rj["outputs"][rb.name]==info(c["prior_readback"]) and bj["master_sha256"]==c["prior"][1] and bj["source_unchanged"] is True and bj["source_proof_sha256"]==c["proof"][1] and len(bj["native_key_positions"])==20 and
      w["native_connected_components"]==1 and w["native_boundary_edges"]==0 and w["native_welded_parent_sockets"]==c["sockets"] and w["native_surface_vertices"]==c["nv"] and w["native_surface_faces"]==c["nf"],"exact actual prior grounded native chain")
 source=asymmetric/"asymmetric_root_bark_native_author_reopen.py";master=safe_file(a.master)
 if a.mode=="author":
  need(master.name==c["prior_name"] and file_id(master)==c["prior"] and a.master_sha==c["prior"][1] and all(q is None for q in (a.author_receipt,a.author_guard,a.author_receipt_sha,a.author_guard_sha)),"only exact earlier local grounded master")
  extra=[]
 else:
  ar,aj=receipt(a.author_receipt,a.author_receipt_sha);ag,gj=receipt(a.author_guard,a.author_guard_sha)
  need(gj["schema"]==SCHEMA and gj["result"]=="success" and gj["mode"]=="author" and gj["species"]==a.species and gj["edition"]==c["new_edition"] and gj["source_manifest_sha256"]==ASYMMETRIC_MANIFEST[1] and gj["prior_readback_sha256"]==c["prior_readback"][1] and gj["outputs"][ar.name]==info(file_id(ar)) and
       aj["edition"]==c["new_edition"] and aj["prior_master_sha256"]==c["prior"][1] and master.name==c["name"] and aj["new_master"]=={"name":master.name,**info(file_id(master))} and gj["outputs"][master.name]==info(file_id(master)) and a.master_sha==sha(master),"exact new actual asymmetric master and actual author chain")
  pins.update({ar:file_id(ar),ag:file_id(ag)})
  extra=["--author-receipt",str(ar),"--author-receipt-sha",a.author_receipt_sha]
 pins[master]=file_id(master)
 need(all(out not in q.parents and state not in q.parents for q in pins),"immutable source inputs outside fresh native output/state")
 for q,(n,h) in pins.items():bite(q,n,h)
 cmd=[str(S),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(source),"--","--species",a.species,"--mode",a.mode,"--old-stage",str(old),"--grounded-stage",str(ground),"--asymmetric-stage",str(asymmetric),"--cache",str(cache),"--old-source-proof",str(proof),"--new-source-proof",str(newp),"--prior-readback",str(rb),"--prior-reopen-guard",str(rr),"--master-sha",a.master_sha,"--out",str(out),*extra]
 fail=None
 try:lg,t,rss=run(cmd,a.mode,state)
 except BaseException as ex:fail=ex
 for q,(n,h) in pins.items():bite(q,n,h)
 need(sha(S)==NATIVE_SHA,"exact stock runtime unchanged")
 if fail is not None:raise fail
 if a.mode=="author":
  b=out/c["name"];j=out/c["name"].replace(".blend",".author.json")
  need({q.name for q in out.iterdir()}=={b.name,j.name} and lg.artist is not None and not lg.shots and 1_000_000<b.stat().st_size<FILES["author"],"actual new native asymmetric master only")
  d=json.loads(j.read_bytes());need(d["species"]==a.species and d["edition"]==c["new_edition"] and d["prior_master_sha256"]==c["prior"][1] and d["source_proof_sha256"]==c["new_proof"][1] and
   [q["sha256"] for q in d["keys"]]==[q["new_sha"] for q in bank["keys"]] and d["bark_fields"]=={label:q["new"] for label,q in bank["bark_fields"].items()} and d["local_field_witness"]==bank["local_field_witness"] and
   d["new_master"]=={"name":b.name,**info(file_id(b))} and lg.artist["master"]==d["new_master"] and d["protected_scene_sha256"]==bj["protected_scene_sha256"],"actual asymmetric native edit and exact independently witnessed keys/fields, all other scene preserved")

 else:
  b=out/"Native-Lifecycle-Readback.json";dates=[1,82,233,382,447,506,552,c["peak"],585,615,640];need({q.name for q in out.iterdir()}=={b.name} and lg.artist is None and lg.shots==dates,"actual eleven-date asymmetric native readback only")
  d=json.loads(b.read_bytes());ds=d["frames"];w=d["anatomy_in_editable"];need(d["source_unchanged"] is True and d["species"]==a.species and d["edition"]==c["new_edition"] and d["master_sha256"]==a.master_sha and d["source_proof_sha256"]==c["new_proof"][1] and d["protected_scene_sha256"]==bj["protected_scene_sha256"] and [q["frame"] for q in ds]==dates and
   [q["sha256"] for q in d["native_key_positions"]]==[q["new_sha"] for q in bank["keys"]] and d["bark_fields"]=={label:q["new"] for label,q in bank["bark_fields"].items()} and w["native_connected_components"]==1 and w["native_boundary_edges"]==0 and w["native_welded_parent_sockets"]==c["sockets"] and len(w["native_root_burial_f506"])==len(w["native_root_burial_f615"])==7,"actual new grounded wood, original full seasonal life rig, and bark fields")

 result={"schema":SCHEMA,"species":a.species,"edition":c["new_edition"],"mode":a.mode,"result":"success","source_manifest_sha256":ASYMMETRIC_MANIFEST[1],"prior_master_sha256":c["prior"][1],"prior_readback_sha256":c["prior_readback"][1],"prior_reopen_guard_sha256":c["prior_reopen"][1],"native_binary_sha256":NATIVE_SHA,"input_bytes_unchanged":True,"guards":lg.guard,"native_wall_seconds":t,"peak_sampled_descendant_rss_kib":rss,"outputs":{q.name:info(file_id(q)) for q in out.iterdir()},"scope":"No render or binary transfer. Additive exact asymmetric roots and bark only."}
 q=state/"Asymmetric-Root-Bark-Native-Guard-Receipt.json"
 with q.open("x") as o:json.dump(result,o,sort_keys=True,indent=2)
 print(json.dumps({"receipt_sha256":sha(q),"outputs":result["outputs"],"wall_s":t,"peak_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
