#!/usr/bin/env python3
"""Bounded single-lane exact clean-source Blender frame worker.
Author/reopen approval is not render authorization. A separate coordinated
permit and exact readback receipt are mandatory; no auto-retry or substitution.
"""
import argparse,hashlib,json,os,re,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent
AUTHOR_GUARD_SHA="de3010d5b45b45ecdc63223ed2e42e591e2be70ecba5ba6276ff6458eb6f5d89"
RENDER_SHA="31d1191779d6bcbba2398d1a7340fb460c796e41b170692ca38f65147e226da3"
REOPEN_SHA="c91743cef1eaca80bc2739ad78b55b0992db26dbabbf2f2c92515457a6970e62"
REOPEN_GUARD_RECEIPT_SHA="667867e5d4d3b811fb9861a4509555f9989d86c7812ec0fb4f21834ed3161883"
FIXED_VERIFIER_SHA="75e8d3a962f0d9d16bd2d950f32312e2c21f84775703ae9b66f326fb068cf8eb"
FIXED_REOPEN_GUARD_SHA="e29a8972f01251a7d5d3b4a4e4ade2095f71140615a8598d425ad6d4d8713f26"
REOPEN_FIX_BASE=BASE.parent/"floral-pair-engine-v1f-reopen-fix"
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(BASE/"guard_native_author.py")==AUTHOR_GUARD_SHA,"reviewed native guard dependency pin changed")
need(sha(BASE/"render_native.py")==RENDER_SHA,"reviewed render entry dependency pin changed")
sys.path.insert(0,str(BASE))
import guard_native_author as G
CLEAN={"rhododendron-arboreum":("Rhododendron-Arboreum-Crimson-Corymb-v1f.blend",11077815,"95d8069808d23639aa27834feac15619ffbe0e5689924b36a67c842c01550a78")}
WALL=420;RAW=16*1024**2;MAX_OUTPUT_BYTES=120*1024**2;SAMPLES=24
def pins(src,expected,reopen,reopen_sha):
 G.pins(BASE);need(sha(BASE/"guard_native_author.py")==AUTHOR_GUARD_SHA and sha(BASE/"render_native.py")==RENDER_SHA,"native render closure changed")
 need(src.is_file() and not src.is_symlink() and src.name==expected[0] and src.stat().st_size==expected[1] and sha(src)==expected[2],"exact metadata-clean source mismatch")
 need(reopen_sha==REOPEN_SHA and reopen.is_file() and not reopen.is_symlink() and reopen.stat().st_size==9503 and sha(reopen)==REOPEN_SHA,"independent exact corrected native reopen receipt mismatch")
 need(sha(REOPEN_FIX_BASE/"guard_native_author.py")==FIXED_REOPEN_GUARD_SHA and sha(REOPEN_FIX_BASE/"verify_native.py")==FIXED_VERIFIER_SHA,"corrected native verifier/guard source pin mismatch")
 gp=reopen.with_name("guard-receipt.json")
 need(gp.is_file() and not gp.is_symlink() and sha(gp)==REOPEN_GUARD_RECEIPT_SHA,"independent successful corrected reopen guard receipt mismatch")
 gg=json.loads(gp.read_bytes());expected_pins=dict(G.PINS);expected_pins["verify_native.py"]=FIXED_VERIFIER_SHA
 need(gg.get("species")=="rhododendron-arboreum" and gg.get("mode")=="reopen" and gg.get("native_binary_sha256")==G.NATIVE_SHA and gg.get("source_pins")==expected_pins and gg.get("output_files",{}).get("native-reopen-receipt.json")=={"bytes":9503,"sha256":REOPEN_SHA},"corrected reopen provenance mismatch")
 proof=gg.get("guard_proof",{});guard=proof.get("guard",{})
 need(proof.get("rc")==0 and proof.get("seconds",999)<150 and proof.get("peak_rss_kib",G.RSS)<G.RSS and proof.get("min_host_kib",0)>=G.FLOOR and len(guard.get("cpus",[]))==2 and guard.get("as_bytes")==G.AS and guard.get("file_bytes")==G.FILE and guard.get("blocked_syscalls")==21 and guard.get("socket_eperm_proofs")==3,"corrected native reopen proof not within original safety limits")
def run(cmd,state):
 cpus=sorted(os.sched_getaffinity(0))[:2];need(len(cpus)==2,"two coordinated CPUs unavailable")
 env=dict(PATH="/usr/bin:/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",TZ="UTC",PYTHONNOUSERSITE="1",PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="2",MKL_NUM_THREADS="1",MALLOC_ARENA_MAX="2")
 for var,n in dict(HOME="home",TMPDIR="tmp",XDG_CACHE_HOME="cache",XDG_CONFIG_HOME="config",XDG_DATA_HOME="data",BLENDER_USER_CONFIG="blender-config",BLENDER_USER_SCRIPTS="blender-scripts").items():
  q=state/n;q.mkdir(mode=0o700);env[var]=str(q)
 launcher=[str(Path(sys.executable).resolve()),"-I","-B",str(Path(__file__).resolve()),"--_worker",",".join(map(str,cpus))]+cmd
 buf=bytearray();t=time.monotonic();minhost=G.host();peak=0;failure=None
 p=subprocess.Popen(launcher,env=env,cwd=state,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,close_fds=True,start_new_session=True)
 with selectors.DefaultSelector() as sel:
  sel.register(p.stdout,selectors.EVENT_READ);os.set_blocking(p.stdout.fileno(),False);eof=False
  try:
   while not eof or p.poll() is None:
    peak=max(peak,G.rss_kb(p.pid));minhost=min(minhost,G.host());need(peak<G.RSS,"conservative RSS cap crossed; stop, no retry")
    need(minhost>=G.FLOOR,"host memory floor crossed; stop, no retry")
    need(time.monotonic()-t<WALL,"render wall cap crossed; stop, no retry")
    for key,_ in sel.select(.08):
     try:b=os.read(key.fd,32768)
     except BlockingIOError:continue
     if b:buf.extend(b);need(len(buf)<=RAW,"native log hard cap")
     else:sel.unregister(key.fileobj);eof=True
    if eof and p.poll() is None:time.sleep(.08)
  except BaseException as e:
   failure=e;G.stop(p)
  finally:
   (state/"native-render-private.log").write_bytes(bytes(buf) if len(buf)<=131072 else bytes(buf[:65536])+b"\n[bounded middle omitted]\n"+bytes(buf[-65536:]))
 if failure:raise failure
 need(p.returncode==0,"native process failed; private evidence preserved, no retry")
 logs=buf.decode("utf-8","replace").splitlines()
 gs=[json.loads(l[len("GUARD_NATIVE_AUTHOR "):]) for l in logs if l.startswith("GUARD_NATIVE_AUTHOR ")]
 done=[l for l in logs if l.startswith("SEALED_NATIVE_FRAMES ")]
 need(len(gs)==1 and len(done)==1,"missing effective native guard or complete marker")
 g=gs[0];need(g["cpus"]==cpus and g["as_bytes"]==G.AS and g["file_bytes"]==G.FILE and g["blocked_syscalls"]==21 and g["socket_eperm_proofs"]==3,"effective resource/network guard mismatch")
 return dict(rc=0,seconds=round(time.monotonic()-t,3),peak_rss_kib=peak,min_host_kib=minhost,guard=g),int(done[0].split()[-1])
def main():
 if len(sys.argv)>2 and sys.argv[1]=="--_worker":
  # Same pre-exec sandbox / pinned stock binary as author lane, with a separately
  # reviewed frame entry and outer permit required before launch.
  G.worker([int(x) for x in sys.argv[2].split(',')],sys.argv[3:]);return
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--permit",choices=["ROOT_COORDINATED_FLORAL_V1F_RHODODENDRON_REOPENED_SCOUT_ONLY"],required=True)
 p.add_argument("--species",choices=sorted(CLEAN),required=True);p.add_argument("--mode",choices=["scout"],required=True)
 for n in ("input","reopen-receipt","reopen-sha256","output","state"):p.add_argument("--"+n,required=True)
 p.add_argument("--chunk",type=int);p.add_argument("--frames");p.add_argument("--camera",choices=["portrait"],default="portrait")
 a=p.parse_args();q=Path(a.input);r=Path(a.reopen_receipt);out=Path(a.output).absolute();state=Path(a.state).absolute();ex=CLEAN[a.species]
 need(not out.exists() and not state.exists() and out.parent.is_dir() and state.parent.is_dir(),"fresh chunk/output state required; preserve partials")
 need(out!=state and out not in state.parents and state not in out.parents and BASE not in out.parents and BASE not in state.parents,"nonoverlapping paths")
 need(G.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,"host/disk safety floor")
 need(re.fullmatch(r"[a-f0-9]{64}",a.reopen_sha256),"independent native receipt SHA required")
 pins(q,ex,r,a.reopen_sha256)
 rr=json.loads(r.read_bytes());need(rr.get("sha256")==ex[2] and rr.get("editor_native") is True and isinstance(rr.get("states"),dict) and len(rr["states"])>=7,"native reopened clean source required")
 need(rr.get("taxon")=="Rhododendron arboreum Sm." and rr.get("axis_count")==2762 and rr.get("woody_leafy_spurs")==846 and rr.get("native_actions",{}).get("shoot_seats")==3934 and set(rr["states"])=={"1","85","180","365","400","533","648","710"},"exact verified native geometry/lifecycle receipt schema mismatch")
 need(a.chunk is None and a.camera=="portrait" and a.frames=="180,407","only authorized early/peak portrait scout source frames")
 fs=[int(x) for x in a.frames.split(',')]
 state.mkdir(mode=0o700)
 cmd=[str(G.NATIVE),"-b","--factory-startup","--disable-autoexec","-t","2","--python-exit-code","17","--python",str(BASE/"render_native.py"),"--","--input",str(q.resolve()),"--sha256",ex[2],"--output",str(out),"--frames",",".join(map(str,fs)),"--camera",a.camera,"--samples",str(SAMPLES)]
 try:proof,n=run(cmd,state)
 finally:pins(q,ex,r,a.reopen_sha256)
 rec=out/"complete.json";need(rec.is_file() and n==len(fs),"all requested native frames must seal")
 j=json.loads(rec.read_bytes());camera="Main fixed root portrait" if a.camera=="portrait" else "Detail camera • authored bloom anatomy"
 need(j.get("scene_sha256")==ex[2] and j.get("camera")==camera and j.get("samples")==SAMPLES and j.get("width")==360 and j.get("height")==640,"native frame receipt identity mismatch")
 need([v["frame"] for v in j["outputs"]]==fs,"exact rendered source sample sequence mismatch")
 need(set(f.name for f in out.iterdir())=={"complete.json",*{"frame-%04d.png"%f for f in fs}},"unexpected frame output paths")
 total=0
 for v in j["outputs"]:
  qf=out/v["file"];need(qf.name=="frame-%04d.png"%v["frame"] and qf.is_file() and not qf.is_symlink() and sha(qf)==v["sha256"] and qf.stat().st_size==v["size_bytes"],"actual PNG hash mismatch")
  with qf.open("rb") as f:h=f.read(24)
  need(h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack(">2I",h[16:24])==(360,640),"PNG raster mismatch")
  total+=qf.stat().st_size
 need(total<=MAX_OUTPUT_BYTES,"chunk total output cap")
 # Keep actual PNGs and log on managed cloud; user sees verified silent full film.
 # Proof JSON uses safe basenames only; private logs/PNG metadata never public.
 g=dict(species=a.species,mode=a.mode,source_sha256=ex[2],reopen_receipt_sha256=a.reopen_sha256,reopen_guard_receipt_sha256=REOPEN_GUARD_RECEIPT_SHA,frame_receipt_sha256=sha(rec),frames=fs,guard_proof=proof,bytes=total,native_binary_sha256=G.NATIVE_SHA,samples=SAMPLES,scope="V1f actual native early/peak scout only, no complete film or app parity")
 (state/"render-guard-receipt.json").write_text(json.dumps(g,indent=2)+"\n")
 print("SEALED_GUARDED_REAL_FRAME_CHUNK "+json.dumps(g),flush=True)
if __name__=="__main__":main()
