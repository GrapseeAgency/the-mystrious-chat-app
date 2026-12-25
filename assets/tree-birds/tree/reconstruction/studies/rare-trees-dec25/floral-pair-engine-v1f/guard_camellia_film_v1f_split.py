#!/usr/bin/env python3
"""Bounded single-lane exact clean-source three-frame Camellia worker.
Only previously unattempted logical chunks 38–59. Chunk 37 is intentionally excluded.
Author/reopen approval is not render authorization. A separate coordinated
permit and exact readback receipt are mandatory; no auto-retry or substitution.
"""
import argparse,hashlib,json,os,re,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent
ORIGINAL_FILM_GUARD_SHA="e1c83d7a96108cd32ae4441211a6b71ca85ff0d6d6a527c3c6c11c28a2414626"
AUTHOR_GUARD_SHA="de3010d5b45b45ecdc63223ed2e42e591e2be70ecba5ba6276ff6458eb6f5d89"
RENDER_SHA="31d1191779d6bcbba2398d1a7340fb460c796e41b170692ca38f65147e226da3"
REOPEN_SHA="1f73c3796f87a34d8602e13777fa96d18d5002cd9f48cd615779af4e6c29b4a4"
REOPEN_GUARD_RECEIPT_SHA="599f39b42eb2ada8d6ee1f1e0c13327cb5b920e9f499b1c0ab57b773ad0d19a8"
SCOUT_GUARD_SOURCE_SHA="1b1ecbcebdc65b4d45cc54e6464241c7b33c8e9ebee04af88f4689f015895b73"
SCOUT_RECEIPT_SHA="38cce84e7685bddc0d1c4f4e09f1b3e3c6318bd6b5f2f4b9e4744d45d81d82c2"
SCOUT_GUARD_RECEIPT_SHA="c9900949f062bff6de4ab892e9a9668311f4f4d3dc382f1a28a02ed8cb510009"
SCOUT_FRAME_ROWS=[
 {"frame":180,"file":"frame-0180.png","size_bytes":358763,"sha256":"6e24db02ffd982207e8255e2f615e38f8c5f3943e1b67aaf59c004f8069c01aa"},
 {"frame":390,"file":"frame-0390.png","size_bytes":443382,"sha256":"9592bf97c9fe2dd88fb776a0287598217da85ba5b19dcae89f88b1150ca03c01"}]
FIXED_VERIFIER_SHA="75e8d3a962f0d9d16bd2d950f32312e2c21f84775703ae9b66f326fb068cf8eb"
FIXED_REOPEN_GUARD_SHA="e29a8972f01251a7d5d3b4a4e4ade2095f71140615a8598d425ad6d4d8713f26"
REOPEN_FIX_BASE=BASE.parent/"floral-pair-engine-v1f-reopen-fix"
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(BASE/"guard_camellia_film_v1f.py")==ORIGINAL_FILM_GUARD_SHA,"original reviewed film guard changed")
need(sha(BASE/"guard_native_author.py")==AUTHOR_GUARD_SHA,"reviewed native guard dependency pin changed")
need(sha(BASE/"render_native.py")==RENDER_SHA,"reviewed render entry dependency pin changed")
sys.path.insert(0,str(BASE))
import guard_native_author as G
CLEAN={"camellia-japonica":("Camellia-Japonica-Winter-Rose-v1f.blend",7855602,"cd355595f40f6b191d0d751334ecaaacbcc5da047be235ddf1ca13790e96209b")}
WALL=420;RAW=16*1024**2;MAX_OUTPUT_BYTES=120*1024**2;SAMPLES=24
def pins(src,expected,reopen,reopen_sha,scout,scout_guard):
 need(sha(BASE/"guard_camellia_film_v1f.py")==ORIGINAL_FILM_GUARD_SHA,"original reviewed film guard changed")
 G.pins(BASE);need(sha(BASE/"guard_native_author.py")==AUTHOR_GUARD_SHA and sha(BASE/"render_native.py")==RENDER_SHA,"native render closure changed")
 need(src.is_file() and not src.is_symlink() and src.name==expected[0] and src.stat().st_size==expected[1] and sha(src)==expected[2],"exact metadata-clean source mismatch")
 need(reopen_sha==REOPEN_SHA and reopen.is_file() and not reopen.is_symlink() and reopen.stat().st_size==9263 and sha(reopen)==REOPEN_SHA,"independent exact corrected native reopen receipt mismatch")
 need(sha(REOPEN_FIX_BASE/"guard_native_author.py")==FIXED_REOPEN_GUARD_SHA and sha(REOPEN_FIX_BASE/"verify_native.py")==FIXED_VERIFIER_SHA,"corrected native verifier/guard source pin mismatch")
 gp=reopen.with_name("guard-receipt.json")
 need(gp.is_file() and not gp.is_symlink() and sha(gp)==REOPEN_GUARD_RECEIPT_SHA,"independent successful corrected reopen guard receipt mismatch")
 gg=json.loads(gp.read_bytes());expected_pins=dict(G.PINS);expected_pins["verify_native.py"]=FIXED_VERIFIER_SHA
 need(gg.get("species")=="camellia-japonica" and gg.get("mode")=="reopen" and gg.get("native_binary_sha256")==G.NATIVE_SHA and gg.get("source_pins")==expected_pins and gg.get("output_files",{}).get("native-reopen-receipt.json")=={"bytes":9263,"sha256":REOPEN_SHA},"corrected reopen provenance mismatch")
 proof=gg.get("guard_proof",{});guard=proof.get("guard",{})
 need(proof.get("rc")==0 and proof.get("seconds",999)<150 and proof.get("peak_rss_kib",G.RSS)<G.RSS and proof.get("min_host_kib",0)>=G.FLOOR and len(guard.get("cpus",[]))==2 and guard.get("as_bytes")==G.AS and guard.get("file_bytes")==G.FILE and guard.get("blocked_syscalls")==21 and guard.get("socket_eperm_proofs")==3,"corrected native reopen proof not within original safety limits")
 # Independently accepted actual portrait scout evidence is immutable. Safe JSON
 # receipts preserve the original pixel file hashes without publishing PNG UI paths.
 need(sha(BASE/"guard_camellia_reopened_scout_v1f.py")==SCOUT_GUARD_SOURCE_SHA,"accepted scout guard source changed")
 need(scout.is_file() and not scout.is_symlink() and sha(scout)==SCOUT_RECEIPT_SHA and scout_guard.is_file() and not scout_guard.is_symlink() and sha(scout_guard)==SCOUT_GUARD_RECEIPT_SHA,"accepted actual scout receipts missing or changed")
 sr=json.loads(scout.read_bytes());sg=json.loads(scout_guard.read_bytes())
 need(sr.get("scene_sha256")==expected[2] and sr.get("species")=="Camellia japonica L." and sr.get("camera")=="Main fixed root portrait" and sr.get("samples")==SAMPLES and sr.get("width")==360 and sr.get("height")==640 and sr.get("outputs")==SCOUT_FRAME_ROWS,"accepted actual scout identity mismatch")
 need(sg.get("mode")=="scout" and sg.get("species")=="camellia-japonica" and sg.get("source_sha256")==expected[2] and sg.get("reopen_receipt_sha256")==REOPEN_SHA and sg.get("reopen_guard_receipt_sha256")==REOPEN_GUARD_RECEIPT_SHA and sg.get("frame_receipt_sha256")==SCOUT_RECEIPT_SHA and sg.get("frames")==[180,390] and sg.get("samples")==SAMPLES and sg.get("native_binary_sha256")==G.NATIVE_SHA and sg.get("guard_proof",{}).get("rc")==0,"accepted actual scout provenance mismatch")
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
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--permit",choices=["ROOT_COORDINATED_FLORAL_V1F_CAMELLIA_UNATTEMPTED_THREE_FRAME_ONLY"],required=True)
 p.add_argument("--species",choices=sorted(CLEAN),required=True);p.add_argument("--mode",choices=["film_split"],required=True)
 for n in ("input","reopen-receipt","reopen-sha256","scout-receipt","scout-guard-receipt","output","state"):p.add_argument("--"+n,required=True)
 p.add_argument("--chunk",type=int,required=True);p.add_argument("--half",type=int,required=True,choices=[0,1]);p.add_argument("--frames");p.add_argument("--camera",choices=["portrait"],default="portrait")
 a=p.parse_args();q=Path(a.input);r=Path(a.reopen_receipt);sr=Path(a.scout_receipt);sg=Path(a.scout_guard_receipt);out=Path(a.output).absolute();state=Path(a.state).absolute();ex=CLEAN[a.species]
 need(not out.exists() and not state.exists() and out.parent.is_dir() and state.parent.is_dir(),"fresh chunk/output state required; preserve partials")
 need(out!=state and out not in state.parents and state not in out.parents and BASE not in out.parents and BASE not in state.parents,"nonoverlapping paths")
 need(G.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,"host/disk safety floor")
 need(re.fullmatch(r"[a-f0-9]{64}",a.reopen_sha256),"independent native receipt SHA required")
 pins(q,ex,r,a.reopen_sha256,sr,sg)
 rr=json.loads(r.read_bytes());need(rr.get("sha256")==ex[2] and rr.get("editor_native") is True and isinstance(rr.get("states"),dict) and len(rr["states"])>=7,"native reopened clean source required")
 need(rr.get("taxon")=="Camellia japonica L." and rr.get("axis_count")==2608 and rr.get("woody_leafy_spurs")==799 and rr.get("native_actions",{}).get("shoot_seats")==3739 and set(rr["states"])=={"1","85","180","365","400","533","648","710"},"exact verified native geometry/lifecycle receipt schema mismatch")
 need(38<=a.chunk<60 and a.camera=="portrait" and a.frames is None,"unattempted logical chunks 38–59 only; no retry or arbitrary rerender")
 need(out.name==state.name=="chunk-%02d-%s"%(a.chunk,"ab"[a.half]),"immutable indexed half chunk and state basenames required")
 timeline=[1+12*a.chunk+2*i for i in range(6)]
 fs=timeline[3*a.half:3*a.half+3]
 state.mkdir(mode=0o700)
 cmd=[str(G.NATIVE),"-b","--factory-startup","--disable-autoexec","-t","2","--python-exit-code","17","--python",str(BASE/"render_native.py"),"--","--input",str(q.resolve()),"--sha256",ex[2],"--output",str(out),"--frames",",".join(map(str,fs)),"--camera",a.camera,"--samples",str(SAMPLES)]
 try:proof,n=run(cmd,state)
 finally:pins(q,ex,r,a.reopen_sha256,sr,sg)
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
 need(total<=MAX_OUTPUT_BYTES//2,"half chunk total output cap; both halves together remain within original logical-chunk cap")
 # Keep actual PNGs and log on managed cloud; user sees verified silent full film.
 # Proof JSON uses safe basenames only; private logs/PNG metadata never public.
 g=dict(species=a.species,mode=a.mode,chunk=a.chunk,half=a.half,timeline_frames=timeline,original_film_guard_sha256=ORIGINAL_FILM_GUARD_SHA,split_guard_source_sha256=sha(Path(__file__)),source_sha256=ex[2],reopen_receipt_sha256=a.reopen_sha256,reopen_guard_receipt_sha256=REOPEN_GUARD_RECEIPT_SHA,accepted_scout_receipt_sha256=SCOUT_RECEIPT_SHA,accepted_scout_guard_sha256=SCOUT_GUARD_RECEIPT_SHA,frame_receipt_sha256=sha(rec),frames=fs,guard_proof=proof,bytes=total,native_binary_sha256=G.NATIVE_SHA,samples=SAMPLES,scope="Camellia V1f actual native three-frame half; no completed six-frame or full-film claim until independently validated with its counterpart and every original source sample")
 (state/"render-guard-receipt.json").write_text(json.dumps(g,indent=2)+"\n")
 print("SEALED_GUARDED_REAL_FRAME_HALF "+json.dumps(g),flush=True)
if __name__=="__main__":main()
