#!/usr/bin/env python3
"""Author/reopen an exact new additive grounded cambial revision under unchanged stock resource and network guards. No rendering."""
import argparse,ctypes as C,errno,hashlib,json,os,re,resource,selectors,shutil,signal,socket,stat,struct,subprocess,sys,time
from pathlib import Path

NATIVE_SHA="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
S=Path("/usr/bin/blender")
AS={"author":5*1024**3,"reopen":6*1024**3};FILES={"author":80_000_000,"reopen":1_000_000};WALL={"author":210,"reopen":135}
TOKEN="rare-grounded-cambial-native-no-render-v1"
SCHEMA="anuxeve.rare-tree.grounded-cambial-native-slot.v1"
COMMON={
 "grounded_root_relief.py":(10653,"7dae240604da880ae041bf734400be7e90e8c427ec8c59afcb54a16d8361bf21"),
 "grounded_bark.py":(9867,"3165cb306535a35afc29c6e187a5b6a5f30b97caf7527ca63d391de99efdf3bc"),
 "author_grounded_cambial.py":(13813,"18050f775c89739cbf81554f6805d085a1ebd156c310e99d97842ba96089e999"),
 "reopen_grounded_cambial.py":(5690,"baa9f9adcc10a217df1969af4244da4cacaba71e867bcee962018b3c797144d1")}
CFG={
 "ginkgo":{"proof":(37809,"f8e6dd4c1e1bc5a174e7ea9da2ea577bbaebac71449e9b472e88e2b726dc6109"),"stage":(3301,"ffe48e8464b57645251ad246c9a33cc7aa6c69b4d747c2e0c2e42da0c32aa71d"),"cache_manifest":(4732,"2888154105dbeaa30751b839f484ecbfc9187ae308399b39dd5234c9cd095481"),"prior_name":"Autumn-Gold-Ginkgo-Cambial-Crown-v5.1.blend","prior_clean":(55144158,"c77ef4d4bb428187cd5f4fa9e7c318478c06314e6cfa081d7ae9d7b46800254e"),"prior_raw_sha":"c505615d04b68a2f36a7980f2fb75a18e9f5af43ad304e43fbd2ba66da5ea57d","prior_author":(1845,"12cc17e71c7cbdde32b212a4818a6880016a7669278a91219a4b2430e543b1f4"),"prior_meta":(2048,"5489f6783e038f5de1ca8e72359aeceae26a940f14b25671cff8170a6fb85e24"),"prior_reopen":(2201,"794c38208aeb69b4d95129d235c927ea77adbd3226ad394b386d1cff2c5b6df4"),"prior_readback":(16057,"a5ab9fe6bedf452049cbc4d9648a3161e60c57fafb8424907b0d562b2b14f1a2"),"prior_edition":"5.1","new_edition":"native-v5.2","name":"Autumn-Gold-Ginkgo-Grounded-Cambial-Crown-v5.2.blend","peak":572,"nv":529964,"nf":572794,"sockets":19091},
 "sweetgum":{"proof":(35179,"31a3d104c512862d3a5398eec1b8059736b3e3985903ebdb72a2d791907b92ca"),"stage":(3051,"c0b080f1e27f3cd13c918ee83d364c0c0ef6d1ff0257d2155270210d615f3555"),"prior_name":"American-Sweetgum-Cambial-Crown-v4.blend","prior_clean":(34353187,"ee4547f1bf104ca9c6613f79e2ad62ade1256e322875e9013457152b1835481b"),"prior_raw_sha":"734d8b43a5375919cd1ecb705d56e6cf2bfa16e450b057e964e16495e7635f04","prior_author":(1637,"f6dfcb921aad72fdf6111c40bb69055f6d94b49f511e84ac7a3d306a9682192e"),"prior_meta":(1848,"bc3540cd0c245cf7c731d18cd617110b5c9a6c5bd5c20cc459f4299ea4b80b8c"),"prior_edition":"4","new_edition":"native-v4.1","name":"American-Sweetgum-Grounded-Cambial-Crown-v4.1.blend","peak":566,"nv":290447,"nf":308379,"sockets":5864}}
TOPO=("Geometry-Metadata.json","Dense-Vertex-Map.i32le","Face-Offsets.i32le","Face-Indices.i32le","Face-Material-Roles.i32le","Original-Organ-Rows.json")
RSS_EARLY_KIB=2368*1024
RAW_LIMIT=16*1024**2
HEAD_LIMIT=12*1024
TAIL_LIMIT=64*1024
PREFIXES=(b"RARE_GUARD_EXEC",b"RARE_NATIVE_EDITABLE",b"RARE_NATIVE_READBACK")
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
            print("Native rare-tree traversal proved eleven evaluated dates.",flush=True)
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
 for n in ("revision-stage","source-stage","cache","source-proof","master","out","state","prior-author-guard","prior-metadata","prior-clean-reopen","prior-readback"):
  p.add_argument("--"+n,type=Path,required=True)
 for n in ("master-sha","prior-clean-reopen-sha","prior-readback-sha"):p.add_argument("--"+n,required=True)
 for n in ("author-receipt","author-guard"):p.add_argument("--"+n,type=Path)
 for n in ("author-receipt-sha","author-guard-sha"):p.add_argument("--"+n)
 a=p.parse_args();c=CFG[a.species];rev=path_dir(a.revision_stage);stage=path_dir(a.source_stage);cache=path_dir(a.cache);out=path_dir(a.out,True);state=path_dir(a.state,True)
 dirs=(rev,stage,cache,out,state);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs) for y in dirs[i+1:]),"disjoint exact source/cache and fresh native output/state")
 need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2,"same 6 GiB available floor")
 need(shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(state).free>=100*1024**2 and sha(S)==NATIVE_SHA,"exact stock runtime and unchanged disk floor")
 pins={pin(rev/n,x):x for n,x in COMMON.items()};proof=pin(a.source_proof,c["proof"]);pins[proof]=c["proof"];pr=json.loads(proof.read_bytes())
 need(pr["species"]==a.species and pr["old_master_sha256"]==c["prior_clean"][1] and pr["source_relief_sha256"]==COMMON["grounded_root_relief.py"][1] and pr["bark_source_sha256"]==COMMON["grounded_bark.py"][1],"exact actual grounded source proof")
 old=pin(stage/"source-manifest.json",c["stage"]);pins[old]=c["stage"];oldj=json.loads(old.read_bytes())
 for n,x in oldj["files"].items():q=pin(stage/n,(x["bytes"],x["sha256"]));pins[q]=(x["bytes"],x["sha256"])
 if a.species=="ginkgo":
  cm=pin(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json",c["cache_manifest"]);pins[cm]=c["cache_manifest"];members=json.loads(cm.read_bytes())["members"];need(len(members)==34,"exact existing independent source cache")
 else:members=pr["original_topology_members"];need(set(members)==set(TOPO),"original pure source topology source closure")
 for n in TOPO:
  x=members[n];q=pin(cache/n,(x["bytes"],x["sha256"]));pins[q]=(x["bytes"],x["sha256"])
 # Exact previous native author and metadata-only portable derivative; the actual
 # independent clean reopen is mandatory. Sweetgum accepts only a supplied actual
 # clean reopen receipt under the previously verified unchanged readback schema;
 # it is not yet presumed to exist.
 pa=pin(a.prior_author_guard,c["prior_author"]);pm=pin(a.prior_metadata,c["prior_meta"]);pins.update({pa:c["prior_author"],pm:c["prior_meta"]})
 rr,rj=receipt(a.prior_clean_reopen,a.prior_clean_reopen_sha);rb,bj=receipt(a.prior_readback,a.prior_readback_sha)
 if "prior_reopen" in c:need(file_id(rr)==c["prior_reopen"] and file_id(rb)==c["prior_readback"],"exact already witnessed prior Ginkgo clean reopen")
 pins.update({rr:file_id(rr),rb:file_id(rb)});pj=json.loads(pa.read_bytes());mj=json.loads(pm.read_bytes())
 schema=f"anuxeve.rare-tree-cambial-author-native-slot.{a.species}.v{c['prior_edition']}"
 cs=f"anuxeve.rare-trees.cambial.{a.species}.v{c['prior_edition']}"
 need(pj["schema"]==schema and pj["result"]=="success" and pj["outputs"][c["prior_name"]]["sha256"]==c["prior_raw_sha"] and mj["schema"]==cs+".lossless-ui-portability" and mj["original_compressed"]["sha256"]==c["prior_raw_sha"] and mj["clean_compressed"]==info(c["prior_clean"]) and mj["non_ui_decoded_bytes_equal"] is True and mj["absolute_host_paths_remaining"]==0,"exact prior native and metadata-only proof")
 need(rj["schema"]==cs+".clean-native-reopen" and rj["result"]=="success" and rj["source_unchanged"] is True and rj["clean_master_sha256"]==c["prior_clean"][1] and rj["original_guarded_author_receipt_sha256"]==c["prior_author"][1] and rj["ui_only_metadata_receipt_sha256"]==c["prior_meta"][1] and rj["source_manifest_sha256"]==c["stage"][1] and rj["outputs"][rb.name]==info(file_id(rb)) and bj["master_sha256"]==c["prior_clean"][1],"prior independent native clean reopen evidence")
 w=bj["anatomy_in_editable"];need(w["native_connected_components"]==1 and w["native_boundary_edges"]==0 and w["native_welded_parent_sockets"]==c["sockets"] and w["native_surface_vertices"]==c["nv"] and w["native_surface_faces"]==c["nf"],"prior exact continuous anatomical mesh evidence")
 master=safe_file(a.master)
 if a.mode=="author":
  need(master.name==c["prior_name"] and (master.stat().st_size,a.master_sha)==c["prior_clean"] and sha(master)==a.master_sha and all(q is None for q in (a.author_receipt,a.author_guard,a.author_receipt_sha,a.author_guard_sha)),"only exact previous portable native source")
  source=rev/"author_grounded_cambial.py";extra=[]
 else:
  ar,arj=receipt(a.author_receipt,a.author_receipt_sha);ag,agj=receipt(a.author_guard,a.author_guard_sha)
  need(agj["schema"]==SCHEMA and agj["result"]=="success" and agj["mode"]=="author" and agj["species"]==a.species and agj["source_proof_sha256"]==c["proof"][1] and agj["prior_clean_master_sha256"]==c["prior_clean"][1] and agj["outputs"][ar.name]==info(file_id(ar)) and
    arj["prior_portable_master_sha256"]==c["prior_clean"][1] and arj["source_proof_sha256"]==c["proof"][1] and arj["species"]==a.species and arj["edition"]==c["new_edition"] and arj["native_master"]==master.name==c["name"] and arj["native_master_sha256"]==a.master_sha and sha(master)==a.master_sha and agj["outputs"][master.name]==info(file_id(master)),"exact newly authored additive current source")
  pins.update({ar:file_id(ar),ag:file_id(ag)});source=rev/"reopen_grounded_cambial.py";extra=["--master-sha",a.master_sha,"--author-receipt",str(ar),"--author-receipt-sha",a.author_receipt_sha]
 pins[master]=file_id(master)
 need(all(out not in q.parents and state not in q.parents for q in pins),"immutable inputs outside native output and state")
 for q,(sz,h) in pins.items():bite(q,sz,h)
 cmd=[str(S),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(source),"--","--species",a.species,"--source-stage",str(stage),"--cache",str(cache),"--source-proof",str(proof),"--source-proof-sha",c["proof"][1],"--out",str(out),*extra]
 failure=None
 try:lg,t,rss=run(cmd,a.mode,state)
 except BaseException as ex:failure=ex
 for q,(sz,h) in pins.items():bite(q,sz,h)
 need(sha(S)==NATIVE_SHA,"stock runtime unchanged")
 if failure is not None:raise failure
 if a.mode=="author":
  b=out/c["name"];r=out/c["name"].replace(".blend",".author.json")
  need({q.name for q in out.iterdir()}=={b.name,r.name} and lg.artist is not None and not lg.shots and 1_000_000<b.stat().st_size<FILES["author"],"actual native edit and safe author receipts only")
  aout=json.loads(r.read_bytes());need(aout["edition"]==c["new_edition"] and aout["species"]==a.species and aout["prior_portable_master_sha256"]==c["prior_clean"][1] and aout["source_proof_sha256"]==c["proof"][1] and aout["native_master_sha256"]==sha(b) and aout["native_master_bytes"]==b.stat().st_size and lg.artist["native_master_sha256"]==sha(b) and len(aout["key_positions"])==20,"actual exact new source author")
 else:
  b=out/"Native-Lifecycle-Readback.json";vis=[1,82,233,382,447,506,552,c["peak"],585,615,640]
  need({q.name for q in out.iterdir()}=={b.name} and lg.artist is None and lg.shots==vis,"only actual native eleven-date readback")
  d=json.loads(b.read_bytes());need(d["edition"]==c["new_edition"] and d["master_sha256"]==a.master_sha and d["source_unchanged"] is True and d["source_proof_sha256"]==c["proof"][1] and len(d["native_key_positions"])==20 and [q["frame"] for q in d["frames"]]==vis,"new exact independently reopened native keys and seasons")
  w=d["anatomy_in_editable"];need(w["native_connected_components"]==1 and w["native_boundary_edges"]==0 and w["native_welded_parent_sockets"]==c["sockets"] and len(w["native_root_burial_f506"])==len(w["native_root_burial_f615"])==7,"actual native root continuity")
 outputs={q.name:info(file_id(q)) for q in out.iterdir()}
 result={"schema":SCHEMA,"result":"success","mode":a.mode,"species":a.species,"edition":c["new_edition"],"prior_clean_master_sha256":c["prior_clean"][1],"source_proof_sha256":c["proof"][1],"source_pins":{n:x[1] for n,x in COMMON.items()},"prior_source_manifest_sha256":c["stage"][1],"native_binary_sha256":NATIVE_SHA,"input_bytes_unchanged":True,"guards":lg.guard,"native_wall_seconds":t,"peak_sampled_descendant_rss_kib":rss,"outputs":outputs,"scope":"Guarded new authored master or independent native reopen only. No render, no transfer, no prior master overwrite."}
 q=state/"Grounded-Cambial-Native-Guard-Receipt.json"
 with q.open("x") as o:json.dump(result,o,sort_keys=True,indent=2)
 print(json.dumps({"receipt_sha256":sha(q),"outputs":outputs,"wall_s":t,"peak_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
