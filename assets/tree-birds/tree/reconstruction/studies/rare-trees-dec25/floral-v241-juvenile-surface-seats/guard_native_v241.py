#!/usr/bin/env python3
"""Exact new V2.4.1 actual surface-seated lateral native author/reopen supervisor candidate; no render lane.
Run only with explicit root coordination. Restricts CPU, address space, file size,
network syscalls, host and process memory, time, output scope, and source pins.
Failure stops exact owned process group; no retry or guard substitution.
"""
import argparse,hashlib,json,os,re,resource,selectors,shutil,signal,socket,subprocess,sys,time,ctypes as C,errno
from pathlib import Path
NATIVE=Path("/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender")
NATIVE_SHA="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
PINS={'../floral-pair-engine-v2.3-root-ribs/surface_floor.py': '0af1f25cb147b66ae833d272f965ae4890dd5e579c232b6971c08c137933aae6', '../floral-pair-engine-v2.3-root-ribs/vascular_skin_final.py': '3f539ce04fe99716c49f1dd931ace09976474eb46dfc14d510c8d858544beea3', '../floral-pair-engine-v2.3-root-ribs/prior_plant_graph.py': '820dec2fde34c8165bfdd5aac2d513ff3c9ba6934748bdd6b95dd693fa9e6fb8', '../floral-pair-engine-v2.3-root-ribs/root_refinement.py': '17ad7b95a7eebeb0ecc6fb231287a208777d96d3a1200523b27abb7eb57d976f', '../floral-pair-engine-v2.3-root-ribs/bark_refinement.py': 'e03ba44cfcd10277b99ab9914904f71996dd87ad970bfea25a31f27f6057c476', '../floral-pair-engine-v2.3-root-ribs/phenology_verify_plan.py': '320126267fa28beea7c767963345d49879a446fe8d735d51fcde889a11fb148f', '../floral-pair-engine-v2.3-root-ribs/legacy_plant_graph.py': '2d300beca75c3ebbffc29b8ed2fb0c132fe28f17ec5ac581ce801db62147a406', '../floral-pair-engine-v2.3-root-ribs/plant_graph.py': '9a022a41639ca4fc48871733633434bb4b4b14f56fdd2ad83e577b1bfabb788e', '../floral-pair-engine-v2.3-root-ribs/vascular_skin.py': '42334478690845a255257e9b7a308e5daaa2888b897ce9e4a578b41f28d964a0', '../floral-pair-engine-v2.3-root-ribs/native_anatomy.py': '82e5e207684d5612eaeba841cc6e3da67a00a0e1f1941c3cd7797ba100636dc2', '../floral-pair-engine-v2.3-root-ribs/graph_text_codec.py': 'b9d15c3f33d4b5e5794023c1b51928971722b50e47f4ad6207431681f3e7c641', '../floral-pair-engine-v2.3-root-ribs/animation_plan.py': 'fc293e1b68f762e33c1858392e818bc5fa1189a261d63db7f5db1850da6f0fe7', '../floral-pair-engine-v2.3-root-ribs/organs.py': '379798010a235cff6ba4f3065267a575cb99ca31954b909350a7b95796a0b74d', '../floral-pair-engine-v2.3-root-ribs/author.py': '25680aecbc3738903ae302eb700c8c6b6165049ebcf2752b962f6125204f7bbb', '../floral-pair-engine-v2.3-root-ribs/verify_native.py': 'ddcbd4f37f18d00361b5ce47874dac7378deb6a2dc5dcb56fe480ba0360c5949', '../floral-pair-engine-v2.3-root-ribs/guard_native_author.py': '02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60', '../floral-v24-juvenile-persistence/author_v24.py': 'c84797dc5178dd22d322f0aa47630dd644b3a658e41304a9818a6a1ff6a614a0', '../floral-v24-juvenile-persistence/organs_traced.py': '6d26086c2b5cb15784d08679ed10b87c14a9b49990d759fdb35cab5a14e3a6ff', '../floral-v24-juvenile-persistence/juvenile_living_organs.py': 'b19d40a6958813ca847af6828f15ee726aaf1b1b2c20773793592a2be7c73f60', '../floral-v24-juvenile-persistence/verify_native_v24.py': 'e6186130a5f7ba3ab53a7bbda5c31c8a9191b46106a25f1847e6aeb6530e5613', '../floral-v24-juvenile-persistence/verify_juvenile_native.py': 'e152a125ed4f9cbefe364317e49fa1f994f1e114a992450dd75ebcd19ebd1bd0', '../floral-v24-juvenile-persistence/guard_native_v24.py': 'b8d486f73e6ff25ff2c40c4805ca202322e404a03b1d85950e846881a4531992', 'author_v241.py': '0b9082f76ba7fbf6d1fe7514b495d21666c4fc72342385ac6b17a53720009134', 'surface_seats.py': '420f092979b2d64733525ed94ce0f0424b53c452b6ed9b3ff25d2479c58f603c', 'juvenile_living_organs_v241.py': '9444edeef31b818aea81ed0613b521586707b6ebbfe38ca9dc570ac3cfc74bf6', 'verify_juvenile_native_v241.py': '9aa2ae2be092a9441cc18aa30d7fc1533e279dfb8ecfbd0068d347acbf4e5800', 'verify_surface_supports.py': 'c2471bafbd69320342d8055e2eea7a6c79184fa22e0c9b5af48a58175747bcc1', 'verify_native_v241.py': '32758f1bbfc4d17f93cd033de6da877e7b1e7a1872ff32c5fa252e370157b6d1'}
NAME={"rhododendron-arboreum":"Rhododendron-Arboreum-Crimson-Corymb-v2.4.1-Surface-Laterals.blend","camellia-japonica":"Camellia-Japonica-Winter-Rose-v2.4.1-Surface-Laterals.blend"}
AS=6*1024**3;FILE=96*1024**2;RSS=2800*1024;FLOOR=4608*1024;WALL={"author":240,"reopen":150};RAW=8*1024**2
def need(x,msg):
 if not x:raise RuntimeError(msg)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def host():
 return int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))
def pins(base):
 for n,h in PINS.items():
  p=base/n;need(p.is_file() and not p.is_symlink() and sha(p)==h,"Source hash changed: "+n)
 need(NATIVE.is_file() and sha(NATIVE)==NATIVE_SHA,"Blender binary mismatch")
def no_net():
 lib=C.CDLL("libseccomp.so.2",use_errno=True); libc=C.CDLL(None,use_errno=True)
 libc.prctl.argtypes=[C.c_int,C.c_ulong,C.c_ulong,C.c_ulong,C.c_ulong];libc.prctl.restype=C.c_int
 need(libc.prctl(38,1,0,0,0)==0,"PR_SET_NO_NEW_PRIVS not supported")
 lib.seccomp_init.argtypes=[C.c_uint32];lib.seccomp_init.restype=C.c_void_p
 lib.seccomp_syscall_resolve_name.argtypes=[C.c_char_p];lib.seccomp_syscall_resolve_name.restype=C.c_int
 lib.seccomp_rule_add.argtypes=[C.c_void_p,C.c_uint32,C.c_int,C.c_uint];lib.seccomp_rule_add.restype=C.c_int
 lib.seccomp_load.argtypes=[C.c_void_p];lib.seccomp_load.restype=C.c_int;lib.seccomp_release.argtypes=[C.c_void_p];lib.seccomp_release.restype=None
 names=("socket","socketpair","connect","bind","listen","accept","accept4","sendto","sendmsg","sendmmsg","recvfrom","recvmsg","recvmmsg","getpeername","getsockname","shutdown","setsockopt","getsockopt","io_uring_setup","io_uring_enter","io_uring_register")
 ctx=lib.seccomp_init(0x7fff0000);need(ctx,"no seccomp context")
 try:
  for n in names:
   syscall=lib.seccomp_syscall_resolve_name(n.encode());need(syscall>=0 and lib.seccomp_rule_add(ctx,0x00050000|errno.EPERM,syscall,0)==0,"no seccomp rule: "+n)
  need(lib.seccomp_load(ctx)==0,"seccomp load failed")
 finally:lib.seccomp_release(ctx)
 for family in (socket.AF_INET,socket.AF_INET6,socket.AF_UNIX):
  try:
   with socket.socket(family,socket.SOCK_STREAM):pass
  except OSError as e:need(e.errno==errno.EPERM,"socket blocked for wrong reason")
  else:raise RuntimeError("socket allowed, native launch stopped")
 return len(names)
def worker(cpus,cmd):
 need(len(cpus)==2 and set(cpus)<=os.sched_getaffinity(0),"two coordinated CPUs required")
 os.sched_setaffinity(0,cpus)
 for k,v in ((resource.RLIMIT_CORE,0),(resource.RLIMIT_AS,AS),(resource.RLIMIT_FSIZE,FILE),(resource.RLIMIT_NOFILE,256)):
  resource.setrlimit(k,(v,v));need(resource.getrlimit(k)==(v,v),"effective RLIMIT check failed")
 n=no_net()
 need(cmd[0]==str(NATIVE) and sha(NATIVE)==NATIVE_SHA,"exec non-approved binary blocked")
 print("GUARD_NATIVE_AUTHOR "+json.dumps(dict(cpus=sorted(os.sched_getaffinity(0)),as_bytes=AS,file_bytes=FILE,blocked_syscalls=n,socket_eperm_proofs=3)),flush=True)
 os.execve(cmd[0],cmd,os.environ)
def rss_kb(pid):
 acc=0;ids=[pid];seen=set()
 while ids:
  p=ids.pop()
  if p in seen:continue
  seen.add(p)
  try:
   s=Path(f"/proc/{p}/status").read_text();r=re.search(r"^VmRSS:\s+(\d+)",s,re.M);h=re.search(r"^VmHWM:\s+(\d+)",s,re.M);acc+=max(int(r.group(1)) if r else 0,int(h.group(1)) if h else 0)
   ids.extend(int(k) for k in Path(f"/proc/{p}/task/{p}/children").read_text().split())
  except (FileNotFoundError,ProcessLookupError):pass
 return acc
def stop(p):
 try:os.killpg(p.pid,signal.SIGTERM)
 except ProcessLookupError:pass
 try:p.wait(timeout=3)
 except subprocess.TimeoutExpired:
  try:os.killpg(p.pid,signal.SIGKILL)
  except ProcessLookupError:pass
  p.wait(timeout=5)
def run(cmd,mode,state):
 cpus=sorted(os.sched_getaffinity(0))[:2];need(len(cpus)==2,"two CPUs unavailable")
 env=dict(PATH="/usr/bin:/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",TZ="UTC",PYTHONNOUSERSITE="1",PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="2",MKL_NUM_THREADS="1",MALLOC_ARENA_MAX="2")
 for var,n in dict(HOME="home",TMPDIR="tmp",XDG_CACHE_HOME="cache",XDG_CONFIG_HOME="config",XDG_DATA_HOME="data",BLENDER_USER_CONFIG="blender-config",BLENDER_USER_SCRIPTS="blender-scripts").items():
  q=state/n;q.mkdir(mode=0o700);env[var]=str(q)
 launcher=[str(Path(sys.executable).resolve()),"-I","-B",str(Path(__file__).resolve()),"--_worker",",".join(map(str,cpus))]+cmd
 buf=bytearray();t=time.monotonic();minhost=host();peak=0;failure=None
 p=subprocess.Popen(launcher,env=env,cwd=state,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,close_fds=True,start_new_session=True)
 with selectors.DefaultSelector() as sel:
  sel.register(p.stdout,selectors.EVENT_READ);os.set_blocking(p.stdout.fileno(),False);eof=False
  try:
   while not eof or p.poll() is None:
    peak=max(peak,rss_kb(p.pid));minhost=min(minhost,host())
    need(peak<RSS,"RSS exceeded conservative cap; no retry")
    need(minhost>=FLOOR,"host memory floor crossed; no retry")
    need(time.monotonic()-t<WALL[mode],"wall-clock cap crossed; no retry")
    for key,_ in sel.select(.08):
     try:b=os.read(key.fd,32768)
     except BlockingIOError:continue
     if b:buf.extend(b);need(len(buf)<=RAW,"bounded native log limit")
     else:sel.unregister(key.fileobj);eof=True
    if eof and p.poll() is None:time.sleep(.08)
  except BaseException as e:
   failure=e;stop(p)
  finally:
   # Native logs remain private, limit to 64KiB prefix and suffix if large.
   with (state/"native-bounded-private.log").open("xb") as f:
    f.write(buf if len(buf)<=131072 else buf[:65536]+b"\n...\n"+buf[-65536:])
 if failure:raise failure
 need(p.returncode==0,"native process failed; inspect bounded log; no automatic retry")
 def row(prefix):
  found=[json.loads(l[len(prefix):]) for l in buf.decode("utf-8",errors="replace").splitlines() if l.startswith(prefix)]
  need(len(found)==1,"expected exact receipt marker "+prefix)
  return found[0]
 g=row("GUARD_NATIVE_AUTHOR ")
 need(g["cpus"]==cpus and g["as_bytes"]==AS and g["file_bytes"]==FILE and g["blocked_syscalls"]==21 and g["socket_eperm_proofs"]==3,"effective native guard proof mismatch")
 return row("SEALED_EDITABLE_NATIVE_SOURCE " if mode=="author" else "NATIVE_REOPEN_VERIFIED "),dict(rc=0,seconds=round(time.monotonic()-t,3),peak_rss_kib=peak,min_host_kib=minhost,guard=g)
def main():
 if len(sys.argv)>2 and sys.argv[1]=="--_worker":
  worker([int(x) for x in sys.argv[2].split(',')],sys.argv[3:]);return
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--permit",choices=["ROOT_COORDINATED_FLORAL_V241_SURFACE_LATERALS_NATIVE_ONLY"],required=True)
 p.add_argument("--mode",choices=["author","reopen"],required=True);p.add_argument("--species",choices=sorted(NAME),required=True)
 for v in ("output","state"):p.add_argument("--"+v,required=True)
 p.add_argument("--input");p.add_argument("--sha256");a=p.parse_args()
 base=Path(__file__).resolve().parent;out=Path(a.output).absolute();state=Path(a.state).absolute()
 need(not out.exists() and not state.exists() and out.parent.is_dir() and state.parent.is_dir(),"output and state must be fresh")
 need(base not in out.parents and base not in state.parents and out not in state.parents and state not in out.parents and state!=out,"disjoint source, output and state")
 need(host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,"host or output floor")
 pins(base);state.mkdir(mode=0o700)
 cmd=[str(NATIVE),"-b","--factory-startup","--disable-autoexec","-t","2","--python-exit-code","17"]
 if a.mode=="author":
  need(not a.input and not a.sha256,"author must never open prior masters")
  cmd+=["--python",str(base/"author_v241.py"),"--","--species",a.species,"--output",str(out)]
 else:
  need(a.input and a.sha256 and bool(re.fullmatch(r"[a-f0-9]{64}",a.sha256)),"reopen pin absent")
  src=Path(a.input).resolve(strict=True)
  need(src.name==NAME[a.species] and sha(src)==a.sha256 and not src.is_symlink(),"wrong independent source input")
  out.mkdir(mode=0o700)
  cmd+=["--python",str(base/"verify_native_v241.py"),"--","--input",str(src),"--sha256",a.sha256]
 try:receipt,proof=run(cmd,a.mode,state)
 finally:pins(base)
 if a.mode=="author":
  q=out/NAME[a.species];r=out/"native-source-receipt.json"
  need(set(x.name for x in out.iterdir())=={q.name,r.name} and q.is_file() and r.is_file(),"unexpected native output set")
  need(q.stat().st_size<FILE and receipt["sha256"]==sha(q) and receipt["size_bytes"]==q.stat().st_size,"source byte seal mismatch")
  need(json.loads(r.read_text())==receipt,"source receipt mismatch")
  need(receipt["v24_native_juvenile_wood_count"]==6 and receipt["v24_native_individual_attached_leaf_count"]==receipt["v24_native_individual_fallen_leaf_count"]==(135 if a.species.startswith("rho") else 56) and receipt["v24_same_adult_crown_and_root_source"] and receipt["v241_actual_surface_seat_source"] and receipt["v241_native_surface_support_count"]==6,"actual V2.4.1 juvenile additions absent")
 else:
  need(sha(src)==a.sha256 and receipt["sha256"]==a.sha256,"reopen mutated source")
  j=receipt["v24_native_juvenile_persistence"];need(j["persistent_lower_wood_count"]==6 and j["native_attached_leaf_count"]==j["native_fallen_leaf_count"]==(135 if a.species.startswith("rho") else 56) and len(j["actual_ground_contacts"])==j["native_fallen_leaf_count"] and len(j["actual_handoff_witnesses"])==2,"actual independent V2.4 juvenile verification absent")
  jp=receipt["v241_native_surface_seated_laterals"];need(jp["exact_existing_source_face_plans"]==6 and sum(x["frame"]==365 for x in jp["actual_subdivided_surface_contact_witnesses"])==6 and sum(x["frame"]==720 for x in jp["actual_subdivided_surface_contact_witnesses"])==6,"actual independently witnessed cambial lateral attachment absent")
  (out/"native-reopen-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
 result=dict(species=a.species,mode=a.mode,guard_proof=proof,native_binary_sha256=NATIVE_SHA,source_pins=PINS,output_files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f)) for f in out.iterdir() if f.is_file()})
 (out/"guard-receipt.json").write_text(json.dumps(result,indent=2)+"\n")
 print("SEALED_GUARDED_NEW_SOURCE "+json.dumps(result),flush=True)
if __name__=="__main__":main()
