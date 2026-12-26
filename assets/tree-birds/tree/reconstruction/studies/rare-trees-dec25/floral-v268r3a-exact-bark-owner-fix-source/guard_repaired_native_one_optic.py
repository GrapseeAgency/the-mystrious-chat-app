"""Root-coordinated single actual native V268R3 optical scope only.
Exact actual author/reopen custody and ordinary cold rebuild required.
Same earlier native optical process limits: 420s, 2 CPUs, 6GiB AS,
2800MiB peak RSS, original native worker network denial, no retry.
Separate current-fit young/close and exact retained mature seasonal shots.
"""
import argparse,fcntl,hashlib,importlib.util,json,os,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
ORIGINAL=ROOT/'floral-pair-engine-v2.3-root-ribs/guard_native_author.py'
ORIGINAL_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
MANIFEST=D/'prepared-source-hashes.json'
MANIFEST_SHA='bb028c868f6f17fb2270277c25543248bfb1b5e8ce7d2760deafb838d7f8f1b2'
REPAIR=D/'actual-r3a-native-bark-owner-diagnosis-source-proof.json';REPAIR_SHA='effa880be036e1fd597db15aa271be5c3882a71916e2039c09c235a5538a6a2f'
COLD=D/'actual-cold-r3a-fifth-stage-source-receipt.json';COLD_SHA='b96a275d1152a15ac8e2b655b1c3c30d5aa3d27c8d355d43611938f6186509d7'
PREV_COLD=ROOT/'floral-v268r3-native-optical-cold-source/actual-cold-r3-source-rebuild-receipt.json';PREV_COLD_SHA='8da3c73f5824bdde857a9b43bcf1a5761c56443d4253cddfaf2daab476987b94'
RENDER=ROOT/'floral-v268r3-native-optical-cold-source/render_v268r3_native_one_optic.py';RENDER_SHA='955492f8647c9e106acfc3095220ddc2aa8e905578e724b2ec6f57761f57669f'
NAME={'rhododendron-arboreum':'Rhododendron-Arboreum-Grounded-Young-V268R3a.blend','camellia-japonica':'Camellia-Japonica-Grounded-Young-V268R3a.blend'}
MOUNT={'rhododendron-arboreum':'0485f4b5ca6e6149a4b83ac364ee2a5380c2e24b29cc5fbca1c646e0ff4eaead','camellia-japonica':'7606032d66d7eebe94cc946e1085b52169fddade99799256a66cce8c961c328c'}
PEAK={'rhododendron-arboreum':407,'camellia-japonica':390}
ADULT_FOLLOW=('adult-whole-post-bloom','adult-whole-winter','adult-whole-return')
F={'seed-whole':(1,),'juvenile-whole':(85,180),'young-whole':(115,),'young-root':(115,),'young-fork':(115,),'adult-whole-post-bloom':(533,),'adult-whole-winter':(648,),'adult-whole-return':(720,),'fruit-macro':(533,),'bud-macro':(648,)}
PEAK_SHOTS=('adult-whole-bloom','flower-macro','flower-detail')
PERMIT='ROOT_GRANTED_FLORAL_V268R3A_ACTUAL_ONE_OPTICAL_SHOT_ONLY'
WALL=420;RAW=16*1024**2;OUTPUT_CAP=120*1024**2

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def pin(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact source/stock hash differs: '+str(p))
def load_guard():
 pin(ORIGINAL,ORIGINAL_SHA)
 spec=importlib.util.spec_from_file_location('original_verified_native_guard',ORIGINAL);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
 need(g.AS==6*1024**3 and g.FILE==96*1024**2 and g.RSS==2800*1024 and g.FLOOR==4608*1024,'same original reviewed native resources required')
 return g
def read(p,h):
 pin(p,h);need(p.stat().st_size<=1024*1024,'bounded readable receipt only');return json.loads(p.read_text())
def actual_guard(r,mode,src_sha,rr_sha,pins,species,g):
 need(r['species']==species and r['mode']==mode and r['native_sha256']==src_sha and r['actual_native_receipt_sha256']==rr_sha and r['runtime_sha256']==g.NATIVE_SHA and r['prepared_source_sha256']==pins and r['source_mount_audit_sha256']==MOUNT[species] and r['actual_bark_owner_fix_source_proof_sha256']==REPAIR_SHA,'actual native guard receipt source custody differs')
 p=r['guard_proof'];q=p['guard'];need(p['rc']==0 and 0<p['seconds']<g.WALL[mode] and p['peak_rss_kib']<g.RSS and p['min_host_kib']>=g.FLOOR and len(set(q['cpus']))==2 and q['as_bytes']==g.AS and q['file_bytes']==g.FILE and q['blocked_syscalls']==21 and q['socket_eperm_proofs']==3,'actual guard effective resource or no-network proof differs')

def run(g,cmd,state):
 # Same earlier optical supervisor envelope; worker exact old V2.3 guard.
 cpus=sorted(os.sched_getaffinity(0))[:2];need(len(cpus)==2,'two coordinated CPUs unavailable')
 env=dict(PATH='/usr/bin:/bin',LANG='C.UTF-8',LC_ALL='C.UTF-8',TZ='UTC',PYTHONNOUSERSITE='1',PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='1',MALLOC_ARENA_MAX='2')
 for key,name in dict(HOME='home',TMPDIR='tmp',XDG_CACHE_HOME='cache',XDG_CONFIG_HOME='config',XDG_DATA_HOME='data',BLENDER_USER_CONFIG='blender-config',BLENDER_USER_SCRIPTS='blender-scripts').items():
  q=state/name;q.mkdir(mode=0o700);env[key]=str(q)
 launch=[str(Path(sys.executable).resolve()),'-I','-B',str(Path(__file__).resolve()),'--_worker',','.join(map(str,cpus))]+cmd
 buf=bytearray();start=time.monotonic();minhost=g.host();peak=0;failure=None
 p=subprocess.Popen(launch,env=env,cwd=state,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,close_fds=True,start_new_session=True)
 with selectors.DefaultSelector() as sel:
  sel.register(p.stdout,selectors.EVENT_READ);os.set_blocking(p.stdout.fileno(),False);eof=False
  try:
   while not eof or p.poll() is None:
    peak=max(peak,g.rss_kb(p.pid));minhost=min(minhost,g.host())
    need(peak<g.RSS,'conservative native optical RSS cap crossed; no retry')
    need(minhost>=g.FLOOR,'native host memory floor crossed; no retry')
    need(time.monotonic()-start<WALL,'native optical wall cap crossed; no retry')
    for key,_ in sel.select(.08):
     try:b=os.read(key.fd,32768)
     except BlockingIOError:continue
     if b:buf.extend(b);need(len(buf)<=RAW,'bounded native optical log cap')
     else:sel.unregister(key.fileobj);eof=True
    if eof and p.poll() is None:time.sleep(.08)
  except BaseException as e:
   failure=e;g.stop(p)
  finally:
   (state/'native-render-private.log').write_bytes(bytes(buf) if len(buf)<=131072 else bytes(buf[:65536])+b'\n[bounded middle omitted]\n'+bytes(buf[-65536:]))
 if failure:raise failure
 need(p.returncode==0,'actual native optical scope failed; original bounded log preserved; no retry')
 logs=buf.decode('utf-8','replace').splitlines()
 w=[json.loads(l[len('GUARD_NATIVE_AUTHOR '):]) for l in logs if l.startswith('GUARD_NATIVE_AUTHOR ')]
 markers=[l for l in logs if l=='SEALED_NATIVE_FRAMES 1'];need(len(w)==1 and len(markers)==1,'actual native single-frame marker/worker proof absent')
 q=w[0];need(q['cpus']==cpus and q['as_bytes']==g.AS and q['file_bytes']==g.FILE and q['blocked_syscalls']==21 and q['socket_eperm_proofs']==3,'actual optical effective worker resources/no-network proof differs')
 return dict(rc=0,seconds=round(time.monotonic()-start,3),peak_rss_kib=peak,min_host_kib=minhost,guard=q)

def main():
 if len(sys.argv)>2 and sys.argv[1]=='--_worker':
  load_guard().worker([int(i) for i in sys.argv[2].split(',')],sys.argv[3:]);return
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--permit',choices=[PERMIT],required=True);p.add_argument('--species',choices=sorted(NAME),required=True);p.add_argument('--shot',choices=sorted(tuple(F)+PEAK_SHOTS),required=True);p.add_argument('--frame',type=int,required=True)
 for n in ('input','author-receipt','author-guard','stock-receipt','stock-guard','output','state'):
  p.add_argument('--'+n,type=Path,required=True)
 for n in ('sha256','author-receipt-sha256','author-guard-sha256','stock-sha256','stock-guard-sha256'):
  p.add_argument('--'+n,required=True)
 p.add_argument('--adult-camera-receipt',type=Path);p.add_argument('--adult-camera-sha256')
 p.add_argument('--adult-camera-guard',type=Path);p.add_argument('--adult-camera-guard-sha256')
 a=p.parse_args();species=a.species;shot=a.shot;f=a.frame;src=a.input.resolve(strict=True);o=a.output.absolute();state=a.state.absolute()
 allowed=(PEAK[species],) if shot in PEAK_SHOTS else F[shot];need(f in allowed,'exact chronological one optical shot only')
 need(src.name==NAME[species] and not o.exists() and not state.exists() and not o.is_symlink() and not state.is_symlink() and o.parent.is_dir() and state.parent.is_dir() and o!=state and o not in state.parents and state not in o.parents and src not in (o,state),'fresh local one output/state scope only')
 g=load_guard();need(g.NATIVE.is_file() and sha(g.NATIVE)==g.NATIVE_SHA,'exact original native runtime SHA required')
 pin(MANIFEST,MANIFEST_SHA);pins=json.loads(MANIFEST.read_text())['prepared_source_sha256']
 pin(COLD,COLD_SHA);pin(PREV_COLD,PREV_COLD_SHA);pin(REPAIR,REPAIR_SHA);cold=json.loads(COLD.read_text());fix=json.loads(REPAIR.read_text())
 need(cold['actual_final_stage_source_sha256']==pins and cold['old_native_or_old_prepared_stage_inputs_used'] is False and cold['actual_prior_cold_rebuild_sha256']==PREV_COLD_SHA and fix['new_prepared_source_sha256']==pins,'actual fifth cold source owner-repair proof absent')
 def custody():
  pin(ORIGINAL,ORIGINAL_SHA);pin(MANIFEST,MANIFEST_SHA);pin(COLD,COLD_SHA);pin(PREV_COLD,PREV_COLD_SHA);pin(REPAIR,REPAIR_SHA);pin(RENDER,RENDER_SHA);pin(src,a.sha256)
  aa=read(a.author_receipt,a.author_receipt_sha256);ag=read(a.author_guard,a.author_guard_sha256)
  rr=read(a.stock_receipt,a.stock_sha256);rg=read(a.stock_guard,a.stock_guard_sha256)
  need(aa['sha256']==a.sha256 and aa['source_sha256']==pins and aa['size_bytes']==src.stat().st_size,'fresh native author receipt binding differs')
  actual_guard(ag,'author',a.sha256,a.author_receipt_sha256,pins,species,g)
  actual_guard(rg,'reopen',a.sha256,a.stock_sha256,pins,species,g)
  need(rr['species']==species and rr['sha256']==a.sha256 and rr['source_sha256']==pins and len(rr['actual_welded_new_branch_ids'])==3 and len(rr['actual_fixed_recovery_leaf_sites'])==24 and len(rr['actual_native_calyx_and_corolla_donors'])==8 and all(v['max_native_raw_root_terminal_gap_m']<0 for v in rr['actual_root_terminal_ring_native_grade_rays_f115']) and rr['actual_raw_native_shape_scope']['115']['max_actual_raw_native_source_vertex_error_m']<3e-6,'actual independent native geometry/owners/reproductive stock scope missing')
  if shot in ADULT_FOLLOW:
   need(a.adult_camera_receipt and a.adult_camera_guard and a.adult_camera_sha256 and a.adult_camera_guard_sha256,'actual fixed adult peak optical evidence required before later seasonal shot')
   cc=read(a.adult_camera_receipt,a.adult_camera_sha256);cg=read(a.adult_camera_guard,a.adult_camera_guard_sha256)
   need(cc['scene_sha256']==a.sha256 and cc['stock_sha256']==a.stock_sha256 and cc['shot']=='adult-whole-bloom' and cc['source_frame']==PEAK[species] and cg['scene_sha256']==a.sha256 and cg['stock_sha256']==a.stock_sha256 and cg['complete_receipt_sha256']==a.adult_camera_sha256 and cg['camera_signature']==cc['camera_signature'],'actual prior same-source fixed mature camera differs')
   v=cc['outputs'][0];pin(a.adult_camera_receipt.parent/v['file'],v['sha256'])
  else:need(not any((a.adult_camera_receipt,a.adult_camera_guard,a.adult_camera_sha256,a.adult_camera_guard_sha256)),'adult-camera binding only for follow-through shots')
 custody()
 with open('/tmp/anuxeve-native.lock','a') as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(g.host()>=6*1024**2 and shutil.disk_usage(o.parent).free>=500*1024**2,'same prior optical host/disk safety floor')
  state.mkdir(mode=0o700)
  cmd=[str(g.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(RENDER),'--','--input',str(src),'--sha256',a.sha256,'--stock-receipt',str(a.stock_receipt.resolve()),'--stock-sha256',a.stock_sha256,'--species',species,'--shot',shot,'--frame',str(f),'--output',str(o)]
  if shot in ADULT_FOLLOW:cmd+=['--adult-camera-receipt',str(a.adult_camera_receipt.resolve()),'--adult-camera-sha256',a.adult_camera_sha256]
  try:proof=run(g,cmd,state)
  finally:custody()
  rp=o/'complete.json';q=json.loads(rp.read_text());v=q['outputs'][0];png=o/f'frame-{f:04d}.png'
  need(set(x.name for x in o.iterdir())=={rp.name,png.name} and len(q['outputs'])==1 and v['file']==png.name and v['frame']==f,'exact one actual local optical frame output only')
  need(q['scene_sha256']==a.sha256 and q['stock_sha256']==a.stock_sha256 and q['species']==species and q['shot']==shot and q['source_frame']==f and q['samples']==24 and q['denoiser']=='OPENIMAGEDENOISE' and (q['width'],q['height'])==(360,640) and q['original_visibility_unchanged'] and q['no_scene_save'],'actual exact native optical scope mismatch')
  pr=q['actual_projection'];need(pr['actual_fit_point_count']>20 and all(.012<=x<=.988 for k in ('projected_x_range','projected_y_range') for x in pr[k]),'actual optical source coverage hold')
  pin(png,v['sha256']);need(png.stat().st_size==v['size_bytes'] and png.stat().st_size<=OUTPUT_CAP,'actual local native PNG size/hash mismatch')
  with png.open('rb') as h:hdr=h.read(24)
  need(hdr[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>2I',hdr[16:24])==(360,640),'actual native PNG raster differs')
  record=dict(scope='Actual local single native botanical optical study; art and full-film/app acceptance pending',scene_sha256=a.sha256,stock_sha256=a.stock_sha256,species=species,shot=shot,frame=f,camera_signature=q['camera_signature'],complete_receipt_sha256=sha(rp),png_sha256=sha(png),bytes=png.stat().st_size,guard_proof=proof,runtime_sha256=g.NATIVE_SHA,local_only=True,remote_readback_verified=False,actual_render_source_sha256=RENDER_SHA)
  (state/'V268R3a-native-optical-guard-receipt.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
  print('SEALED_V268R3A_ACTUAL_NATIVE_OPTIC '+json.dumps(record),flush=True)
if __name__=='__main__':main()
