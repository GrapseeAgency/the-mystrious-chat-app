#!/usr/bin/env python3
"""Exact source-bound V2.2 single native anatomy shot. Generated only after
actual verified clean author readback and independent stock reopen, then root
must review and explicitly grant the resulting exact guard. No auto-retry.
"""
import argparse,hashlib,json,os,re,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent
ENGINE=BASE.parent/'floral-pair-engine-v2.2-root-bark'
RENDER=BASE.parent/'floral-v22-portable-and-visual-prep'/'render_v22_anatomy_scout.py'
AUTHOR_GUARD_SHA='e2c80b1cddbd5fc0e249167e8a36e55453a08bf6bb3ff4663e07008670c098a2'
RENDER_SHA='e3501f994727132e1e19e86d9f3f7dd65d3c069de58cbe74be8ddedf1a1e6013'
B={'species': 'camellia-japonica', 'taxon': 'Camellia japonica L.', 'axis_count': 2608, 'shoot_count': 3739, 'flower_count': 559, 'root_count': 6, 'clean_name': 'Camellia-Japonica-Winter-Rose-v2.2-Root-Bark.blend', 'clean_bytes': 26874594, 'clean_sha': '1a289969c774acbe5a607cfafda4ee056ffc65c2bd0f3d748a2e6aae05212a2c', 'readback_receipt_sha': 'b0360dd4157321ed4172a10a4e80bcb9e99760bb1cbdbac6ef3b5cee0ac55696', 'reopen_bytes': 15555, 'reopen_sha': '095f059cecab1c50c69546881a0e13a62e0c3d3f9a0db99bd9d7c5d9f1f2eb54', 'reopen_guard_bytes': 1957, 'reopen_guard_sha': 'fb0169958a46c6eb2c592eea0dd6bb90f3f4185979440ee947387e151eb5bf38', 'shot': 'root-contact', 'frame': 365, 'camera_name': 'V22 native living root contact', 'permit': 'ROOT_COORDINATED_FLORAL_V22_CAMELLIA_JAPONICA_ROOT_CONTACT_SCOUT_ONLY'}
WALL=420;RAW=16*1024**2;MAX_OUTPUT_BYTES=120*1024**2;SAMPLES=24
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(ENGINE/'guard_native_author.py')==AUTHOR_GUARD_SHA and sha(RENDER)==RENDER_SHA,'exact reviewed native guard/render source changed')
sys.path.insert(0,str(ENGINE));import guard_native_author as G

def pins(src,reopen):
 G.pins(ENGINE);need(sha(ENGINE/'guard_native_author.py')==AUTHOR_GUARD_SHA and sha(RENDER)==RENDER_SHA,'pinned source changed')
 need(src.is_file() and not src.is_symlink() and src.name==B['clean_name'] and src.stat().st_size==B['clean_bytes'] and sha(src)==B['clean_sha'],'exact clean master mismatch')
 need(reopen.is_file() and not reopen.is_symlink() and reopen.stat().st_size==B['reopen_bytes'] and sha(reopen)==B['reopen_sha'],'exact independent native reopen receipt mismatch')
 gpath=reopen.with_name('guard-receipt.json');need(gpath.is_file() and not gpath.is_symlink() and gpath.stat().st_size==B['reopen_guard_bytes'] and sha(gpath)==B['reopen_guard_sha'],'exact independent native guard receipt mismatch')
 g=json.loads(gpath.read_bytes());rr=json.loads(reopen.read_bytes());proof=g['guard_proof'];w=proof['guard'];wood=rr['native_evaluated_welded_skin'];roots=rr['v22_actual_root_terrain_contact']
 need(g['species']==B['species'] and g['mode']=='reopen' and g['native_binary_sha256']==G.NATIVE_SHA and g['source_pins']==G.PINS and g['output_files']['native-reopen-receipt.json']=={'bytes':B['reopen_bytes'],'sha256':B['reopen_sha']},'native reopen provenance mismatch')
 need(proof['rc']==0 and proof['seconds']<150 and proof['peak_rss_kib']<G.RSS and proof['min_host_kib']>=G.FLOOR and len(w['cpus'])==2 and w['as_bytes']==G.AS and w['file_bytes']==G.FILE and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3,'prior reopen guard out of bounds')
 need(rr['sha256']==B['clean_sha'] and rr['editor_native'] and rr['taxon']==B['taxon'] and rr['axis_count']==B['axis_count'] and rr['native_shoot_count']==B['shoot_count'] and rr['native_flower_count']==B['flower_count'] and wood['connected_components']==1 and wood['boundary_edges']==0 and len(roots)==B['root_count'] and all(x['distal_ring_max_clearance_m']<0 for x in roots.values()) and rr['v22_actual_root_contact_grid_nodes']==129*129 and len(rr['v22_native_bark_evidence'])==2,'actual native V2.2 anatomy/root/soil/bark verification required')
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
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',choices=[B['permit']],required=True);p.add_argument('--species',choices=[B['species']],required=True);p.add_argument('--mode',choices=['scout'],required=True)
 for n in ('input','reopen-receipt','reopen-sha256','output','state'):p.add_argument('--'+n,required=True)
 p.add_argument('--frames',choices=[str(B['frame'])],required=True);p.add_argument('--camera',choices=[B['shot']],required=True)
 a=p.parse_args();q=Path(a.input);r=Path(a.reopen_receipt);out=Path(a.output).absolute();state=Path(a.state).absolute();f=B['frame'];need(a.reopen_sha256==B['reopen_sha'],'exact independent receipt pin required')
 need(not out.exists() and not state.exists() and out.parent.is_dir() and state.parent.is_dir(),'fresh output/state paths required')
 need(out!=state and out not in state.parents and state not in out.parents and BASE not in out.parents and BASE not in state.parents and ENGINE not in out.parents and ENGINE not in state.parents,'nonoverlapping paths')
 need(G.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,'host/disk safety floor');pins(q,r);state.mkdir(mode=0o700)
 cmd=[str(G.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(RENDER),'--','--input',str(q.resolve()),'--sha256',B['clean_sha'],'--output',str(out),'--frames',str(f),'--species',B['species'],'--camera',B['shot'],'--samples',str(SAMPLES)]
 try:proof,n=run(cmd,state)
 finally:pins(q,r)
 rec=out/'complete.json';need(rec.is_file() and n==1,'one requested actual native frame required');j=json.loads(rec.read_bytes());need(j['scene_sha256']==B['clean_sha'] and j['species']==B['taxon'] and j['shot']==B['shot'] and j['source_frame']==f and j['samples']==24 and j['denoiser']=='OPENIMAGEDENOISE' and j['width']==360 and j['height']==640 and j['original_visibility_unchanged'] and j['no_scene_save'] and j['camera']==B['camera_name'],'source/shot/render identity mismatch')
 if B['shot'] in ('root-contact','root-union'):need(j['composition']['root_axes_with_visible_surface_witness']>=3 and len(j['composition']['root_ground_witnesses'])==B['root_count'],'actual native root visual witness failure')
 if B['shot'] in ('root-union','branch-collar'):need(j['composition']['branch_visibility_ray_hits']>=2,'actual native collar visible witness failure')
 need(len(j['outputs'])==1 and j['outputs'][0]['frame']==f and set(x.name for x in out.iterdir())=={'complete.json','frame-%04d.png'%f},'wrong actual native frame output')
 v=j['outputs'][0];qf=out/v['file'];need(qf.name=='frame-%04d.png'%f and qf.is_file() and not qf.is_symlink() and sha(qf)==v['sha256'] and qf.stat().st_size==v['size_bytes'],'actual PNG hash mismatch')
 with qf.open('rb') as handle:h=handle.read(24)
 need(h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>2I',h[16:24])==(360,640) and qf.stat().st_size<=MAX_OUTPUT_BYTES,'actual raster/output cap mismatch')
 g=dict(species=B['species'],mode='scout',shot=B['shot'],source_sha256=B['clean_sha'],reopen_receipt_sha256=B['reopen_sha'],reopen_guard_receipt_sha256=B['reopen_guard_sha'],frame_receipt_sha256=sha(rec),frames=[f],guard_proof=proof,bytes=qf.stat().st_size,native_binary_sha256=G.NATIVE_SHA,samples=SAMPLES,scope='V2.2 one actual native anatomy scout; direct visual review pending, no film/app claim')
 (state/'render-guard-receipt.json').write_text(json.dumps(g,indent=2)+'\n');print('SEALED_GUARDED_REAL_FRAME_CHUNK '+json.dumps(g),flush=True)
if __name__=='__main__':main()
