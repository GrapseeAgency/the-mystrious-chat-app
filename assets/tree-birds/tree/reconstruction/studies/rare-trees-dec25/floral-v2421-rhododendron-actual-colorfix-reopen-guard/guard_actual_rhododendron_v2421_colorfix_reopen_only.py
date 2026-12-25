#!/usr/bin/env python3
"""Exact actual guarded native Rhododendron V2421 author master independent LOCAL REOPEN ONLY. Actual accepted calibrated same-runtime source ledger pinned. No author, render, retry or opaque transfer.
Run only with explicit root coordination. Restricts CPU, address space, file size,
network syscalls, host and process memory, time, output scope, and source pins.
Failure stops exact owned process group; no retry or guard substitution.
"""
import argparse,hashlib,json,os,re,resource,selectors,shutil,signal,socket,subprocess,sys,time,ctypes as C,errno
from pathlib import Path
NATIVE=Path("/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender")
NATIVE_SHA="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
PINS={'../floral-pair-engine-v2.3-root-ribs/surface_floor.py': '0af1f25cb147b66ae833d272f965ae4890dd5e579c232b6971c08c137933aae6', '../floral-pair-engine-v2.3-root-ribs/vascular_skin_final.py': '3f539ce04fe99716c49f1dd931ace09976474eb46dfc14d510c8d858544beea3', '../floral-pair-engine-v2.3-root-ribs/prior_plant_graph.py': '820dec2fde34c8165bfdd5aac2d513ff3c9ba6934748bdd6b95dd693fa9e6fb8', '../floral-pair-engine-v2.3-root-ribs/root_refinement.py': '17ad7b95a7eebeb0ecc6fb231287a208777d96d3a1200523b27abb7eb57d976f', '../floral-pair-engine-v2.3-root-ribs/bark_refinement.py': 'e03ba44cfcd10277b99ab9914904f71996dd87ad970bfea25a31f27f6057c476', '../floral-pair-engine-v2.3-root-ribs/phenology_verify_plan.py': '320126267fa28beea7c767963345d49879a446fe8d735d51fcde889a11fb148f', '../floral-pair-engine-v2.3-root-ribs/legacy_plant_graph.py': '2d300beca75c3ebbffc29b8ed2fb0c132fe28f17ec5ac581ce801db62147a406', '../floral-pair-engine-v2.3-root-ribs/plant_graph.py': '9a022a41639ca4fc48871733633434bb4b4b14f56fdd2ad83e577b1bfabb788e', '../floral-pair-engine-v2.3-root-ribs/vascular_skin.py': '42334478690845a255257e9b7a308e5daaa2888b897ce9e4a578b41f28d964a0', '../floral-pair-engine-v2.3-root-ribs/native_anatomy.py': '82e5e207684d5612eaeba841cc6e3da67a00a0e1f1941c3cd7797ba100636dc2', '../floral-pair-engine-v2.3-root-ribs/graph_text_codec.py': 'b9d15c3f33d4b5e5794023c1b51928971722b50e47f4ad6207431681f3e7c641', '../floral-pair-engine-v2.3-root-ribs/animation_plan.py': 'fc293e1b68f762e33c1858392e818bc5fa1189a261d63db7f5db1850da6f0fe7', '../floral-pair-engine-v2.3-root-ribs/organs.py': '379798010a235cff6ba4f3065267a575cb99ca31954b909350a7b95796a0b74d', '../floral-pair-engine-v2.3-root-ribs/author.py': '25680aecbc3738903ae302eb700c8c6b6165049ebcf2752b962f6125204f7bbb', '../floral-pair-engine-v2.3-root-ribs/verify_native.py': 'ddcbd4f37f18d00361b5ce47874dac7378deb6a2dc5dcb56fe480ba0360c5949', '../floral-pair-engine-v2.3-root-ribs/guard_native_author.py': '02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60', '../floral-v24-juvenile-persistence/author_v24.py': 'c84797dc5178dd22d322f0aa47630dd644b3a658e41304a9818a6a1ff6a614a0', '../floral-v24-juvenile-persistence/organs_traced.py': '6d26086c2b5cb15784d08679ed10b87c14a9b49990d759fdb35cab5a14e3a6ff', '../floral-v24-juvenile-persistence/juvenile_living_organs.py': 'b19d40a6958813ca847af6828f15ee726aaf1b1b2c20773793592a2be7c73f60', '../floral-v24-juvenile-persistence/verify_native_v24.py': 'e6186130a5f7ba3ab53a7bbda5c31c8a9191b46106a25f1847e6aeb6530e5613', '../floral-v24-juvenile-persistence/verify_juvenile_native.py': 'e152a125ed4f9cbefe364317e49fa1f994f1e114a992450dd75ebcd19ebd1bd0', '../floral-v24-juvenile-persistence/guard_native_v24.py': 'b8d486f73e6ff25ff2c40c4805ca202322e404a03b1d85950e846881a4531992', '../floral-v241-juvenile-surface-seats/author_v241.py': '0b9082f76ba7fbf6d1fe7514b495d21666c4fc72342385ac6b17a53720009134', '../floral-v241-juvenile-surface-seats/surface_seats.py': '420f092979b2d64733525ed94ce0f0424b53c452b6ed9b3ff25d2479c58f603c', '../floral-v241-juvenile-surface-seats/juvenile_living_organs_v241.py': '9444edeef31b818aea81ed0613b521586707b6ebbfe38ca9dc570ac3cfc74bf6', '../floral-v241-juvenile-surface-seats/verify_juvenile_native_v241.py': '9aa2ae2be092a9441cc18aa30d7fc1533e279dfb8ecfbd0068d347acbf4e5800', '../floral-v241-juvenile-surface-seats/verify_surface_supports.py': 'c2471bafbd69320342d8055e2eea7a6c79184fa22e0c9b5af48a58175747bcc1', '../floral-v241-juvenile-surface-seats/verify_native_v241.py': '32758f1bbfc4d17f93cd033de6da877e7b1e7a1872ff32c5fa252e370157b6d1', '../floral-v241-juvenile-surface-seats/guard_native_v241.py': '974a28433f1e19f9cb5f1da1165b3b88f3d034b672688a81eaa69fb2f68eeb62', '../floral-v2421-apical-runtime-source/apical_node_plan.py': 'b416f10dbb40a18d5c1b12a8d23314cffc28d425c807c2f6d00236600e79ecc2', '../floral-v2421-apical-runtime-source/apical_native_organs.py': 'b3bb6ea34ee37b2176e8543874fcc06b75a2126d9343ff9011d2de6ab7765cde', '../floral-v2421-apical-runtime-source/author_v2421_candidate.py': 'da88d07be9afc8e9eff0149483ccedbf9e3b3065f97b7d988bd0cf45ad8576aa', '../floral-v2421-apical-runtime-source/verify_apical_native.py': 'e92f8056eea171389da1101db3f29b6be84fc1de3d9b649bc9bd6a03e3cb5d5f', '../floral-v2421-apical-runtime-source/verify_native_v2421_candidate.py': '0eef08021495c5b4e074d49ea1e1248fb99407504e486ac94e32446f42df1120', '../floral-v242-apical-emergence/apical_node_plan.py': 'b416f10dbb40a18d5c1b12a8d23314cffc28d425c807c2f6d00236600e79ecc2', '../floral-v242-apical-emergence/apical_native_organs.py': '7dcd58efe53ea65cfd402ee20b5d38ed0dea0e1b101ac18dea5a09e76a34d46c', '../floral-v242-apical-emergence/author_v242_candidate.py': '86d8b368222089844d689882ee965bc2d7da8e9abcfb200f9ac8e892b6d894ed', '../floral-v242-apical-emergence/source-apical-proof-readable-compact.json': '95d4348ba4ecb8be0ed5f9fd292f70ee395de3f5d7164f065555a5e8f4485a41', '../floral-v242-apical-emergence/source-apical-organ-geometry-proof.json': '34f2dfff0a09dc6f71afd9c1abebf40ec8b84928e0d55b82d68f2749dc6f0bbf', '../floral-v2421-apical-native-guard-ledger/guard_native_v2421.py': 'aa925be1baa4b37fabf467052133d93131bb498866e80a567ea15905be8ea3e7', '../floral-v2421-rhododendron-calibrated-author-guard/guard_rhododendron_calibrated_author_only.py': '53280e263129b379a89d5cfed1466a7a8a525aad515043c015a3da5f12e9d59d', '../floral-v2421-rhododendron-calibrated-author-guard/exact-rhododendron-calibrated-author-source-binding.json': '714694ea4ce4bff63a03eeac01176fb6630369ecf11171b8ccd1176f827064be', '../floral-v2421-same-bundled-python-ledger-proof/calculate_same_runtime_ledger.py': '4478c2da259a90d9b24208de668cf6c25563c09db07d31693ec36bcad2c08391', '../floral-v2421-same-bundled-python-ledger-proof/same-runtime-readable-proof/rhododendron-expected-same-runtime-pure-ledger-canonical.json': 'c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda', '../floral-v2421-same-bundled-python-ledger-proof/same-runtime-readable-proof/same-runtime-cam-calibrated-rhodo-ledger-proof.json': '2c5135501d433117abb5bae517d415283b8e89ba3cafe238b24332d7197bbb1c', '../floral-v2421-same-bundled-python-ledger-proof/same-bundled-python-source-proof-manifest.json': '1ce903b4161b94a3f7c132ef68bf1a31521f24592eb2bde5fab2d027b57b9722', '../floral-v2421-rhododendron-actual-preserve-reopen/neutralize_actual_rhododendron_v2421_local.py': '0a02f1dceee131dd43f7da1be9c472e935309bf771377141214b81d14c585f28', '../floral-v2421-rhododendron-actual-preserve-reopen/guard_actual_rhododendron_v2421_reopen_only.py': '208189478efccdc5e42a7fc99970b09de2f0474817f03a02ca5bf1866c1b98ee', '../floral-v2421-native-color-verifier-fix/verify_apical_native_colorfix.py': '5a3690d7e8a9fae8f178d3d251353df9b3a6be328d63287165009cc518c4ad97', '../floral-v2421-native-color-verifier-fix/verify_native_v2421_colorfix.py': '5f937c26c74a27d6156a7b0726ac4183bdc81438b880ab2845d51bafdeaf03d7', '../floral-v2421-native-color-verifier-fix/native-color-verifier-source-fix-manifest.json': '53c0437d3808687b5207bd6e01d6b1e877ee27ddd0c9cafb8098fc4ecc881a8d', '../floral-v2421-rhododendron-color-native-readonly/inspect_actual_chronological_material_links.py': '3cab26049bd8a156ea4fd078bd6e54b1d0f6e33d2a7f0a9a28ff3c56e7b382fb', '../floral-v2421-rhododendron-color-native-readonly/actual-rhododendron-chronological-native-color-proof.json': 'b5b95aed9d82f32e12d7a79d1981c0eae37801da06d85c067b9ba07c5919d276', '../floral-v2421-rhododendron-color-native-readonly/actual-rhododendron-native-color-proof-manifest.json': '5a05d13289c5b00f570b3e40f18156bc8026897b5f3e2760bf8de7daaf5dfad1'}
NAME={"rhododendron-arboreum":"Rhododendron-Arboreum-Crimson-Corymb-v2.4.2.1-Apical-Emergence.blend"}
PERMITS={"reopen":"ROOT_COORDINATED_FLORAL_V2421_RHODODENDRON_COLORFIX_REOPEN_ONLY"}
MODEL={'rhododendron-arboreum': {'planned': 112, 'nodes': 100, 'omitted': 12, 'legacy': 18, 'ledger': 'c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda', 'census': {'140': {'visible': 26, 'substantial': 24, 'new_gap': 0.09244830831023902, 'old_gap': 0.5231766542793314}, '180': {'visible': 58, 'substantial': 53, 'new_gap': 0.3634402027211573, 'old_gap': 0.9798463601799587}, '205': {'visible': 75, 'substantial': 74, 'new_gap': 0.13000801291023983, 'old_gap': 0.5979161763192363}}}}
ORIGINAL_SHA='40da7e43706d271e32510cc177fe34fa5824022f676e3bf3f69848bf7d39c18b'
ACTUAL_AUTHOR_RECEIPT='65f75277d4ca04e990db5b5d003467fb5f2a477e45cd7d69f3bea16a51156118'
ACTUAL_AUTHOR_GUARD_RECEIPT='3859389de97fbd715852279e4acc3c223f15634f8536667f2319e7973d2183de'
SOURCE_AUTHOR_GUARD='53280e263129b379a89d5cfed1466a7a8a525aad515043c015a3da5f12e9d59d'
CALIBRATED_NATIVE_LEDGER='c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda'
CALIBRATION_PROOF='2c5135501d433117abb5bae517d415283b8e89ba3cafe238b24332d7197bbb1c'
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
def custody(base,src,source_sha,metadata_sha):
 observed=base.parent/'floral-v2421-rhododendron-color-native-readonly/actual-rhododendron-chronological-native-color-proof.json';b=json.loads(observed.read_bytes())
 need(b['actual_guarded_original_native_master_sha256']==ORIGINAL_SHA and b['actual_native_author_receipt_sha256']==ACTUAL_AUTHOR_RECEIPT and b['source_label_literal_characters']==69 and b['actual_SDND_label_field_char_bytes']==64 and b['actual_stored_native_label_exact']=='Actual new leaf unfolds pale and matures to original dark sourc' and b['actual_node_label_storage_truncation_confirmed'] and b['actual_chronological_native_material_count']==3 and all(x['actual_target_growth_nodes']==2 and all(y['actual_native_layer_links_verified'] for y in x['native_linked_chronological_layers']) for x in b['actual_real_native_linked_materials']),"actual original source SDNA documented chronological color graph differs")

 root=base.parent/'rhododendron-arboreum';name=NAME['rhododendron-arboreum'];original=root/'native-v2421-apical-author'/name;rp=original.parent/'native-source-receipt.json';gp=original.parent/'guard-receipt.json';rec=src.parent/'metadata-neutralization-receipt.json'
 need(original.is_file() and not original.is_symlink() and original.stat().st_size==47895362 and sha(original)==ORIGINAL_SHA and rp.stat().st_size==6098 and sha(rp)==ACTUAL_AUTHOR_RECEIPT and gp.stat().st_size==7457 and sha(gp)==ACTUAL_AUTHOR_GUARD_RECEIPT,"exact actual local guarded Rhododendron source/receipt mismatch")
 r=json.loads(rp.read_bytes());g=json.loads(gp.read_bytes());p=g['guard_proof'];w=p['guard']
 need(g['mode']=='author' and g['species']=='rhododendron-arboreum' and g['native_binary_sha256']==NATIVE_SHA and g['output_files']=={name:{'bytes':47895362,'sha256':ORIGINAL_SHA},'native-source-receipt.json':{'bytes':6098,'sha256':ACTUAL_AUTHOR_RECEIPT}} and g['model_expected_same_bundled_interpreter_ledger_sha256']==CALIBRATED_NATIVE_LEDGER and g['same_runtime_cam_calibrated_rhododendron_proof_sha256']==CALIBRATION_PROOF and g['local_only'] and not g['remote_readback_verified'],"exact actual previous native author proof differs")
 need(p['rc']==0 and p['seconds']==109.819 and p['peak_rss_kib']==1901220 and p['min_host_kib']==7682496 and p['seconds']<WALL['author'] and p['peak_rss_kib']<RSS and p['min_host_kib']>=FLOOR and len(w['cpus'])==2 and w['as_bytes']==AS and w['file_bytes']==FILE and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3,"actual prior author resource/network proof differs")
 need(r['file']==name and r['size_bytes']==original.stat().st_size and r['sha256']==ORIGINAL_SHA and r['v242_apical_node_ledger_sha256']==CALIBRATED_NATIVE_LEDGER and r['v242_legacy_main_leader_display_count']==18 and r['v242_apical_plan_count']==112 and r['v242_source_actual_control_face_plan_count']==100 and r['v242_omitted_collar_plan_count']==12 and r['v242_native_support_object_count']==r['v242_native_attached_leaf_object_count']==r['v242_native_fallen_leaf_object_count']==100 and r['v24_native_juvenile_wood_count']==6 and r['v24_native_individual_attached_leaf_count']==r['v24_native_individual_fallen_leaf_count']==135 and r['v24_same_adult_crown_and_root_source'] and r['v241_actual_surface_seat_source'] and r['v241_native_surface_support_count']==6 and r['nonroot_axes_site_and_clock_exact'] and r['connected_cambial_skin']['connected_components']==1 and r['connected_cambial_skin']['boundary_edges']==0,"actual native Rhodo original source structural and organ counts differ")
 need(src.is_file() and src.name==name and not src.is_symlink() and src.resolve()==(root/'native-v2421-apical-clean'/name).resolve() and sha(src)==source_sha and rec.is_file() and not rec.is_symlink() and sha(rec)==metadata_sha and rec.stat().st_size<16384,"exact local-derived source/receipt pins differ")
 m=json.loads(rec.read_bytes())
 need(m['species']=='rhododendron-arboreum' and m['source_file']==m['derivative_file']==name and m['source_sha256']==ORIGINAL_SHA and m['source_bytes']==original.stat().st_size and m['derivative_sha256']==source_sha and m['derivative_bytes']==src.stat().st_size and m['source_raw_bytes']==m['derivative_raw_bytes']<=256*1024**2 and bool(re.fullmatch(r'[a-f0-9]{64}',m['source_raw_sha256'])) and bool(re.fullmatch(r'[a-f0-9]{64}',m['derivative_raw_sha256'])) and m['raw_equal_outside_exact_value'] and m['original_retained'] and m['private_path_scan_clear'] and m['sdna_structure']=='FileSelectParams' and m['sdna_field']=='char dir[1090]' and m['field_offset']==96 and m['field_size']==1090 and m['cleared_value_bytes']>0 and m['native_reopen_pending'] and m['local_only'] and not m['remote_readback_verified'] and m['original_author_guard_passed'] and m['original_author_receipt_sha256']==ACTUAL_AUTHOR_RECEIPT and m['original_author_guard_receipt_sha256']==ACTUAL_AUTHOR_GUARD_RECEIPT and m['accepted_actual_apical_ledger_sha256']==CALIBRATED_NATIVE_LEDGER and m['calibrated_same_runtime_source_proof_sha256']==CALIBRATION_PROOF and m['native_source_guard_sha256']==SOURCE_AUTHOR_GUARD,"exact local-only neutral derivative proof differs")
def main():
 if len(sys.argv)>2 and sys.argv[1]=="--_worker":
  worker([int(x) for x in sys.argv[2].split(',')],sys.argv[3:]);return
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--permit",choices=sorted(PERMITS.values()),required=True)
 p.add_argument("--mode",choices=["reopen"],required=True);p.add_argument("--species",choices=sorted(NAME),required=True)
 for v in ("output","state","input","sha256","metadata-receipt-sha256"):p.add_argument("--"+v,required=True)
 a=p.parse_args();base=Path(__file__).resolve().parent;engine=base.parent/"floral-v2421-native-color-verifier-fix";out=Path(a.output).absolute();state=Path(a.state).absolute()
 need(a.permit==PERMITS["reopen"],"root separate local exact independent reopen permit required")
 root=base.parent/"rhododendron-arboreum";stem="native-v2421-apical-clean-colorfix-reopen"
 need(out.resolve()==(root/stem).resolve() and state.resolve()==(root/(stem+"-state")).resolve() and not out.is_symlink() and not state.is_symlink(),"fresh exact one independent local Rhododendron source mode")
 need(not out.exists() and not state.exists() and out.parent.is_dir() and state.parent.is_dir(),"output and state must be fresh")
 need(base not in out.parents and base not in state.parents and out not in state.parents and state not in out.parents and state!=out,"disjoint source, output and state")
 need(bool(re.fullmatch(r"[a-f0-9]{64}",a.sha256)) and bool(re.fullmatch(r"[a-f0-9]{64}",a.metadata_receipt_sha256)),"exact actual neutral local source and receipt hash pins required")
 supplied=Path(a.input);src=supplied.resolve(strict=True);need(not supplied.is_symlink(),"exact local source must not be symlink")
 need(host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,"host or output floor")
 pins(base);custody(base,src,a.sha256,a.metadata_receipt_sha256);state.mkdir(mode=0o700);out.mkdir(mode=0o700)
 cmd=[str(NATIVE),"-b","--factory-startup","--disable-autoexec","-t","2","--python-exit-code","17","--python",str(engine/"verify_native_v2421_colorfix.py"),"--","--input",str(src),"--sha256",a.sha256]
 try:receipt,proof=run(cmd,"reopen",state)
 finally:pins(base);custody(base,src,a.sha256,a.metadata_receipt_sha256)
 need(sha(src)==a.sha256 and receipt["sha256"]==a.sha256,"reopen mutated source")
 j=receipt["v24_native_juvenile_persistence"];need(j["persistent_lower_wood_count"]==6 and j["native_attached_leaf_count"]==j["native_fallen_leaf_count"]==(135 if a.species.startswith("rho") else 56) and len(j["actual_ground_contacts"])==j["native_fallen_leaf_count"] and len(j["actual_handoff_witnesses"])==2,"actual independent V2.4 juvenile verification absent")
 jp=receipt["v241_native_surface_seated_laterals"];need(jp["exact_existing_source_face_plans"]==6 and sum(x["frame"]==365 for x in jp["actual_subdivided_surface_contact_witnesses"])==6 and sum(x["frame"]==720 for x in jp["actual_subdivided_surface_contact_witnesses"])==6,"actual independently witnessed cambial lateral attachment absent")
 m=MODEL[a.species];p=receipt["v2421_native_apical_emergence"];c=p["actual_visible_native_stage_counts"];w=p["actual_native_inserted_petiole_witnesses"];h=p["actual_native_abscission_witnesses"];g=p["actual_native_grounded_leaf_contacts"]
 need(p["exact_apical_ledger_sha256"]==m["ledger"] and p["source_legacy_main_display_count"]==m["legacy"] and p["real_native_nodes"]==p["actual_attached_leaf_objects"]==p["actual_fallen_leaf_objects"]==m["nodes"] and p["omitted_collar_source_nodes"]==m["omitted"] and p["native_meristem_vertices"]==(4439 if a.species.startswith("rho") else 2792) and p["native_meristem_max_source_vertex_error_m"]<3e-7,"actual independently reopened measured apical native source identity mismatch")
 need(set(c)==set(m["census"]),"missing actual independent f140/180/205 apical stage evaluations")
 for f,r in m["census"].items():
  q=c[f]
  need(q["actual_individual_visible"]==r["visible"] and q["actual_individual_substantial_count"]==r["substantial"] and abs(q["actual_native_highest_substantial_arc_gap_m"]-r["new_gap"])<3e-6 and abs(q["old_exact_source_gap_m"]-r["old_gap"])<3e-6 and 0<=q["actual_native_highest_substantial_arc_gap_m"]<q["old_exact_source_gap_m"],"native actual source-led apical developmental witness differs")
  need(len({v["node_id"] for v in w if v["frame"]==int(f)})==r["visible"] and sum(v["frame"]==int(f) for v in w)==r["visible"],"actual independently witnessed rising petiole insertion missing")
 need(all(.0001<=v["native_inserted_depth_m"]<=.018 and v["native_exterior_leaf_extent_m"]>.0025 for v in w),"actual visible apical petiole physically unsupported or buried")
 need(len(h)==2 and len({v["node_id"] for v in h})==2 and all(v["native_world_translation_error_m"]<5e-6 and v["native_world_orientation_error_rad"]<5e-5 for v in h),"actual native abscission world handoff mismatch")
 need(len(g)==len({v["node_id"] for v in g})==m["nodes"] and all(v["actual_native_ground_ray_samples"]==5 and -.003<=v["minimum_actual_soil_clearance_m"]<=.0009 for v in g),"actual native fallen surfaces missing physical independent ground contact")
 e=p["errors"];need(e["max_body_support_track_error_m"]<3e-6 and e["max_native_leaf_vertex_error_m"]<3e-7 and e["max_native_leaf_scale_track_error"]<3e-6 and e["max_native_detached_position_error_m"]<3e-6 and e["max_native_handoff_orientation_track_error_rad"]<5e-5,"actual independent native source track mismatch")
 color=p["actual_native_chronological_color_materials"]
 need(len(color)==3 and {v["original_mature_material_name"]for v in color}=={"leaf_dark","leaf_deep","leaf_green"} and all(len(v["actual_native_layers"])==2 and {(u["actual_native_surface_type"],u["actual_native_surface_color_input"])for u in v["actual_native_layers"]}=={("ShaderNodeBsdfPrincipled","Base Color"),("ShaderNodeBsdfTranslucent","Color")} and all(u["actual_stored_node_label"]=="Actual new leaf unfolds pale and matures to original dark sourc" and u["actual_native_green_juvenile_color_factor"] and u["actual_native_red_senescence_factor"] for u in v["actual_native_layers"]) for v in color),"exact actual stronger native chronological color graph proof missing")
 (out/"native-reopen-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
 result=dict(species=a.species,mode="reopen",guard_proof=proof,native_binary_sha256=NATIVE_SHA,source_pins=PINS,output_files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.iterdir()if f.is_file()},exact_accepted_calibrated_native_ledger_sha256=CALIBRATED_NATIVE_LEDGER,previous_actual_author_guard_receipt_sha256=ACTUAL_AUTHOR_GUARD_RECEIPT,calibrated_same_runtime_source_proof_sha256=CALIBRATION_PROOF,actual_neutral_metadata_receipt_sha256=a.metadata_receipt_sha256,actual_colorfix_native_readonly_proof_sha256="b5b95aed9d82f32e12d7a79d1981c0eae37801da06d85c067b9ba07c5919d276",local_only=True,remote_readback_verified=False)
 (out/"guard-receipt.json").write_text(json.dumps(result,indent=2)+"\n")
 print("SEALED_GUARDED_NEW_SOURCE "+json.dumps(result),flush=True)
if __name__=="__main__":main()
