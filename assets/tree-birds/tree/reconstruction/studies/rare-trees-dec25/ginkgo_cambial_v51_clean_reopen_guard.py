#!/usr/bin/env python3
"""Guard only a read-only native reopen of exact separately sanitized masters. No rendering."""
import argparse,ctypes as C,errno,hashlib,json,os,re,resource,selectors,shutil,signal,socket,stat,struct,subprocess,sys,time
from pathlib import Path

NATIVE_SHA="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
S=Path("/usr/bin/blender")
AS={"reopen":6*1024**3};FILES={"reopen":1_000_000};WALL={"reopen":135}
AUTH_SCHEMA="anuxeve.rare-tree-cambial-author-native-slot.ginkgo.v5.1"
CLEAN_SCHEMA="anuxeve.rare-trees.cambial.ginkgo.v5.1.lossless-ui-portability"
SCHEMA="anuxeve.rare-trees.cambial.ginkgo.v5.1.clean-native-reopen"
TOKEN="rare-ginkgo-cambial-v51-portable-clean-reopen-only"
VISITS=[1,82,233,382,447,506,552,572,585,615,640]
CONFIG={
 "ginkgo":{"name":"Autumn-Gold-Ginkgo-Cambial-Crown-v5.1.blend",
 "raw":(55144246,"c505615d04b68a2f36a7980f2fb75a18e9f5af43ad304e43fbd2ba66da5ea57d"),
 "author":(1845,"12cc17e71c7cbdde32b212a4818a6880016a7669278a91219a4b2430e543b1f4"),
 "clean":(55144158,"c77ef4d4bb428187cd5f4fa9e7c318478c06314e6cfa081d7ae9d7b46800254e"),
 "meta":(2048,"5489f6783e038f5de1ca8e72359aeceae26a940f14b25671cff8170a6fb85e24"),
 "manifest":(3301,"ffe48e8464b57645251ad246c9a33cc7aa6c69b4d747c2e0c2e42da0c32aa71d")}}
REOPEN=(15554,"ef75a99357d8b895aa9d723b11d6b46a2f94684f5d8008d71a888cb70149788c")
CACHE_SHA="2888154105dbeaa30751b839f484ecbfc9187ae308399b39dd5234c9cd095481"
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
def main():
 if len(sys.argv)>=4 and sys.argv[1]=="--_guarded-child":
    child([int(x) for x in sys.argv[3].split(",")],sys.argv[2],sys.argv[4:],probe=False);return
 p=argparse.ArgumentParser();p.add_argument("--approved-reopen",choices=[TOKEN],required=True);p.add_argument("--species",choices=tuple(CONFIG),required=True)
 for k in ("stage","out","state","clean-master","metadata-receipt","author-receipt"):p.add_argument("--"+k,type=Path,required=True)
 a=p.parse_args();j=CONFIG[a.species];stage=path_dir(a.stage);out=path_dir(a.out,True);work=path_dir(a.state,True)
 ds=(stage,out,work);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(ds) for y in ds[i+1:]),"disjoint fresh source/native state/published receipts")
 need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2,"safe 6 GiB host memory floor")
 need(shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2 and sha(S)==NATIVE_SHA,"exact stock Blender/disk floor")
 clean=pin(a.clean_master,j["clean"]);n=j["name"];need(clean.name==n,"exact clean same master basename only")
 ar=pin(a.author_receipt,j["author"]);mr=pin(a.metadata_receipt,j["meta"]);mr0=json.loads(mr.read_bytes());ar0=json.loads(ar.read_bytes())
 need(mr0["schema"]==CLEAN_SCHEMA and mr0["actual_source_cache_manifest_sha256"]==CACHE_SHA and mr0["author_guard_sha256"]==j["author"][1] and mr0["species"]==a.species and mr0["original_compressed"]==info(j["raw"]) and mr0["clean_compressed"]==info(j["clean"]) and
      mr0["non_ui_decoded_bytes_equal"] is True and mr0["absolute_host_paths_remaining"]==0 and mr0["only_reencoded_frame"]["native_frame_index"]==3 and
      mr0["replacement"]=="//" and mr0["ui_field"]["structure"]=="FileSelectParams" and mr0["ui_field"]["member"]=="dir[1090]","exact proven UI-only portability receipt")
 need(ar0["schema"]==AUTH_SCHEMA and ar0["exact_source_cache_manifest_sha256"]==CACHE_SHA and ar0["mode"]=="author" and ar0["species"]==a.species and ar0["result"]=="success" and ar0["blender_sha256"]==NATIVE_SHA and
      ar0["outputs"][n]==info(j["raw"]) and ar0["input_bytes_unchanged"] is True,"exact original author chain")
 man=pin(stage/"source-manifest.json",j["manifest"]);m=json.loads(man.read_bytes())
 inputs={stage/k:(m["files"][k]["bytes"],m["files"][k]["sha256"]) for k in ("botanical_geometry.py","botanical_presets.py","botanical_nodes.py","cambial_geometry.py","cambial_v51_cache.py","author_rare_tree.py","reopen_rare_tree.py")}
 need(inputs[stage/"reopen_rare_tree.py"]==REOPEN and ar0["source_pins"]=={q.name:b[1] for q,b in inputs.items()},"same exact botanical rig and native readback program")
 pins={**inputs,clean:j["clean"],ar:j["author"],mr:j["meta"],man:j["manifest"]}
 need(all(out not in q.parents and work not in q.parents for q in pins),"immutable inputs outside native output/state")
 for q,(sz,h) in pins.items():bite(q,sz,h)
 cmd=[str(S),"--background","--factory-startup","--disable-autoexec","-t","2",str(clean),"--python-exit-code","17","--python",str(stage/"reopen_rare_tree.py"),"--",
      "--species",a.species,"--master-sha",j["clean"][1],"--cache-manifest-sha",CACHE_SHA,"--out",str(out)]
 fail=None
 try:lg,t,rss=run(cmd,"reopen",work)
 except BaseException as ex:fail=ex
 for q,(sz,h) in pins.items():bite(q,sz,h)
 need(sha(S)==NATIVE_SHA,"Blender changed")
 if fail is not None:raise fail
 x=out/"Native-Lifecycle-Readback.json"
 need({q.name for q in out.iterdir()}=={x.name} and lg.shots==VISITS and lg.artist is None and safe_file(x)==x and 500<x.stat().st_size<80*1024,"only eleven-date exact native readback output")
 d=json.loads(x.read_bytes())
 need(d["edition"]=="native-v5.1" and d["exact_source_cache_manifest_sha256"]==CACHE_SHA and d["species"]==a.species and d["source_unchanged"] is True and d["master_sha256"]==j["clean"][1] and
    [z["frame"] for z in d["frames"]]==VISITS and bool(d["anatomy_in_editable"]),"clean source evaluated witness mismatch")
 count={z["frame"]:z["native_organ_counts"].get("leaf",0) for z in d["frames"]}
 need(count[506]>65000 and count[572]>=.95*count[506] and count[615]<=350 and count[640]>65000,"actual Ginkgo seasonal crown and annual return")
 g=d["anatomy_in_editable"];need(g["native_connected_components"]==1 and g["male_only"] is True and g["short_shoot_axes"]==14440 and g["native_surface_vertices"]==529964 and g["native_surface_faces"]==572794 and g["native_closed_edges"]==1102756 and g["native_boundary_edges"]==0 and g["native_welded_parent_sockets"]==19091 and len(g["native_root_burial_f506"])==len(g["native_root_burial_f615"])==7,"actual clean native closed anatomical surface and embedded root witness")
 result={"schema":SCHEMA,"species":a.species,"result":"success","mode":"reopen","original_author_sha256":j["raw"][1],"clean_master_sha256":j["clean"][1],
         "ui_only_metadata_receipt_sha256":j["meta"][1],"original_guarded_author_receipt_sha256":j["author"][1],
         "source_manifest_sha256":j["manifest"][1],"exact_source_cache_manifest_sha256":CACHE_SHA,"source_pins":ar0["source_pins"],
         "blender_sha256":NATIVE_SHA,"source_unchanged":True,"guard_effective":lg.guard,
         "native_wall_seconds":t,"peak_sampled_descendant_rss_kib":rss,"outputs":{x.name:{"bytes":x.stat().st_size,"sha256":sha(x)}},
         "scope":"Exact independently proved portable clean master reopened at eleven native evaluated ages/seasons; no save or shaded render."}
 receipt=work/"Rare-Cambial-V51-Clean-Reopen-Guard-Receipt.json"
 with receipt.open("x") as file:json.dump(result,file,sort_keys=True,indent=2)
 print(json.dumps({"receipt_sha256":sha(receipt),"readback_sha256":sha(x),"species":a.species,"wall_s":t,"peak_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
