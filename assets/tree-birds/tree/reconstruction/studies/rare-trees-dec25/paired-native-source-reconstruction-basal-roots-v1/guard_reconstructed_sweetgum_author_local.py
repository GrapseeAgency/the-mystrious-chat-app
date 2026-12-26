#!/usr/bin/env python3
"""New Sweetgum source reconstruction author guard; original bounded supervisor retained, no render/overwrite."""
import argparse,ctypes as C,errno,hashlib,json,os,re,resource,selectors,shutil,signal,socket,stat,struct,subprocess,sys,time
from pathlib import Path

NATIVE_SHA="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
S=Path('/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender')
PINS_BY_SPECIES={"sweetgum":{
  "botanical_geometry.py":(19121,"f8a2cccd8f3057bb600c48934014ccfccf306254149ea4a5575ce2bb68e58dcf"),
  "botanical_presets.py":(5283,"857d9d0ba8be609e428f0e7b53b145c8c76be55ffea6fd9bd1e078d9d45e2748"),
  "botanical_nodes.py":(8002,"c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937"),
  "cambial_geometry.py":(17913,"c60c94e35358a8b8d5da2cf6ee58672907bb214e302c9bd2efac711069f3ec67"),
  "author_rare_tree.py":(27955,"59ad1e8897685c020f8b39c54d7f86feae2d74509f81fd1c18c6961aa36a25d5"),
  "reopen_rare_tree.py":(14248,"efeca5bd74e32693407d907b971d8a81a8a78c7ef87069489508a37f8ef82695")
 }}
NAMES={"sweetgum":"American-Sweetgum-Cambial-Crown-v4.blend"}
AS={"author":5*1024**3,"reopen":6*1024**3}
FILES={"author":80_000_000,"reopen":1_000_000}
WALL={"author":210,"reopen":135}
STAMP="anuxeve.rare-tree-cambial-author-native-slot.sweetgum.v4"
EXPECTED_VISITS={"sweetgum":[1,82,233,382,447,506,552,566,585,615,640]}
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

STAGE_SHA="90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb"
CACHE_SHA="6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb"
BARK_SHA="608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240"
NAME="American-Sweetgum-Rooted-Reconstruction-v1.blend"
PERMIT="ROOT_GRANTED_SWEETGUM_RECONSTRUCTED_BASAL_ROOTS_V1_AUTHOR_ONLY"
def verify_input(stage,cache,bark):
    m=stage/"source-stage-manifest.json"
    _,j=seal(m,STAGE_SHA)
    need(j["schema"]=="anuxeve.sweetgum.rooted-reconstruction-v1.native-source-stage" and j["actual_source_adult_gate_sha256"]=="04c88419ed25c3d063aa9b8fa1b01dd0deba52bad0af1ad5c97a920a0bfcbeb9" and j["actual_source_lifecycle_gate_sha256"]=="b54e63198f4b21943db837cfee8efa762e951448f68c3281a08d4295f3073d72","actual previously verified source gates")
    need(set(x.name for x in stage.iterdir())==set(j["files"])|{m.name},"exact source stage roster")
    for n,v in j["files"].items():bite(stage/n,v["bytes"],v["sha256"])
    sys.path.insert(0,str(stage));sys.dont_write_bytecode=True
    try:
        from reconstructed_source_cache import manifest
        from reconstructed_bark_assembly import bark_manifest
        cm=manifest(cache,"sweetgum",CACHE_SHA);bm=bark_manifest(bark,"sweetgum",CACHE_SHA,BARK_SHA)
    finally:sys.path.pop(0)
    need(tuple(cm["expected_source_counts"])==(290461,308409,5865,49737,396) and bm["vertices"]==290461,"complete exact actual candidate geometry and physical bark source")
    return j
def main():
    if len(sys.argv)>=4 and sys.argv[1]=="--_guarded-child":
        child([int(v) for v in sys.argv[3].split(",")],sys.argv[2],sys.argv[4:],probe=False)
        return
    p=argparse.ArgumentParser(description="Sweetgum exact new reconstructed physical roots and source bark author; only root coordinated, no render.")
    p.add_argument("--permit",choices=(PERMIT,),required=True)
    for n in ("stage","cache","bark","out","state"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();stage=path_dir(a.stage);cache=path_dir(a.cache);bark=path_dir(a.bark);out=path_dir(a.out,True);work=path_dir(a.state,True)
    dirs=(stage,cache,bark,out,work)
    need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs) for y in dirs[i+1:]),"all actual source/output/state directories disjoint")
    need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2,"original native 6 GiB available host floor")
    need(shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2 and sha(S)==NATIVE_SHA,"exact root-coordinated runtime and original disk floor")
    j=verify_input(stage,cache,bark)
    cmd=[str(S),"--background","--factory-startup","--disable-autoexec","-t","2","--python-exit-code","17","--python",str(stage/"author_rare_tree.py"),"--",
         "--species","sweetgum","--out",str(out/NAME),"--cache",str(cache),"--cache-manifest-sha",CACHE_SHA,"--bark",str(bark),"--bark-manifest-sha",BARK_SHA]
    fail=None
    try:lg,t,rss=run(cmd,"author",work)
    except BaseException as ex:fail=ex
    verify_input(stage,cache,bark);need(sha(S)==NATIVE_SHA,"runtime source immutable")
    if fail is not None:raise fail
    x=out/NAME;att=x.with_suffix(".author.json")
    need(set(q.name for q in out.iterdir())=={x.name,att.name} and lg.artist is not None and not lg.shots,"exact fresh master and author receipt")
    need(safe_file(x)==x and safe_file(att)==att and 1_000_000<x.stat().st_size<FILES["author"] and 200<att.stat().st_size<96*1024,"bounded newly authored result")
    h=sha(x);ar=json.loads(att.read_bytes());bp=ar["actual_rooted_bark_source"]
    need(lg.artist["native_master"]==NAME and lg.artist["native_master_sha256"]==h and lg.artist["native_master_bytes"]==x.stat().st_size and ar["native_master_sha256"]==h and
         ar["edition"]=="native-source-reconstruction-basal-roots-v1" and ar["exact_new_source_cache_sha256"]==CACHE_SHA and bp["source_bark_cache_sha256"]==BARK_SHA and
         bp["actual_native_atlas_packed"] is True and set(bp["actual_native_chart_attributes"])=={"cambial_bark_axis_flow","cambial_bark_birth_age","living_bark_radial_metres","living_bark_axial_metres"} and
         ar["source_script_sha256"]=={n:v["sha256"] for n,v in j["files"].items()} and ar["continuous_cambial_surface"]["total_wood_vertices"]==290461 and
         ar["continuous_cambial_surface"]["faces"]==308409 and ar["continuous_cambial_surface"]["welded_parent_sockets"]==5864 and ar["total_leaf_seats"]==49737,
         "actual newly authored root/ring and native chart provenance")
    receipt={"schema":"anuxeve.sweetgum.reconstructed-basal-roots-v1.native-author-guard","scope":"Actual local author only; lost R10C/R11 not restored, independent native reopen and art acceptance required.",
             "mode":"author","result":"success","species":"sweetgum","source_stage_sha256":STAGE_SHA,"source_cache_sha256":CACHE_SHA,"source_bark_cache_sha256":BARK_SHA,
             "blender_sha256":NATIVE_SHA,"wall_s":t,"sampled_peak_rss_kib":rss,"effective_guard":lg.guard,
             "outputs":{q.name:{"bytes":q.stat().st_size,"sha256":sha(q)} for q in (x,att)}}
    dst=work/"Sweetgum-Reconstructed-Native-Author-Guard.json"
    with dst.open("x") as f:json.dump(receipt,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps({"actual_new_native_sha256":h,"actual_author_sha256":sha(att),"actual_guard_sha256":sha(dst),"wall_s":t},sort_keys=True),flush=True)
if __name__=="__main__":main()
