#!/usr/bin/env python3
"""Exact Camellia V2421 existing authored master - INDEPENDENT LOCAL REOPEN ONLY. Previous author postcondition exit1 retained. Actual canonical ledger extracted and compared every field before pinning this distinct verifier recipe. No author, retry, render, transfer or remote claim.
Run only with explicit root coordination. Restricts CPU, address space, file size,
network syscalls, host and process memory, time, output scope, and source pins.
Failure stops exact owned process group; no retry or guard substitution.
"""
import argparse,hashlib,json,os,re,resource,selectors,shutil,signal,socket,subprocess,sys,time,ctypes as C,errno
from pathlib import Path
NATIVE=Path("/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender")
NATIVE_SHA="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
PINS={'../floral-pair-engine-v2.3-root-ribs/surface_floor.py': '0af1f25cb147b66ae833d272f965ae4890dd5e579c232b6971c08c137933aae6', '../floral-pair-engine-v2.3-root-ribs/vascular_skin_final.py': '3f539ce04fe99716c49f1dd931ace09976474eb46dfc14d510c8d858544beea3', '../floral-pair-engine-v2.3-root-ribs/prior_plant_graph.py': '820dec2fde34c8165bfdd5aac2d513ff3c9ba6934748bdd6b95dd693fa9e6fb8', '../floral-pair-engine-v2.3-root-ribs/root_refinement.py': '17ad7b95a7eebeb0ecc6fb231287a208777d96d3a1200523b27abb7eb57d976f', '../floral-pair-engine-v2.3-root-ribs/bark_refinement.py': 'e03ba44cfcd10277b99ab9914904f71996dd87ad970bfea25a31f27f6057c476', '../floral-pair-engine-v2.3-root-ribs/phenology_verify_plan.py': '320126267fa28beea7c767963345d49879a446fe8d735d51fcde889a11fb148f', '../floral-pair-engine-v2.3-root-ribs/legacy_plant_graph.py': '2d300beca75c3ebbffc29b8ed2fb0c132fe28f17ec5ac581ce801db62147a406', '../floral-pair-engine-v2.3-root-ribs/plant_graph.py': '9a022a41639ca4fc48871733633434bb4b4b14f56fdd2ad83e577b1bfabb788e', '../floral-pair-engine-v2.3-root-ribs/vascular_skin.py': '42334478690845a255257e9b7a308e5daaa2888b897ce9e4a578b41f28d964a0', '../floral-pair-engine-v2.3-root-ribs/native_anatomy.py': '82e5e207684d5612eaeba841cc6e3da67a00a0e1f1941c3cd7797ba100636dc2', '../floral-pair-engine-v2.3-root-ribs/graph_text_codec.py': 'b9d15c3f33d4b5e5794023c1b51928971722b50e47f4ad6207431681f3e7c641', '../floral-pair-engine-v2.3-root-ribs/animation_plan.py': 'fc293e1b68f762e33c1858392e818bc5fa1189a261d63db7f5db1850da6f0fe7', '../floral-pair-engine-v2.3-root-ribs/organs.py': '379798010a235cff6ba4f3065267a575cb99ca31954b909350a7b95796a0b74d', '../floral-pair-engine-v2.3-root-ribs/author.py': '25680aecbc3738903ae302eb700c8c6b6165049ebcf2752b962f6125204f7bbb', '../floral-pair-engine-v2.3-root-ribs/verify_native.py': 'ddcbd4f37f18d00361b5ce47874dac7378deb6a2dc5dcb56fe480ba0360c5949', '../floral-pair-engine-v2.3-root-ribs/guard_native_author.py': '02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60', '../floral-v24-juvenile-persistence/author_v24.py': 'c84797dc5178dd22d322f0aa47630dd644b3a658e41304a9818a6a1ff6a614a0', '../floral-v24-juvenile-persistence/organs_traced.py': '6d26086c2b5cb15784d08679ed10b87c14a9b49990d759fdb35cab5a14e3a6ff', '../floral-v24-juvenile-persistence/juvenile_living_organs.py': 'b19d40a6958813ca847af6828f15ee726aaf1b1b2c20773793592a2be7c73f60', '../floral-v24-juvenile-persistence/verify_native_v24.py': 'e6186130a5f7ba3ab53a7bbda5c31c8a9191b46106a25f1847e6aeb6530e5613', '../floral-v24-juvenile-persistence/verify_juvenile_native.py': 'e152a125ed4f9cbefe364317e49fa1f994f1e114a992450dd75ebcd19ebd1bd0', '../floral-v24-juvenile-persistence/guard_native_v24.py': 'b8d486f73e6ff25ff2c40c4805ca202322e404a03b1d85950e846881a4531992', '../floral-v241-juvenile-surface-seats/author_v241.py': '0b9082f76ba7fbf6d1fe7514b495d21666c4fc72342385ac6b17a53720009134', '../floral-v241-juvenile-surface-seats/surface_seats.py': '420f092979b2d64733525ed94ce0f0424b53c452b6ed9b3ff25d2479c58f603c', '../floral-v241-juvenile-surface-seats/juvenile_living_organs_v241.py': '9444edeef31b818aea81ed0613b521586707b6ebbfe38ca9dc570ac3cfc74bf6', '../floral-v241-juvenile-surface-seats/verify_juvenile_native_v241.py': '9aa2ae2be092a9441cc18aa30d7fc1533e279dfb8ecfbd0068d347acbf4e5800', '../floral-v241-juvenile-surface-seats/verify_surface_supports.py': 'c2471bafbd69320342d8055e2eea7a6c79184fa22e0c9b5af48a58175747bcc1', '../floral-v241-juvenile-surface-seats/verify_native_v241.py': '32758f1bbfc4d17f93cd033de6da877e7b1e7a1872ff32c5fa252e370157b6d1', '../floral-v241-juvenile-surface-seats/guard_native_v241.py': '974a28433f1e19f9cb5f1da1165b3b88f3d034b672688a81eaa69fb2f68eeb62', '../floral-v2421-apical-runtime-source/apical_node_plan.py': 'b416f10dbb40a18d5c1b12a8d23314cffc28d425c807c2f6d00236600e79ecc2', '../floral-v2421-apical-runtime-source/apical_native_organs.py': 'b3bb6ea34ee37b2176e8543874fcc06b75a2126d9343ff9011d2de6ab7765cde', '../floral-v2421-apical-runtime-source/author_v2421_candidate.py': 'da88d07be9afc8e9eff0149483ccedbf9e3b3065f97b7d988bd0cf45ad8576aa', '../floral-v2421-apical-runtime-source/verify_apical_native.py': 'e92f8056eea171389da1101db3f29b6be84fc1de3d9b649bc9bd6a03e3cb5d5f', '../floral-v2421-apical-runtime-source/verify_native_v2421_candidate.py': '0eef08021495c5b4e074d49ea1e1248fb99407504e486ac94e32446f42df1120', '../floral-v242-apical-emergence/apical_node_plan.py': 'b416f10dbb40a18d5c1b12a8d23314cffc28d425c807c2f6d00236600e79ecc2', '../floral-v242-apical-emergence/apical_native_organs.py': '7dcd58efe53ea65cfd402ee20b5d38ed0dea0e1b101ac18dea5a09e76a34d46c', '../floral-v242-apical-emergence/author_v242_candidate.py': '86d8b368222089844d689882ee965bc2d7da8e9abcfb200f9ac8e892b6d894ed', '../floral-v242-apical-emergence/source-apical-proof-readable-compact.json': '95d4348ba4ecb8be0ed5f9fd292f70ee395de3f5d7164f065555a5e8f4485a41', '../floral-v242-apical-emergence/source-apical-organ-geometry-proof.json': '34f2dfff0a09dc6f71afd9c1abebf40ec8b84928e0d55b82d68f2749dc6f0bbf', '../floral-v2421-apical-native-guard-ledger/guard_native_v2421.py': 'aa925be1baa4b37fabf467052133d93131bb498866e80a567ea15905be8ea3e7', '../floral-v2421-camellia-native-ledger-readonly/extract_actual_apical_text.py': '3155fa0aff690c12c2f5a92fd8653fb72d66b54ca63288a1993119838067b982', '../floral-v2421-camellia-native-ledger-readonly/actual-native-apical-ledger-readonly-manifest.json': 'b1d2a8d7f44dfc8bf3dca8a673e30e54d5217971466ed5aa8df5c809d960d97e', '../floral-v2421-camellia-native-ledger-readonly/actual-apical-native-ledger-comparison/actual-native-apical-ledger-canonical.json': '1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644', '../floral-v2421-camellia-native-ledger-readonly/actual-apical-native-ledger-comparison/actual-native-apical-ledger-comparison.json': 'a88447a0125bd8c39c0df6ec189794ff2fa47b0940e83251b76e5b696187f68a', '../floral-v2421-camellia-actual-ledger-preserve-reopen/failed-author-postcondition-actual-local-evidence.json': 'b1b56a7a594aa10d50c823f9a154cc04a1bb10bf345dc1b016fb20820408673b', '../floral-v2421-camellia-actual-ledger-preserve-reopen/neutralize_actual_camellia_v2421_local.py': '7d308ff7983234921c2793a815df9b7c3cfaf703b14a426131dfcd73518dc75b', '../floral-v2421-camellia-actual-ledger-preserve-reopen/guard_actual_camellia_v2421_reopen_only.py': 'f1d330d3ce21f85cc5885b1adc7aea9c824390aea78bb29ab29a95f8ed6021a2', '../floral-v2421-native-color-verifier-fix/verify_apical_native_colorfix.py': '5a3690d7e8a9fae8f178d3d251353df9b3a6be328d63287165009cc518c4ad97', '../floral-v2421-native-color-verifier-fix/verify_native_v2421_colorfix.py': '5f937c26c74a27d6156a7b0726ac4183bdc81438b880ab2845d51bafdeaf03d7', '../floral-v2421-native-color-verifier-fix/native-color-verifier-source-fix-manifest.json': '53c0437d3808687b5207bd6e01d6b1e877ee27ddd0c9cafb8098fc4ecc881a8d', '../floral-v2421-camellia-color-native-readonly/inspect_actual_chronological_material_links.py': '61612f3169ff631eaad9e367752a841fbcef3dbf0272e5ceb12a39a3ee248bbf', '../floral-v2421-camellia-color-native-readonly/actual-chronological-native-color-proof.json': '08a24371c135f3d24875868d5b9c7651e0e5eb2c82c1a6ee11b1cf490eee8a48', '../floral-v2421-camellia-color-native-readonly/actual-native-color-readonly-proof-manifest.json': '3538dd47774b396f0ec6238def46bda2365445d76196ea45bad1006e439d59b8', 'previous-native-color-label-reopen-failure-evidence.json': '6b7a14eb52a16857f7e2488ad7323e1aba8b976fa1768ef93dc0f0b26500fe58'}
NAME={"camellia-japonica":"Camellia-Japonica-Winter-Rose-v2.4.2.1-Apical-Emergence.blend"}
PERMITS={"reopen":"ROOT_COORDINATED_FLORAL_V2421_CAMELLIA_COLORFIX_REOPEN_ONLY"}
MODEL={'camellia-japonica': {'planned': 47, 'nodes': 44, 'omitted': 3, 'legacy': 18, 'ledger': '1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644', 'census': {'140': {'visible': 12, 'substantial': 11, 'new_gap': 0.0865793210104183, 'old_gap': 0.33935782980280954}, '180': {'visible': 27, 'substantial': 25, 'new_gap': 0.18947127705486205, 'old_gap': 0.6355760174140274}, '205': {'visible': 33, 'substantial': 33, 'new_gap': 0.063060524350997, 'old_gap': 0.38783751977463976}}}}
ORIGINAL_SHA='5b86ec4b292e51ab7af7f14e534107f0698183d7e742a1d3a19a514dc5d73359'
ORIGINAL_RECEIPT_SHA='3d4f590d7d457f9abf964396e6b2da9fe02e1f040fa98cf0735c91c0764b98c0'
ORIGINAL_FAILED_POSTCONDITION_SHA='b1b56a7a594aa10d50c823f9a154cc04a1bb10bf345dc1b016fb20820408673b'
EXACT_NATIVE_LEDGER='1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644'
PRIOR_PURE_LEDGER='2bd4857a528eb30819c54c6033de387b42cb5a2078d6bd1a089dfd4cca6ca978'
ACTUAL_READONLY_COMPARISON='a88447a0125bd8c39c0df6ec189794ff2fa47b0940e83251b76e5b696187f68a'
PREVIOUS_GUARD='aa925be1baa4b37fabf467052133d93131bb498866e80a567ea15905be8ea3e7'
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
 # Actual previous separate independent native label-only refusal retained;
 # this is a different stronger verifier source, not old guard retry.
 need(source_sha=='6990b363b0ad858f1a54f7148a1d33e9e799230b681e34b576c1dfe7c0efb61f' and metadata_sha=='844b2da6a60848b71b5b724c11c8f051e02b8b06086a0bb72fc8ef435b708704',"new exact old local neutral source pins differ")
 prior=base/'previous-native-color-label-reopen-failure-evidence.json';observed=base.parent/'floral-v2421-camellia-color-native-readonly/actual-chronological-native-color-proof.json'
 a=json.loads(prior.read_bytes());b=json.loads(observed.read_bytes())
 oldfolder=base.parent/'camellia-japonica/native-v2421-apical-clean-actual-ledger-reopen';oldlog=oldfolder.with_name(oldfolder.name+'-state')/'native-bounded-private.log'
 need(a['prior_reported_guard_exit1'] and a['prior_actual_source_gate_failure']=='native genuine chronological color layer missing' and not a['success_marker_exists'] and a['accepted_result_file_count']==0 and a['actual_clean_local_native_source_sha256']==source_sha and a['actual_neutral_local_metadata_receipt_sha256']==metadata_sha and a['actual_readonly_native_color_proof_sha256']==sha(observed) and oldfolder.is_dir() and not list(oldfolder.iterdir()) and oldlog.stat().st_size==1835 and sha(oldlog)==a['bounded_private_local_log_sha256'],"previous actual failed native color-gate evidence lost")
 need(b['actual_neutral_native_master_sha256']==source_sha and b['actual_neutral_metadata_receipt_sha256']==metadata_sha and b['source_label_literal_characters']==69 and b['actual_SDND_label_field_char_bytes']==64 and b['actual_stored_native_label_exact']=='Actual new leaf unfolds pale and matures to original dark sourc' and b['actual_node_label_storage_truncation_confirmed'] and b['actual_chronological_native_material_count']==3 and all(x['actual_target_growth_nodes']==2 and all(y['actual_native_layer_links_verified'] for y in x['native_linked_chronological_layers']) for x in b['actual_real_native_linked_materials']),"actual source SDNA documented color layer proof mismatch")

 root=base.parent/'camellia-japonica';name=NAME['camellia-japonica']
 original=root/'native-v2421-apical-author'/name;rp=original.parent/'native-source-receipt.json'
 fail=base.parent/'floral-v2421-camellia-actual-ledger-preserve-reopen/failed-author-postcondition-actual-local-evidence.json'
 proof=base.parent/'floral-v2421-camellia-native-ledger-readonly/actual-apical-native-ledger-comparison/actual-native-apical-ledger-comparison.json'
 ledger=proof.with_name('actual-native-apical-ledger-canonical.json');rec=src.parent/'metadata-neutralization-receipt.json'
 need(original.is_file() and not original.is_symlink() and original.stat().st_size==30384557 and sha(original)==ORIGINAL_SHA and rp.is_file() and rp.stat().st_size==6058 and sha(rp)==ORIGINAL_RECEIPT_SHA and not (original.parent/'guard-receipt.json').exists(),"prior actual author local original or failed guard status changed")
 need(fail.stat().st_size==2034 and sha(fail)==ORIGINAL_FAILED_POSTCONDITION_SHA and proof.stat().st_size==3665 and sha(proof)==ACTUAL_READONLY_COMPARISON and ledger.stat().st_size==55295 and sha(ledger)==EXACT_NATIVE_LEDGER,"actual exact decoded ledger or prior failure evidence changed")
 f=json.loads(fail.read_bytes());p=json.loads(proof.read_bytes());r=json.loads(rp.read_bytes())
 need(f['reported_original_supervisor_exit_code']==1 and not f['original_author_guard_success_receipt_exists'] and f['no_retry'] and f['source_master_sha256']==ORIGINAL_SHA and f['source_author_receipt_sha256']==ORIGINAL_RECEIPT_SHA and f['original_author_guard_sha256']==PREVIOUS_GUARD and f['read_only_ledger_comparison_sha256']==ACTUAL_READONLY_COMPARISON and not f['remote_readback_verified'],"previous author rejected postcondition provenance differs")
 e=p['discrete_and_numeric_values']
 need(p['source_master_sha256']==ORIGINAL_SHA and p['source_author_receipt_sha256']==ORIGINAL_RECEIPT_SHA and p['actual_native_ledger_canonical_sha256']==EXACT_NATIVE_LEDGER and p['pure_exact_previous_native_ledger_expected_sha256']==PRIOR_PURE_LEDGER and p['actual_source_node_count']==44 and p['actual_omitted_nodes']==3 and p['actual_legacy_site_count']==18 and e==dict(float_count=1650,float_values_with_nonzero_difference=43,maximum_absolute_float_difference=2.220446049250313e-16,exact_discrete_scalar_count=1599,changed_discrete_values=0) and p['original_untouched'] and not p['native_launch'],"actual prior decoded all-fields numeric equality proof differs")
 need(r['file']==name and r['size_bytes']==original.stat().st_size and r['sha256']==ORIGINAL_SHA and r['v242_apical_node_ledger_sha256']==EXACT_NATIVE_LEDGER and r['v242_legacy_main_leader_display_count']==18 and r['v242_apical_plan_count']==47 and r['v242_source_actual_control_face_plan_count']==44 and r['v242_omitted_collar_plan_count']==3 and r['v242_native_support_object_count']==r['v242_native_attached_leaf_object_count']==r['v242_native_fallen_leaf_object_count']==44 and r['v24_native_juvenile_wood_count']==6 and r['v24_native_individual_attached_leaf_count']==r['v24_native_individual_fallen_leaf_count']==56 and r['v24_same_adult_crown_and_root_source'] and r['v241_actual_surface_seat_source'] and r['v241_native_surface_support_count']==6 and r['nonroot_axes_site_and_clock_exact'] and r['connected_cambial_skin']['connected_components']==1 and r['connected_cambial_skin']['boundary_edges']==0,"actual prior source receipt topology and organ counts differ")
 need(src.is_file() and src.name==name and not src.is_symlink() and src.resolve()==(root/'native-v2421-apical-clean'/name).resolve() and sha(src)==source_sha and rec.is_file() and not rec.is_symlink() and sha(rec)==metadata_sha and rec.stat().st_size<16384,"exact local-derived source/receipt pins differ")
 m=json.loads(rec.read_bytes())
 need(m['species']=='camellia-japonica' and m['source_file']==m['derivative_file']==name and m['source_sha256']==ORIGINAL_SHA and m['source_bytes']==original.stat().st_size and m['derivative_sha256']==source_sha and m['derivative_bytes']==src.stat().st_size and m['source_raw_bytes']==m['derivative_raw_bytes']==118866573 and bool(re.fullmatch(r'[a-f0-9]{64}',m['source_raw_sha256'])) and bool(re.fullmatch(r'[a-f0-9]{64}',m['derivative_raw_sha256'])) and m['raw_equal_outside_exact_value'] and m['original_retained'] and m['private_path_scan_clear'] and m['sdna_structure']=='FileSelectParams' and m['sdna_field']=='char dir[1090]' and m['field_offset']==96 and m['field_size']==1090 and m['cleared_value_bytes']>0 and m['native_reopen_pending'] and m['local_only'] and not m['remote_readback_verified'] and not m['prior_author_guard_success'] and m['original_author_receipt_sha256']==ORIGINAL_RECEIPT_SHA and m['prior_failed_author_evidence_sha256']==ORIGINAL_FAILED_POSTCONDITION_SHA and m['actual_native_ledger_canonical_sha256']==EXACT_NATIVE_LEDGER and m['prior_pure_exact_ledger_sha256']==PRIOR_PURE_LEDGER and m['actual_native_ledger_comparison_sha256']==ACTUAL_READONLY_COMPARISON and m['native_source_guard_sha256']==PREVIOUS_GUARD,"exact original-retained metadata-neutral local derivative proof differs")
def main():
 if len(sys.argv)>2 and sys.argv[1]=="--_worker":
  worker([int(x) for x in sys.argv[2].split(',')],sys.argv[3:]);return
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--permit",choices=sorted(PERMITS.values()),required=True)
 p.add_argument("--mode",choices=["reopen"],required=True);p.add_argument("--species",choices=sorted(NAME),required=True)
 for v in ("output","state","input","sha256","metadata-receipt-sha256"):p.add_argument("--"+v,required=True)
 a=p.parse_args();base=Path(__file__).resolve().parent;engine=base.parent/"floral-v2421-native-color-verifier-fix";out=Path(a.output).absolute();state=Path(a.state).absolute()
 need(a.permit==PERMITS["reopen"],"root separate local exact independent reopen permit required")
 root=base.parent/"camellia-japonica";stem="native-v2421-apical-clean-colorfix-reopen"
 need(out.resolve()==(root/stem).resolve() and state.resolve()==(root/(stem+"-state")).resolve() and not out.is_symlink() and not state.is_symlink(),"fresh distinct independent local exact Cam artifact scope")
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
 result=dict(species=a.species,mode="reopen",guard_proof=proof,native_binary_sha256=NATIVE_SHA,source_pins=PINS,output_files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.iterdir()if f.is_file()},actual_native_ledger_exact_sha256=EXACT_NATIVE_LEDGER,prior_failed_author_evidence_sha256=ORIGINAL_FAILED_POSTCONDITION_SHA,actual_native_readonly_ledger_comparison_sha256=ACTUAL_READONLY_COMPARISON,actual_neutral_metadata_receipt_sha256=a.metadata_receipt_sha256,prior_author_guard_success=False,previous_failed_native_color_verifier_sha256="f1d330d3ce21f85cc5885b1adc7aea9c824390aea78bb29ab29a95f8ed6021a2",previous_actual_failed_color_gate_receipt_sha256="6b7a14eb52a16857f7e2488ad7323e1aba8b976fa1768ef93dc0f0b26500fe58",actual_colorfix_native_readonly_proof_sha256="08a24371c135f3d24875868d5b9c7651e0e5eb2c82c1a6ee11b1cf490eee8a48",local_only=True,remote_readback_verified=False)
 (out/"guard-receipt.json").write_text(json.dumps(result,indent=2)+"\n")
 print("SEALED_GUARDED_NEW_SOURCE "+json.dumps(result),flush=True)
if __name__=="__main__":main()
