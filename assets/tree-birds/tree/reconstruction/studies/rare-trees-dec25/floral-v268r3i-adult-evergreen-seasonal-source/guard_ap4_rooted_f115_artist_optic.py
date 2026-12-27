"""Root-only AP4 actual f115 artist optic after exact author and reopen.
Original reviewed H optical supervisor copied, same native worker,
420s, 2CPU, 6GiB AS, 2800MiB RSS, 4608MiB host floor, no retry.
No save, one 384x682 actual current source camera.
"""
import argparse,fcntl,hashlib,importlib.util,json,os,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
ORIGINAL=ROOT/'floral-pair-engine-v2.3-root-ribs/guard_native_author.py'
ORIGINAL_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
RENDER=D/'render_ap4_rooted_f115_artist_specimen.py'
RENDER_SHA='0245742b90c6383f961415ff29c9659e06cfc37bf57625ca29a3dee08a9574a1'
AP_SHA='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
AP4_SHA='90f1864cf002619316d1296a2ed4a0ac4ee2edd26b5f8f9fce1b8dfabd7c9ced'
WALL=420;RAW=16*1024**2;OUTPUT_CAP=120*1024**2
PERMIT='ROOT_GRANTED_FLORAL_AP4_F115_ARTIST_ONE_OPTIC_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact source/stock hash differs '+str(p))
def load_guard():
 pin(ORIGINAL,ORIGINAL_SHA);spec=importlib.util.spec_from_file_location('original_verified_native_guard',ORIGINAL);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
 need(g.AS==6*1024**3 and g.FILE==96*1024**2 and g.RSS==2800*1024 and g.FLOOR==4608*1024,'same reviewed native resources required')
 return g
def read(p,h):
 pin(p,h);need(p.stat().st_size<=1024*1024,'bounded receipt only');return json.loads(p.read_text())
def prior_resource(r,mode,g):
 p=r['guard_proof'];q=p['guard']
 need(p['rc']==0 and 0<p['seconds']<g.WALL[mode] and p['peak_rss_kib']<g.RSS and p['min_host_kib']>=g.FLOOR and len(set(q['cpus']))==2 and q['as_bytes']==g.AS and q['file_bytes']==g.FILE and q['blocked_syscalls']==21 and q['socket_eperm_proofs']==3,'actual prior native resource proof differs')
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
 markers=[json.loads(l[len('NATIVE_AP4_ARTIST_OPTIC_RENDERED '):]) for l in logs if l.startswith('NATIVE_AP4_ARTIST_OPTIC_RENDERED ')];need(len(w)==1 and len(markers)==1,'actual native one-frame artist marker/worker proof absent')
 q=w[0];need(q['cpus']==cpus and q['as_bytes']==g.AS and q['file_bytes']==g.FILE and q['blocked_syscalls']==21 and q['socket_eperm_proofs']==3,'actual optical effective worker resources/no-network proof differs')
 return markers[0],dict(rc=0,seconds=round(time.monotonic()-start,3),peak_rss_kib=peak,min_host_kib=minhost,guard=q)


def main():
 if len(sys.argv)>2 and sys.argv[1]=='--_worker':
  load_guard().worker([int(i)for i in sys.argv[2].split(',')],sys.argv[3:]);return
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',required=True,choices=[PERMIT]);p.add_argument('--species',required=True,choices=('camellia-japonica',))
 for n in ('manifest','artist-contract','input','author-receipt','author-guard','stock-receipt','stock-guard','output','state'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('input-sha256','author-receipt-sha256','author-guard-sha256','stock-receipt-sha256','stock-guard-sha256'):p.add_argument('--'+n,required=True)
 a=p.parse_args();src=a.input.resolve(strict=True);out=a.output.absolute();state=a.state.absolute()
 need(src.name==a.species+'-AP4-rooted-f115-artist-specimen.blend' and not out.exists()and not state.exists()and out.parent.is_dir()and state.parent.is_dir()and out!=state and out not in state.parents and state not in out.parents and src.parent not in out.parents and src.parent not in state.parents,'fresh disjoint single optic scope')
 g=load_guard();need(g.NATIVE.is_file()and sha(g.NATIVE)==g.NATIVE_SHA,'exact reviewed native runtime')
 def custody():
  pin(a.manifest,AP_SHA);pin(a.artist_contract,AP4_SHA);pin(RENDER,RENDER_SHA);pin(src,a.input_sha256)
  m=json.loads(a.manifest.read_text());c=json.loads(a.artist_contract.read_text());need(c['AP_engine_manifest_sha256']==AP_SHA,'exact unchanged AP engine')
  for n,h in c['compact_source_sha256'].items():pin(D/n,h)
  aa=read(a.author_receipt,a.author_receipt_sha256);ag=read(a.author_guard,a.author_guard_sha256);rr=read(a.stock_receipt,a.stock_receipt_sha256);rg=read(a.stock_guard,a.stock_guard_sha256)
  need(aa['sha256']==ag['native_sha256']==rr['sha256']==rg['native_sha256']==a.input_sha256 and aa['species']==ag['species']==rr['species']==rg['species']==a.species,'actual author/reopen native identity')
  need(aa['source_manifest_sha256']==ag['source_manifest_sha256']==rr['source_manifest_sha256']==rg['source_manifest_sha256']==AP_SHA and aa['artist_source_contract_sha256']==ag['artist_source_contract_sha256']==rr['artist_source_contract_sha256']==rg['artist_source_contract_sha256']==AP4_SHA,'exact artist source lineage')
  need(aa['source_sha256']==m['prepared_source_sha256']and ag['native_receipt_sha256']==rg['native_receipt_sha256']==a.author_receipt_sha256 and rg['native_reopen_sha256']==a.stock_receipt_sha256,'exact author and independent reopen receipts')
  prior_resource(ag,'author',g);prior_resource(rg,'reopen',g)
  need(aa['source_frame']==rr['source_frame']==115 and aa['not_whole_tree_master']and rr['not_whole_tree_master']and aa['not_animated_lifecycle']and rr['not_animated_lifecycle'],'actual separate rooted artist scope')
  need(aa['original_raw_wood_sha256']==rr['original_raw_wood_sha256']==c['original_raw_wood_sha256'] and aa['inset_topology']==rr['inset_topology']==c['inset_topology'] and aa['inset_collars']==rr['inset_collars']==c['inset_collars'] and aa['actual_raw_wood_sha256']==c['inset_raw_wood_sha256'],'exact seven patch identities');need(aa['actual_raw_wood_sha256']==rr['actual_raw_wood_sha256']and aa['actual_raw_faces_sha256']==rr['actual_raw_faces_sha256']and rr['actual_source_site_ids']==[q['site']for q in aa['actual_visible_source_actors']]and len(rr['actual_source_site_ids'])==(54 if a.species.startswith('rho')else 55),'native exact raw and actor stock proof')
  need(rr['actual_pose_max_error_m']<2e-6 and rr['actual_root_grade_packed_readback_max_height_error_m']<=.00005 and rr['actual_root_grade_green_readback_max_error']<=.0005,'actual native coordinate/packed grade stock proof')
  need(aa['actual_f115_artist_portrait_fit']==rr['actual_f115_artist_portrait_fit']and aa['actual_native_objects']==rr['actual_native_objects'],'actual verified source camera and object count')
  return aa
 aa=custody()
 with open('/tmp/anuxeve-native.lock','a')as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(g.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,'same prior optical host/disk floor')
  state.mkdir(mode=0o700)
  cmd=[str(g.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(RENDER),'--','--input',str(src),'--input-sha256',a.input_sha256,'--receipt',str(a.author_receipt),'--receipt-sha256',a.author_receipt_sha256,'--artist-contract',str(a.artist_contract),'--artist-contract-sha256',AP4_SHA,'--output',str(out)]
  try:r,proof=run(g,cmd,state)
  finally:custody()
  rr=out/'artist-optic-receipt.json';png=out/(a.species+'-AP4-rooted-f115-artist.png')
  need(set(q.name for q in out.iterdir())=={rr.name,png.name}and json.loads(rr.read_text())==r,'exact single native artist output')
  need(r['species']==a.species and r['source_frame']==115 and r['native_source_sha256']==a.input_sha256 and r['native_receipt_sha256']==a.author_receipt_sha256 and r['artist_source_contract_sha256']==AP4_SHA and r['source_camera_fit']==aa['actual_f115_artist_portrait_fit']and r['dimensions']==[384,682]and r['not_full_lifecycle_master']and r['optical_review_pending'],'actual source optic scope and camera')
  pin(png,r['pixel_sha256']);need(png.stat().st_size==r['pixel_bytes']and png.stat().st_size<=OUTPUT_CAP,'actual one native PNG')
  with png.open('rb')as f:hdr=f.read(24)
  need(hdr[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>2I',hdr[16:24])==(384,682),'actual native PNG raster')
  record={'species':a.species,'native_source_sha256':a.input_sha256,'native_author_receipt_sha256':a.author_receipt_sha256,'native_stock_receipt_sha256':a.stock_receipt_sha256,'artist_source_contract_sha256':AP4_SHA,'optic_receipt_sha256':sha(rr),'pixel_sha256':sha(png),'pixel_bytes':png.stat().st_size,'camera_fit':r['source_camera_fit'],'guard_proof':proof,'runtime_sha256':g.NATIVE_SHA,'scope':'actual root-coordinated AP4 f115 native optical still; no art/full lifecycle acceptance'}
  (state/'artist-optical-guard.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
  print('SEALED_AP4_ARTIST_NATIVE_OPTIC '+json.dumps(record),flush=True)
if __name__=='__main__':main()
