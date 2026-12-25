#!/usr/bin/env python3
"""Distinct V2421 Rhododendron AUTHOR ONLY, exact same-interpreter calibrated prior pure ledger pin. Actual Cam native ledger reproduced byte-for-byte before this separate Rhododendron expected pure digest. No previous Cam retry, no reopen/render here and no native output claim.
Run only with explicit root coordination. Restricts CPU, address space, file size,
network syscalls, host and process memory, time, output scope, and source pins.
Failure stops exact owned process group; no retry or guard substitution.
"""
import argparse,hashlib,json,os,re,resource,selectors,shutil,signal,socket,subprocess,sys,time,ctypes as C,errno
from pathlib import Path
NATIVE=Path("/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender")
NATIVE_SHA="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
PINS={'../floral-pair-engine-v2.3-root-ribs/surface_floor.py': '0af1f25cb147b66ae833d272f965ae4890dd5e579c232b6971c08c137933aae6', '../floral-pair-engine-v2.3-root-ribs/vascular_skin_final.py': '3f539ce04fe99716c49f1dd931ace09976474eb46dfc14d510c8d858544beea3', '../floral-pair-engine-v2.3-root-ribs/prior_plant_graph.py': '820dec2fde34c8165bfdd5aac2d513ff3c9ba6934748bdd6b95dd693fa9e6fb8', '../floral-pair-engine-v2.3-root-ribs/root_refinement.py': '17ad7b95a7eebeb0ecc6fb231287a208777d96d3a1200523b27abb7eb57d976f', '../floral-pair-engine-v2.3-root-ribs/bark_refinement.py': 'e03ba44cfcd10277b99ab9914904f71996dd87ad970bfea25a31f27f6057c476', '../floral-pair-engine-v2.3-root-ribs/phenology_verify_plan.py': '320126267fa28beea7c767963345d49879a446fe8d735d51fcde889a11fb148f', '../floral-pair-engine-v2.3-root-ribs/legacy_plant_graph.py': '2d300beca75c3ebbffc29b8ed2fb0c132fe28f17ec5ac581ce801db62147a406', '../floral-pair-engine-v2.3-root-ribs/plant_graph.py': '9a022a41639ca4fc48871733633434bb4b4b14f56fdd2ad83e577b1bfabb788e', '../floral-pair-engine-v2.3-root-ribs/vascular_skin.py': '42334478690845a255257e9b7a308e5daaa2888b897ce9e4a578b41f28d964a0', '../floral-pair-engine-v2.3-root-ribs/native_anatomy.py': '82e5e207684d5612eaeba841cc6e3da67a00a0e1f1941c3cd7797ba100636dc2', '../floral-pair-engine-v2.3-root-ribs/graph_text_codec.py': 'b9d15c3f33d4b5e5794023c1b51928971722b50e47f4ad6207431681f3e7c641', '../floral-pair-engine-v2.3-root-ribs/animation_plan.py': 'fc293e1b68f762e33c1858392e818bc5fa1189a261d63db7f5db1850da6f0fe7', '../floral-pair-engine-v2.3-root-ribs/organs.py': '379798010a235cff6ba4f3065267a575cb99ca31954b909350a7b95796a0b74d', '../floral-pair-engine-v2.3-root-ribs/author.py': '25680aecbc3738903ae302eb700c8c6b6165049ebcf2752b962f6125204f7bbb', '../floral-pair-engine-v2.3-root-ribs/verify_native.py': 'ddcbd4f37f18d00361b5ce47874dac7378deb6a2dc5dcb56fe480ba0360c5949', '../floral-pair-engine-v2.3-root-ribs/guard_native_author.py': '02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60', '../floral-v24-juvenile-persistence/author_v24.py': 'c84797dc5178dd22d322f0aa47630dd644b3a658e41304a9818a6a1ff6a614a0', '../floral-v24-juvenile-persistence/organs_traced.py': '6d26086c2b5cb15784d08679ed10b87c14a9b49990d759fdb35cab5a14e3a6ff', '../floral-v24-juvenile-persistence/juvenile_living_organs.py': 'b19d40a6958813ca847af6828f15ee726aaf1b1b2c20773793592a2be7c73f60', '../floral-v24-juvenile-persistence/verify_native_v24.py': 'e6186130a5f7ba3ab53a7bbda5c31c8a9191b46106a25f1847e6aeb6530e5613', '../floral-v24-juvenile-persistence/verify_juvenile_native.py': 'e152a125ed4f9cbefe364317e49fa1f994f1e114a992450dd75ebcd19ebd1bd0', '../floral-v24-juvenile-persistence/guard_native_v24.py': 'b8d486f73e6ff25ff2c40c4805ca202322e404a03b1d85950e846881a4531992', '../floral-v241-juvenile-surface-seats/author_v241.py': '0b9082f76ba7fbf6d1fe7514b495d21666c4fc72342385ac6b17a53720009134', '../floral-v241-juvenile-surface-seats/surface_seats.py': '420f092979b2d64733525ed94ce0f0424b53c452b6ed9b3ff25d2479c58f603c', '../floral-v241-juvenile-surface-seats/juvenile_living_organs_v241.py': '9444edeef31b818aea81ed0613b521586707b6ebbfe38ca9dc570ac3cfc74bf6', '../floral-v241-juvenile-surface-seats/verify_juvenile_native_v241.py': '9aa2ae2be092a9441cc18aa30d7fc1533e279dfb8ecfbd0068d347acbf4e5800', '../floral-v241-juvenile-surface-seats/verify_surface_supports.py': 'c2471bafbd69320342d8055e2eea7a6c79184fa22e0c9b5af48a58175747bcc1', '../floral-v241-juvenile-surface-seats/verify_native_v241.py': '32758f1bbfc4d17f93cd033de6da877e7b1e7a1872ff32c5fa252e370157b6d1', '../floral-v241-juvenile-surface-seats/guard_native_v241.py': '974a28433f1e19f9cb5f1da1165b3b88f3d034b672688a81eaa69fb2f68eeb62', '../floral-v2421-apical-runtime-source/apical_node_plan.py': 'b416f10dbb40a18d5c1b12a8d23314cffc28d425c807c2f6d00236600e79ecc2', '../floral-v2421-apical-runtime-source/apical_native_organs.py': 'b3bb6ea34ee37b2176e8543874fcc06b75a2126d9343ff9011d2de6ab7765cde', '../floral-v2421-apical-runtime-source/author_v2421_candidate.py': 'da88d07be9afc8e9eff0149483ccedbf9e3b3065f97b7d988bd0cf45ad8576aa', '../floral-v2421-apical-runtime-source/verify_apical_native.py': 'e92f8056eea171389da1101db3f29b6be84fc1de3d9b649bc9bd6a03e3cb5d5f', '../floral-v2421-apical-runtime-source/verify_native_v2421_candidate.py': '0eef08021495c5b4e074d49ea1e1248fb99407504e486ac94e32446f42df1120', '../floral-v242-apical-emergence/apical_node_plan.py': 'b416f10dbb40a18d5c1b12a8d23314cffc28d425c807c2f6d00236600e79ecc2', '../floral-v242-apical-emergence/apical_native_organs.py': '7dcd58efe53ea65cfd402ee20b5d38ed0dea0e1b101ac18dea5a09e76a34d46c', '../floral-v242-apical-emergence/author_v242_candidate.py': '86d8b368222089844d689882ee965bc2d7da8e9abcfb200f9ac8e892b6d894ed', '../floral-v242-apical-emergence/source-apical-proof-readable-compact.json': '95d4348ba4ecb8be0ed5f9fd292f70ee395de3f5d7164f065555a5e8f4485a41', '../floral-v242-apical-emergence/source-apical-organ-geometry-proof.json': '34f2dfff0a09dc6f71afd9c1abebf40ec8b84928e0d55b82d68f2749dc6f0bbf', '../floral-v2421-apical-native-guard-ledger/guard_native_v2421.py': 'aa925be1baa4b37fabf467052133d93131bb498866e80a567ea15905be8ea3e7', '../floral-v2421-same-bundled-python-ledger-proof/calculate_same_runtime_ledger.py': '4478c2da259a90d9b24208de668cf6c25563c09db07d31693ec36bcad2c08391', '../floral-v2421-same-bundled-python-ledger-proof/same-runtime-readable-proof/rhododendron-expected-same-runtime-pure-ledger-canonical.json': 'c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda', '../floral-v2421-same-bundled-python-ledger-proof/same-runtime-readable-proof/same-runtime-cam-calibrated-rhodo-ledger-proof.json': '2c5135501d433117abb5bae517d415283b8e89ba3cafe238b24332d7197bbb1c', '../floral-v2421-same-bundled-python-ledger-proof/same-bundled-python-source-proof-manifest.json': '1ce903b4161b94a3f7c132ef68bf1a31521f24592eb2bde5fab2d027b57b9722', '../floral-v2421-camellia-native-ledger-readonly/actual-apical-native-ledger-comparison/actual-native-apical-ledger-canonical.json': '1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644'}
NAME={"rhododendron-arboreum":"Rhododendron-Arboreum-Crimson-Corymb-v2.4.2.1-Apical-Emergence.blend"}
PERMITS={"author":"ROOT_COORDINATED_FLORAL_V2421_RHODODENDRON_CALIBRATED_AUTHOR_ONLY"}
MODEL={'rhododendron-arboreum': {'planned': 112, 'nodes': 100, 'omitted': 12, 'legacy': 18, 'ledger': 'c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda', 'census': {'140': {'visible': 26, 'substantial': 24, 'new_gap': 0.09244830831023902, 'old_gap': 0.5231766542793314}, '180': {'visible': 58, 'substantial': 53, 'new_gap': 0.3634402027211573, 'old_gap': 0.9798463601799587}, '205': {'visible': 75, 'substantial': 74, 'new_gap': 0.13000801291023983, 'old_gap': 0.5979161763192363}}}}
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
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--permit",choices=sorted(PERMITS.values()),required=True);p.add_argument("--mode",choices=["author"],required=True);p.add_argument("--species",choices=sorted(NAME),required=True)
 for n in ("output","state"):p.add_argument("--"+n,required=True)
 a=p.parse_args();base=Path(__file__).resolve().parent;engine=base.parent/"floral-v2421-apical-runtime-source";out=Path(a.output).absolute();state=Path(a.state).absolute();root=base.parent/"rhododendron-arboreum";stem="native-v2421-apical-author"
 need(a.permit==PERMITS["author"],"exact root-only separate Rhododendron native author scope required")
 need(out.resolve()==(root/stem).resolve() and state.resolve()==(root/(stem+"-state")).resolve() and not out.is_symlink() and not state.is_symlink(),"fresh exact separate Rhododendron author paths")
 need(not out.exists() and not state.exists() and out.parent.is_dir() and state.parent.is_dir(),"output and state must be fresh, no retries")
 need(base not in out.parents and base not in state.parents and out not in state.parents and state not in out.parents and state!=out,"disjoint source, output and state")
 need(host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,"host or output floor")
 pins(base)
 proof_path=base.parent/"floral-v2421-same-bundled-python-ledger-proof/same-runtime-readable-proof/same-runtime-cam-calibrated-rhodo-ledger-proof.json"
 prior=json.loads(proof_path.read_bytes());c,r=prior["species"];need(prior["source_runtime_python_version"].startswith("3.11") and c["actual_native_canonical_exactly_compared"] and c["expected_author_native_runtime_pure_canonical_sha256"]=="1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644" and r["expected_author_native_runtime_pure_canonical_sha256"]==MODEL[a.species]["ledger"] and not r["actual_native_canonical_exactly_compared"] and r["actual_native_author_not_claimed_for_rhododendron"] and r["every_nested_field_comparison_to_prior_host_pure"]==dict(float_count=3864,float_values_with_nonzero_difference=82,maximum_absolute_float_difference=2.220446049250313e-16,exact_discrete_scalar_count=3755,changed_discrete_values=0),"calibrated pure same runtime proof identity differs")
 state.mkdir(mode=0o700)
 cmd=[str(NATIVE),"-b","--factory-startup","--disable-autoexec","-t","2","--python-exit-code","17","--python",str(engine/"author_v2421_candidate.py"),"--","--species",a.species,"--output",str(out)]
 try:receipt,proof=run(cmd,"author",state)
 finally:pins(base)
 q=out/NAME[a.species];r=out/"native-source-receipt.json"
 need(set(x.name for x in out.iterdir())=={q.name,r.name} and q.is_file() and r.is_file(),"unexpected native output set")
 need(q.stat().st_size<FILE and receipt["sha256"]==sha(q) and receipt["size_bytes"]==q.stat().st_size,"source byte seal mismatch")
 need(json.loads(r.read_text())==receipt,"source receipt mismatch")
 need(receipt["v24_native_juvenile_wood_count"]==6 and receipt["v24_native_individual_attached_leaf_count"]==receipt["v24_native_individual_fallen_leaf_count"]==(135 if a.species.startswith("rho") else 56) and receipt["v24_same_adult_crown_and_root_source"] and receipt["v241_actual_surface_seat_source"] and receipt["v241_native_surface_support_count"]==6,"actual V2.4.1 juvenile additions absent")
 m=MODEL[a.species]
 need(receipt["v242_apical_node_ledger_sha256"]==m["ledger"] and receipt["v242_legacy_main_leader_display_count"]==m["legacy"] and receipt["v242_apical_plan_count"]==m["planned"] and receipt["v242_source_actual_control_face_plan_count"]==m["nodes"] and receipt["v242_omitted_collar_plan_count"]==m["omitted"] and receipt["v242_native_support_object_count"]==receipt["v242_native_attached_leaf_object_count"]==receipt["v242_native_fallen_leaf_object_count"]==m["nodes"],"actual V2421 real juvenile apical native author count/ledger mismatch")
 expected_axes,expected_shoots,expected_flowers=(3446,4618,524) if a.species.startswith("rho") else (2608,3739,559)
 need(receipt["editable_axes"]==expected_axes and receipt["sites"]==expected_shoots and receipt["open_flower_instances"]==expected_flowers and receipt["nonroot_axes_site_and_clock_exact"] and receipt["connected_cambial_skin"]["connected_components"]==1 and receipt["connected_cambial_skin"]["boundary_edges"]==0,"existing true adult/root/phenology source topology changed")
 need(receipt["source_sha256"]["apical_node_plan.py"]==PINS["../floral-v2421-apical-runtime-source/apical_node_plan.py"] and receipt["source_sha256"]["apical_native_organs.py"]==PINS["../floral-v2421-apical-runtime-source/apical_native_organs.py"] and receipt["source_sha256"]["author_v2421_candidate.py"]==PINS["../floral-v2421-apical-runtime-source/author_v2421_candidate.py"],"actual V2421 author source identity mismatch")

 result=dict(species=a.species,mode="author",guard_proof=proof,native_binary_sha256=NATIVE_SHA,source_pins=PINS,output_files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.iterdir()if f.is_file()},model_expected_same_bundled_interpreter_ledger_sha256=MODEL[a.species]["ledger"],same_runtime_cam_calibrated_rhododendron_proof_sha256=sha(proof_path),local_only=True,remote_readback_verified=False)
 (out/"guard-receipt.json").write_text(json.dumps(result,indent=2)+"\n")
 print("SEALED_GUARDED_NEW_SOURCE "+json.dumps(result),flush=True)
if __name__=="__main__":main()
