#!/usr/bin/env python3
"""Rare Tree pair: pinned bounded native author/reopen, never render or overwrite."""
import argparse,ctypes as C,errno,hashlib,json,os,re,resource,selectors,shutil,signal,socket,stat,struct,subprocess,sys,time
from pathlib import Path

NATIVE_SHA="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
S=Path('/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender')
PINS_BY_SPECIES={"ginkgo":{
  "botanical_geometry.py":(23491,"28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4"),
  "botanical_presets.py":(5832,"5e93cdef93fb6f8a27ba070d703ded6cf38a36e5465bd84d9999993d8fef4d74"),
  "botanical_nodes.py":(8002,"c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937"),
  "cambial_geometry.py":(17913,"c60c94e35358a8b8d5da2cf6ee58672907bb214e302c9bd2efac711069f3ec67"),
  "cambial_v51_cache.py":(11177,"7050555b94e1c9f8e29191c8f7b58192f812d07b1ac8fe6d5acd66089f68c64a"),
  "author_rare_tree.py":(29444,"a1919ab9d2f48249529746ce8b5f12adf7529f24d86956ee02a7913756dbc23e"),
  "reopen_rare_tree.py":(15554,"ef75a99357d8b895aa9d723b11d6b46a2f94684f5d8008d71a888cb70149788c")
 }}
NAMES={"ginkgo":"Autumn-Gold-Ginkgo-Cambial-Crown-v5.1.blend"}
AS={"author":5*1024**3,"reopen":6*1024**3}
FILES={"author":80_000_000,"reopen":1_000_000}
WALL={"author":210,"reopen":135}
STAMP="anuxeve.rare-tree-cambial-author-native-slot.ginkgo.v5.1"
EXPECTED_VISITS={"ginkgo":[1,82,233,382,447,506,552,572,585,615,640]}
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
    need(cmd and cmd[0]==str(S) and sha(Path(cmd[0]))==NATIVE_SHA,"exec outside pinned Blender blocked")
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
def seal(p,h):
    p=safe_file(p);need(hex_ok(h) and p.stat().st_size<96*1024 and sha(p)==h,"receipt independently pinned")
    return p,json.loads(p.read_bytes())
def validated_cache(cache,expected_sha):
    p,j=seal(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json",expected_sha)
    need(j["schema"]=="anuxeve.rare-tree.ginkgo-cambial-v5.1.exact-source-cache" and j["sealed_v5_source_manifest_sha256"]=="4b88995827abc22235fa5710730b71251a300fbaa7a1bbb3058fb6b43354c3f5" and j["cambial_geometry_sha256"]=="c60c94e35358a8b8d5da2cf6ee58672907bb214e302c9bd2efac711069f3ec67" and
         (j["vertices"],j["faces"],j["axes"])==(529964,572794,19092),"exact source-cache lineage and geometry")
    keyages=[0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.860,.906,.955,1.]
    cams=[0.,.088,.221,.36,.52,.68,.86,1.]
    need(j["keyages"]==keyages and j["camera_ages"]==cams,"same exact twenty geometry shape keys and eight camera ages")
    fmt=lambda a:format(a,".3f").replace(".","p")
    names={"Geometry-Metadata.json","Original-Organ-Rows.json","Dense-Vertex-Map.i32le","Face-Offsets.i32le","Face-Indices.i32le","Face-Material-Roles.i32le"}|{"Wood-Age-"+fmt(a)+".f32le" for a in keyages}|{"Camera-Age-"+fmt(a)+".f64le" for a in cams}
    need(set(j["members"])==names and {q.name for q in cache.iterdir()}==names|{p.name},"exact full generated source cache inventory")
    pins={}
    for k,row in j["members"].items():
        q=cache/k;need(set(row)=={"bytes","sha256"} and type(row["bytes"])==int and 0<row["bytes"]<80_000_000 and hex_ok(row["sha256"]),"bounded exact input-cache member")
        bite(q,row["bytes"],row["sha256"]);pins[q]=(row["bytes"],row["sha256"])
    return p,pins
STAGE_SHA="5097c42924ba67e92829f7cdb4a5298147c1c33821a0a88412d2310eabbbd24f"
CACHE_SHA="def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a"
BARK_SHA="392aaab5e268dcc068efab3384ef5916785edb138fff62f3fd72892baaec0756"
NAME="Autumn-Gold-Ginkgo-Rooted-Reconstruction-v3.blend"
PERMIT="ROOT_GRANTED_GINKGO_RECONSTRUCTED_BASAL_ROOTS_V3_AUTHOR_ONLY"
def verify_input(stage,cache,bark):
    m=stage/"source-stage-manifest.json"
    _,j=seal(m,STAGE_SHA)
    need(j["schema"]=="anuxeve.ginkgo.rooted-reconstruction-v3.native-source-stage" and j["actual_source_adult_gate_sha256"]=="856e2edfc74fcde780650de17bcbbe2f2ffb9724a73d0465fa2450dd5ba5e443" and j["actual_source_lifecycle_gate_sha256"]=="e5b16c7e8995ecba83bd2da6f15a284a2e74a819e3f40e5e082384e8079f2009","actual previously verified source gates")
    need(set(x.name for x in stage.iterdir())==set(j["files"])|{m.name},"exact source stage roster")
    for n,v in j["files"].items():bite(stage/n,v["bytes"],v["sha256"])
    sys.path.insert(0,str(stage));sys.dont_write_bytecode=True
    try:
        from reconstructed_source_cache import manifest
        from reconstructed_bark_assembly import bark_manifest
        cm=manifest(cache,"ginkgo",CACHE_SHA);bm=bark_manifest(bark,"ginkgo",CACHE_SHA,BARK_SHA)
    finally:sys.path.pop(0)
    need(tuple(cm["expected_source_counts"])==(529990,572844,19092,82374,754) and bm["vertices"]==529990,"complete exact actual candidate geometry and physical bark source")
    return j
STOCK_SOURCE_SHA="9ed7a8e7e642e8a83839f3c51eb932edd164de0c8c1afbbb3cbcf9e6c215e4bb"
STOCK_SRC=Path(__file__).resolve().parent/"native_reconstructed_ginkgo_stock.py"
STOCK_PERMIT="ROOT_GRANTED_GINKGO_RECONSTRUCTED_BASAL_ROOTS_V3_INDEPENDENT_STOCK_ONLY"
def check_author(src,ar,ag,master_sha,author_sha,guard_sha):
    need(src.name==NAME and sha(src)==master_sha,"actual local authored reconstruction master exact")
    ar,r=seal(ar,author_sha);ag,g=seal(ag,guard_sha)
    need(r["native_master_sha256"]==master_sha and r["edition"]=="native-source-reconstruction-basal-roots-v3-ginkgo" and r["exact_new_source_cache_sha256"]==CACHE_SHA and
         r["actual_rooted_bark_source"]["source_bark_cache_sha256"]==BARK_SHA and g["schema"]=="anuxeve.ginkgo.reconstructed-basal-roots-v3.native-author-guard" and
         g["result"]=="success" and g["source_stage_sha256"]==STAGE_SHA and g["source_cache_sha256"]==CACHE_SHA and g["source_bark_cache_sha256"]==BARK_SHA and
         g["blender_sha256"]==NATIVE_SHA and g["outputs"][src.name]=={"bytes":src.stat().st_size,"sha256":master_sha} and
         g["outputs"][ar.name]=={"bytes":ar.stat().st_size,"sha256":author_sha},"actual local author/guard/master binding")
def main():
    if len(sys.argv)>=4 and sys.argv[1]=="--_guarded-child":
        child([int(v)for v in sys.argv[3].split(",")],sys.argv[2],sys.argv[4:],probe=False);return
    p=argparse.ArgumentParser()
    p.add_argument("--permit",choices=(STOCK_PERMIT,),required=True);p.add_argument("--scope",choices=("static","lifecycle"),required=True)
    for n in ("stage","cache","bark","out","state","master","author","author-guard"):p.add_argument("--"+n,type=Path,required=True)
    for n in ("master-sha","author-sha","author-guard-sha"):p.add_argument("--"+n,required=True)
    p.add_argument("--static",type=Path);p.add_argument("--static-sha");p.add_argument("--static-guard",type=Path);p.add_argument("--static-guard-sha")
    a=p.parse_args();stage=path_dir(a.stage);cache=path_dir(a.cache);bark=path_dir(a.bark);out=path_dir(a.out,True);work=path_dir(a.state,True);src=safe_file(a.master);ar=safe_file(a.author);ag=safe_file(a.author_guard)
    dirs=(stage,cache,bark,out,work)
    need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs) for y in dirs[i+1:]) and all(out not in q.parents and work not in q.parents for q in (src,ar,ag)),"disjoint immutable stock inputs/output/state")
    need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2 and sha(S)==NATIVE_SHA and sha(STOCK_SRC)==STOCK_SOURCE_SHA,"actual official pinned runtime, source and original floors")
    j=verify_input(stage,cache,bark);check_author(src,ar,ag,a.master_sha,a.author_sha,a.author_guard_sha)
    if a.scope=="static":
        need(all(x is None for x in (a.static,a.static_sha,a.static_guard,a.static_guard_sha)),"fresh independent static scope")
        expected=[0];name="Native-Static-Readback.json";static_binding=None
    else:
        sp,sr=seal(a.static,a.static_sha);sg,gr=seal(a.static_guard,a.static_guard_sha)
        need(sr["scope"]=="static" and sr["master_sha256"]==a.master_sha and sr["source_unchanged"] is True and
             gr["schema"]=="anuxeve.ginkgo.reconstructed-basal-roots-v3.native-stock-guard" and gr["scope"]=="static" and gr["master_sha256"]==a.master_sha and
             gr["actual_stock_sha256"]==a.static_sha and gr["source_stage_sha256"]==STAGE_SHA and gr["source_cache_sha256"]==CACHE_SHA and gr["source_bark_cache_sha256"]==BARK_SHA and gr["result"]=="success",
             "prior actual independent static success on exactly same new native")
        static_binding=(sp,sg);expected=[1,82,233,382,447,506,552,572,585,615,640];name="Native-Lifecycle-Readback.json"
    cmd=[str(S),"--background","--factory-startup","--disable-autoexec","-t","2",str(src),"--python-exit-code","17","--python",str(STOCK_SRC),"--","--scope",a.scope,
         "--species","ginkgo","--master-sha",a.master_sha,"--cache",str(cache),"--bark",str(bark),"--out",str(out)]
    failure=None
    try:lg,t,rss=run(cmd,"reopen",work)
    except BaseException as ex:failure=ex
    verify_input(stage,cache,bark);check_author(src,ar,ag,a.master_sha,a.author_sha,a.author_guard_sha)
    need(sha(S)==NATIVE_SHA and sha(STOCK_SRC)==STOCK_SOURCE_SHA,"exact immutable native stock source")
    if static_binding is not None:need(sha(static_binding[0])==a.static_sha and sha(static_binding[1])==a.static_guard_sha,"prior actual static evidence unchanged")
    if failure is not None:raise failure
    x=out/name;need({q.name for q in out.iterdir()}=={name} and lg.artist is None and lg.shots==expected,"actual fresh stock scope declaration")
    need(safe_file(x)==x and 500<x.stat().st_size<120*1024,"bounded actual native stock receipt")
    r=json.loads(x.read_bytes())
    need(r["scope"]==a.scope and r["master_sha256"]==a.master_sha and r["source_unchanged"] is True and r["actual_source_cache_sha256"]==CACHE_SHA and r["actual_source_bark_cache_sha256"]==BARK_SHA,"actual exact stock binding")
    if a.scope=="static":
        sr=r["actual_static_source_stock"];need(len(sr["actual_20_native_shape_keys"])==20 and len(sr["actual_native_metric_bark_fields"])==4 and sr["native_topology"]["native_surface_vertices"]==529990 and sr["native_topology"]["native_closed_edges"]==1102832 and sr["actual_native_role_materials_preserved"] is True,"whole actual static source/texture/geometry stock")
    else:
        need([q["frame"] for q in r["frames"]]==expected and r["anatomy_in_editable"]["native_connected_components"]==1 and len(r["anatomy_in_editable"]["native_root_burial_f506"])==7 and len(r["anatomy_in_editable"]["native_root_burial_f615"])==7,"all actual native lifecycle and physical root evidence")
    j={"schema":"anuxeve.ginkgo.reconstructed-basal-roots-v3.native-stock-guard","result":"success","scope":a.scope,"species":"ginkgo","master_sha256":a.master_sha,
       "source_stage_sha256":STAGE_SHA,"source_cache_sha256":CACHE_SHA,"source_bark_cache_sha256":BARK_SHA,"actual_stock_sha256":sha(x),"native_source_sha256":STOCK_SOURCE_SHA,"blender_sha256":NATIVE_SHA,
       "actual_prior_static_sha256":a.static_sha,"wall_s":t,"sampled_peak_rss_kib":rss,"effective_guard":lg.guard,"no_render_or_app_claim":True}
    dst=work/("Ginkgo-Reconstructed-Native-"+a.scope.capitalize()+"-Stock-Guard.json")
    with dst.open("x") as f:json.dump(j,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps({"scope":a.scope,"actual_stock_sha256":sha(x),"actual_stock_guard_sha256":sha(dst),"wall_s":t},sort_keys=True),flush=True)
if __name__=="__main__":main()
