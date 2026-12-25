#!/usr/bin/env python3
"""Coordinated, exact clean Camellia V2.1 one-frame native anatomy scout.
Separate render permit; no author/reopen/save, no retry or concurrent lane.
Original bounded supervisor render function and pre-exec guard unchanged.
"""
import argparse,hashlib,json,os,re,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent
AUTHOR_BASE=BASE.parent/'floral-pair-engine-v21-camellia-phenology-reopen'
AUTHOR_GUARD_SHA='4706ac9335ed22f85ae7ffe97f881d6d6fd7a2d8edbe3d05418e5f08a2767814'
RENDER_SHA='0d36cf503ecf5b836ec54fe3bd67617f0aca661da67bd983bf151597b31f4ba0'
REOPEN_SHA='8976c1b5d7b2519815b944de9ec2a0c3506569ad94552b2467401467af81b413'
REOPEN_GUARD_RECEIPT_SHA='15cd34fc8469d5b9525336ae0a318c753d2fff9e9b772d1cd93876fe4baa59f3'
FIXED_VERIFIER_SHA='eadc0a5dd1a76257ffcd14b6c86ab4cc11d27bc4acfa87587d5ce1b056e21fbd'
CLEAN={'camellia-japonica':('Camellia-Japonica-Winter-Rose-v2.1-Anatomy.blend',26650037,'c6ad2c5ed9b4fdd903414bd8da2fd082f3575e6b6d0f7b3fa7ef66580cf8be51')}
SHOTS={'root-plate':(365,'V21 native root plate | actual connected anatomy'),'flower-branch':(390,'V21 native flowering branch | attached corollas and leaves'),'birth-1':(1,'V21 native birth inspection | actual physical stage'),'birth-85':(85,'V21 native birth inspection | actual physical stage'),'birth-180':(180,'V21 native birth inspection | actual physical stage'),'portrait':(390,'Main fixed root portrait')}
WALL=420;RAW=16*1024**2;MAX_OUTPUT_BYTES=120*1024**2;SAMPLES=24
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(AUTHOR_BASE/'guard_native_author.py')==AUTHOR_GUARD_SHA,'exact reviewed guard dependency changed')
need(sha(BASE/'render_native_scout.py')==RENDER_SHA,'exact reviewed render source changed')
sys.path.insert(0,str(AUTHOR_BASE))
import guard_native_author as G

def pins(src,expected,reopen,reopen_sha):
 G.pins(AUTHOR_BASE);need(sha(AUTHOR_BASE/'guard_native_author.py')==AUTHOR_GUARD_SHA and sha(BASE/'render_native_scout.py')==RENDER_SHA,'scout source closure changed')
 need(src.is_file() and not src.is_symlink() and src.name==expected[0] and src.stat().st_size==expected[1] and sha(src)==expected[2],'exact clean source mismatch')
 need(reopen_sha==REOPEN_SHA and reopen.is_file() and not reopen.is_symlink() and reopen.stat().st_size==13350 and sha(reopen)==REOPEN_SHA,'exact successful independent native reopen receipt mismatch')
 need(sha(AUTHOR_BASE/'verify_native.py')==FIXED_VERIFIER_SHA,'independent verifier pin mismatch')
 gp=reopen.with_name('guard-receipt.json');need(gp.is_file() and not gp.is_symlink() and gp.stat().st_size==1575 and sha(gp)==REOPEN_GUARD_RECEIPT_SHA,'successful native reopen guard receipt mismatch')
 gg=json.loads(gp.read_bytes());need(gg.get('species')=='camellia-japonica' and gg.get('mode')=='reopen' and gg.get('native_binary_sha256')==G.NATIVE_SHA and gg.get('source_pins')==G.PINS and gg.get('output_files',{}).get('native-reopen-receipt.json')=={'bytes':13350,'sha256':REOPEN_SHA},'independent reopen provenance mismatch')
 proof=gg.get('guard_proof',{});guard=proof.get('guard',{});need(proof.get('rc')==0 and proof.get('seconds',999)<150 and proof.get('peak_rss_kib',G.RSS)<G.RSS and proof.get('min_host_kib',0)>=G.FLOOR and len(guard.get('cpus',[]))==2 and guard.get('as_bytes')==G.AS and guard.get('file_bytes')==G.FILE and guard.get('blocked_syscalls')==21 and guard.get('socket_eperm_proofs')==3,'reopen proof out of original resource bounds')
 rr=json.loads(reopen.read_bytes());wood=rr.get('native_evaluated_welded_skin',{});cohorts=rr.get('camellia_winter_native_cohorts',{});f648=cohorts.get('648',{});f720=cohorts.get('720',{});need(rr.get('sha256')==expected[2] and rr.get('taxon')=='Camellia japonica L.' and rr.get('editor_native') is True and rr.get('axis_count')==2608 and rr.get('native_shoot_count')==3739 and rr.get('native_flower_count')==559 and wood.get('connected_components')==1 and wood.get('boundary_edges')==0 and wood.get('vertices')==129260 and f648.get('closed_bud_sites')==389 and f648.get('partially_emerging_sites')==99 and f720.get('near_fully_unfolded_bloom_sites')==559,'exact actual verified anatomy/phenology receipt mismatch')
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
 if len(sys.argv)>2 and sys.argv[1]=='--_worker':
  G.worker([int(x) for x in sys.argv[2].split(',')],sys.argv[3:]);return
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',choices=['ROOT_COORDINATED_CAMELLIA_V21_SINGLE_ANATOMY_SCOUT_ONLY'],required=True)
 p.add_argument('--species',choices=sorted(CLEAN),required=True);p.add_argument('--mode',choices=['scout'],required=True)
 for n in ('input','reopen-receipt','reopen-sha256','output','state'):p.add_argument('--'+n,required=True)
 p.add_argument('--frames',required=True);p.add_argument('--camera',choices=sorted(SHOTS),required=True)
 a=p.parse_args();q=Path(a.input);r=Path(a.reopen_receipt);out=Path(a.output).absolute();state=Path(a.state).absolute();ex=CLEAN[a.species]
 need(not out.exists() and not state.exists() and out.parent.is_dir() and state.parent.is_dir(),'fresh output/state required; preserve prior outputs')
 need(out!=state and out not in state.parents and state not in out.parents and BASE not in out.parents and BASE not in state.parents and AUTHOR_BASE not in out.parents and AUTHOR_BASE not in state.parents,'nonoverlapping paths')
 need(G.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,'host/disk safety floor')
 need(re.fullmatch(r'[a-f0-9]{64}',a.reopen_sha256),'native receipt SHA required');pins(q,ex,r,a.reopen_sha256)
 f,camera=SHOTS[a.camera];need(a.frames==str(f),'exact separately granted single-shot source frame required');fs=[f]
 state.mkdir(mode=0o700)
 cmd=[str(G.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(BASE/'render_native_scout.py'),'--','--input',str(q.resolve()),'--sha256',ex[2],'--output',str(out),'--frames',a.frames,'--camera',a.camera,'--samples',str(SAMPLES)]
 try:proof,n=run(cmd,state)
 finally:pins(q,ex,r,a.reopen_sha256)
 rec=out/'complete.json';need(rec.is_file() and n==1,'one real native frame must seal')
 j=json.loads(rec.read_bytes());need(j.get('scene_sha256')==ex[2] and j.get('camera')==camera and j.get('shot')==a.camera and j.get('source_frame')==f and j.get('samples')==SAMPLES and j.get('denoiser')=='OPENIMAGEDENOISE' and j.get('width')==360 and j.get('height')==640 and j.get('original_visibility_unchanged') is True and j.get('no_scene_save') is True,'native shot identity/configuration mismatch')
 if a.camera=='root-plate':
  c=j.get('composition',{});need(c.get('root_axes_with_visible_surface_witness',0)>=3 and c.get('branch_visibility_ray_hits',0)>=2 and len(c.get('root_ground_witnesses',{}))==6,'actual root/union composition witness failure')
 need([v['frame'] for v in j['outputs']]==fs,'exact native rendered shot mismatch')
 need(set(f.name for f in out.iterdir())=={'complete.json','frame-%04d.png'%f},'unexpected native frame output paths')
 total=0
 for v in j['outputs']:
  qf=out/v['file'];need(qf.name=='frame-%04d.png'%v['frame'] and qf.is_file() and not qf.is_symlink() and sha(qf)==v['sha256'] and qf.stat().st_size==v['size_bytes'],'actual PNG hash mismatch')
  with qf.open('rb') as handle:h=handle.read(24)
  need(h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>2I',h[16:24])==(360,640),'native PNG raster mismatch');total+=qf.stat().st_size
 need(total<=MAX_OUTPUT_BYTES,'single shot total output cap')
 g=dict(species=a.species,mode=a.mode,shot=a.camera,source_sha256=ex[2],reopen_receipt_sha256=a.reopen_sha256,reopen_guard_receipt_sha256=REOPEN_GUARD_RECEIPT_SHA,frame_receipt_sha256=sha(rec),frames=fs,guard_proof=proof,bytes=total,native_binary_sha256=G.NATIVE_SHA,samples=SAMPLES,scope='Camellia V2.1 actual single native anatomy scout, no film or app or saved scene claim')
 (state/'render-guard-receipt.json').write_text(json.dumps(g,indent=2)+'\n');print('SEALED_GUARDED_REAL_FRAME_CHUNK '+json.dumps(g),flush=True)
if __name__=='__main__':main()
