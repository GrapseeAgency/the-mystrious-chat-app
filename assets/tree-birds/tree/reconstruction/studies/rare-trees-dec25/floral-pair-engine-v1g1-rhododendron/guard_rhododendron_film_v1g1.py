#!/usr/bin/env python3
"""Bounded single-lane exact clean-source Blender frame worker.
Author/reopen approval is not render authorization. A separate coordinated
permit and exact readback receipt are mandatory; no auto-retry or substitution.
"""
import argparse,hashlib,json,os,re,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent
AUTHOR_GUARD_SHA="ede35a22a6d9b80dd5b7c3a8d3884b4ac7321d3ccf1b71a3d2b09255832f6d6d"
RENDER_SHA="31d1191779d6bcbba2398d1a7340fb460c796e41b170692ca38f65147e226da3"
REOPEN_SHA="b0570d0975249bd20ae065cc868f9b2c1075a1ec44c16f725581d634f8846720"
REOPEN_GUARD_SHA="b0a3a96353ffc7ce1867aa27f3529dd2192803cf455d82b0a8c372c9aba0dc45"
SCOUT_GUARD_SOURCE_SHA="e1bd0f309368c32e51f13fdd130071a607ad7ea67dfeec458bf1b55ea780a0a3"
SCOUT_RECEIPT_SHA="02b1ddaeb1e2bf5c710bd19bbca4090edd5e28f8b4e156acec34f1cc23b785c3"
SCOUT_GUARD_RECEIPT_SHA="aef347ba95becd8c70dfbeacdc534129f0e4a3cfb0497af59220f46a51d9c18f"
SCOUT_FRAME_SHA="d4d4445234c95dad6f593d22d5f37f25503751d755f35db5b1efc654b6a64fb1"
SCOUT_SAFE_PNG_SHA="8152d4ffc8c73e18b7479058cb7710384e39c6c712344a87bee18e0407fd5493"
SCOUT_SAFE_RECEIPT_SHA="15abd9e9eee6eda8a5a598615ca2695e8b10404843d198251c83a45be5f2fec3"
SCOUT_ROWS=[{"frame":407,"file":"frame-0407.png","size_bytes":435492,"sha256":SCOUT_FRAME_SHA}]
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(BASE/"guard_native_author.py")==AUTHOR_GUARD_SHA,"reviewed native guard dependency pin changed")
need(sha(BASE/"render_native.py")==RENDER_SHA,"reviewed render entry dependency pin changed")
sys.path.insert(0,str(BASE))
import guard_native_author as G
CLEAN={"rhododendron-arboreum":("Rhododendron-Arboreum-Crimson-Corymb-v1g1.blend",15405615,"3e740cb754e7294efaa39e05876290d996555db73eef5b728b9bcc675407804a")}
WALL=420;RAW=16*1024**2;MAX_OUTPUT_BYTES=120*1024**2;SAMPLES=24
def pins(src,expected,reopen,reopen_sha,reopen_guard_sha,scout,scout_guard,safe_scout,safe_scout_receipt):
 G.pins(BASE);need(sha(BASE/"guard_native_author.py")==AUTHOR_GUARD_SHA and sha(BASE/"render_native.py")==RENDER_SHA,"native render closure changed")
 need(src.is_file() and not src.is_symlink() and src.name==expected[0] and src.stat().st_size==expected[1] and sha(src)==expected[2],"exact metadata-clean source mismatch")
 need(reopen_sha==REOPEN_SHA and re.fullmatch(r"[a-f0-9]{64}",reopen_sha) and reopen.is_file() and not reopen.is_symlink() and sha(reopen)==reopen_sha,"independent exact V1g1 native reopen receipt mismatch")
 gp=reopen.with_name("guard-receipt.json")
 need(reopen_guard_sha==REOPEN_GUARD_SHA and re.fullmatch(r"[a-f0-9]{64}",reopen_guard_sha) and gp.is_file() and not gp.is_symlink() and sha(gp)==reopen_guard_sha,"independent V1g1 reopen guard receipt mismatch")
 gg=json.loads(gp.read_bytes());need(gg.get("species")=="rhododendron-arboreum" and gg.get("mode")=="reopen" and gg.get("native_binary_sha256")==G.NATIVE_SHA and gg.get("source_pins")==G.PINS and gg.get("output_files",{}).get("native-reopen-receipt.json")=={"bytes":reopen.stat().st_size,"sha256":reopen_sha},"exact V1g1 reopen provenance mismatch")
 proof=gg.get("guard_proof",{});guard=proof.get("guard",{})
 need(proof.get("rc")==0 and proof.get("seconds",999)<150 and proof.get("peak_rss_kib",G.RSS)<G.RSS and proof.get("min_host_kib",0)>=G.FLOOR and len(set(guard.get("cpus",[])))==2 and guard.get("as_bytes")==G.AS and guard.get("file_bytes")==G.FILE and guard.get("blocked_syscalls")==21 and guard.get("socket_eperm_proofs")==3,"V1g1 native reopen proof outside original safety limits")
 # Accepted f407 is the same exact clean scene, frame, stock renderer,
 # camera and sample setting. Preserve its actual pixels and source provenance.
 need(sha(BASE/"guard_rhododendron_v1g1_peak_scout.py")==SCOUT_GUARD_SOURCE_SHA,"accepted peak scout source changed")
 need(scout.is_file() and not scout.is_symlink() and sha(scout)==SCOUT_RECEIPT_SHA and scout_guard.is_file() and not scout_guard.is_symlink() and sha(scout_guard)==SCOUT_GUARD_RECEIPT_SHA,"accepted actual peak receipts changed")
 sr=json.loads(scout.read_bytes());sg=json.loads(scout_guard.read_bytes())
 need(sr.get("scene_sha256")==expected[2] and sr.get("species")=="Rhododendron arboreum Sm." and sr.get("camera")=="Main fixed root portrait" and sr.get("samples")==SAMPLES and sr.get("width")==360 and sr.get("height")==640 and sr.get("outputs")==SCOUT_ROWS,"accepted original peak frame settings mismatch")
 need(sg.get("species")=="rhododendron-arboreum" and sg.get("mode")=="scout" and sg.get("source_sha256")==expected[2] and sg.get("reopen_receipt_sha256")==REOPEN_SHA and sg.get("reopen_guard_receipt_sha256")==REOPEN_GUARD_SHA and sg.get("frame_receipt_sha256")==SCOUT_RECEIPT_SHA and sg.get("frames")==[407] and sg.get("native_binary_sha256")==G.NATIVE_SHA and sg.get("samples")==SAMPLES and sg.get("guard_proof",{}).get("rc")==0,"accepted original peak native guard proof mismatch")
 need(safe_scout.name=="frame-0407.png" and safe_scout.is_file() and not safe_scout.is_symlink() and safe_scout.stat().st_size==434866 and sha(safe_scout)==SCOUT_SAFE_PNG_SHA and safe_scout_receipt.is_file() and not safe_scout_receipt.is_symlink() and sha(safe_scout_receipt)==SCOUT_SAFE_RECEIPT_SHA,"accepted metadata-neutral actual f407 asset mismatch")
 sp=json.loads(safe_scout_receipt.read_bytes());need(sp.get("species")=="rhododendron-arboreum" and sp.get("frame")==407 and sp.get("source_sha256")==expected[2] and sp.get("native_frame_sha256")==SCOUT_FRAME_SHA and sp.get("native_frame_receipt_sha256")==SCOUT_RECEIPT_SHA and sp.get("native_guard_receipt_sha256")==SCOUT_GUARD_RECEIPT_SHA and sp.get("safe_png_sha256")==SCOUT_SAFE_PNG_SHA and sp.get("decoded_filtered_pixel_bytes_identical") is True,"accepted peak pixel identity receipt mismatch")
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
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--permit",choices=["ROOT_COORDINATED_FLORAL_V1G1_RHODODENDRON_FILM_CHUNK_ONLY"],required=True)
 p.add_argument("--species",choices=sorted(CLEAN),required=True);p.add_argument("--mode",choices=["film"],required=True)
 for n in ("input","reopen-receipt","reopen-sha256","reopen-guard-sha256","scout-receipt","scout-guard-receipt","safe-scout-png","safe-scout-receipt","output","state"):p.add_argument("--"+n,required=True)
 p.add_argument("--chunk",type=int);p.add_argument("--frames");p.add_argument("--camera",choices=["portrait"],default="portrait")
 a=p.parse_args();q=Path(a.input);r=Path(a.reopen_receipt);sr=Path(a.scout_receipt);sg=Path(a.scout_guard_receipt);sp=Path(a.safe_scout_png);spr=Path(a.safe_scout_receipt);out=Path(a.output).absolute();state=Path(a.state).absolute();ex=CLEAN[a.species]
 need(not out.exists() and not state.exists() and out.parent.is_dir() and state.parent.is_dir(),"fresh chunk/output state required; preserve partials")
 need(out!=state and out not in state.parents and state not in out.parents and BASE not in out.parents and BASE not in state.parents,"nonoverlapping paths")
 need(G.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,"host/disk safety floor")
 need(re.fullmatch(r"[a-f0-9]{64}",a.reopen_sha256),"independent native receipt SHA required")
 pins(q,ex,r,a.reopen_sha256,a.reopen_guard_sha256,sr,sg,sp,spr)
 rr=json.loads(r.read_bytes());need(rr.get("sha256")==ex[2] and rr.get("editor_native") is True and isinstance(rr.get("states"),dict) and len(rr["states"])>=7,"native reopened clean source required")
 need(rr.get("taxon")=="Rhododendron arboreum Sm." and rr.get("axis_count")==3446 and rr.get("woody_leafy_spurs")==1530 and rr.get("inner_leafy_spurs")==684 and rr.get("native_actions",{}).get("shoot_seats")==4618 and rr.get("states",{}).get("365",{}).get("visible_mature_leaf_geometry_instances",0)>50000 and set(rr["states"])=={"1","85","180","365","400","533","648","710"},"exact verified native geometry/lifecycle receipt schema mismatch")
 need(a.chunk is not None and 0<=a.chunk<60 and a.camera=="portrait" and a.frames is None,"only exact indexed odd native film chunks")
 need(out.name==state.name=="chunk-%02d"%a.chunk,"immovable indexed native chunk basenames required")
 timeline=[1+12*a.chunk+2*i for i in range(6)]
 fs=[f for f in timeline if f!=407]
 # Chunk 33 uses the actual already-rendered identical-source f407 from the
 # accepted scout. Render only its other five unique source frames. Never say
 # that f407 was newly rendered in this run; the sealer preserves exact proof.
 reused=407 if 407 in timeline else None
 state.mkdir(mode=0o700)
 cmd=[str(G.NATIVE),"-b","--factory-startup","--disable-autoexec","-t","2","--python-exit-code","17","--python",str(BASE/"render_native.py"),"--","--input",str(q.resolve()),"--sha256",ex[2],"--output",str(out),"--frames",",".join(map(str,fs)),"--camera",a.camera,"--samples",str(SAMPLES)]
 try:proof,n=run(cmd,state)
 finally:pins(q,ex,r,a.reopen_sha256,a.reopen_guard_sha256,sr,sg,sp,spr)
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
 g=dict(species=a.species,mode=a.mode,source_sha256=ex[2],reopen_receipt_sha256=a.reopen_sha256,reopen_guard_receipt_sha256=a.reopen_guard_sha256,accepted_scout_receipt_sha256=SCOUT_RECEIPT_SHA,accepted_scout_guard_sha256=SCOUT_GUARD_RECEIPT_SHA,accepted_scout_safe_receipt_sha256=SCOUT_SAFE_RECEIPT_SHA,frame_receipt_sha256=sha(rec),frames=fs,timeline_frames=timeline,reused_native_scout_frame=reused,reused_native_scout_sha256=SCOUT_FRAME_SHA if reused is not None else None,guard_proof=proof,bytes=total,native_binary_sha256=G.NATIVE_SHA,samples=SAMPLES,scope="Rhododendron V1g1 actual guarded film chunk; exact accepted native f407 reused only in chunk33, never mislabeled newly rendered; no full film yet")
 (state/"render-guard-receipt.json").write_text(json.dumps(g,indent=2)+"\n")
 print("SEALED_GUARDED_REAL_FRAME_CHUNK "+json.dumps(g),flush=True)
if __name__=="__main__":main()
