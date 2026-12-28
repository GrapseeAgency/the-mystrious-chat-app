"""Root-only actual corrected Rhodo juvenile distal V2 un-denoised matched draft after verified author/reopen.
Original reviewed H optical supervisor copied, same native worker,
420s, 2CPU, 6GiB AS, 2800MiB RSS, 4608MiB host floor, no retry.
No save, one 384x682 actual current source camera.
"""
import argparse,fcntl,hashlib,importlib.util,json,os,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
ORIGINAL=ROOT/'floral-pair-engine-v2.3-root-ribs/guard_native_author.py'
COLD=D/'floral_dec28_cold_native_supervisor.py'
COLD_SHA='ef2fbe083e137e25ee0ba791cdfc88244c0735a2d64cfac0eaac2f51ff749899'
COLD_OUTER=D/'guard_floral_dec28_rhodo_distal_v2_cold_native.py'
COLD_OUTER_SHA='7a91701962eae9b825cdb2ab7547a69484136fc2da0e4dae08e7e229b2d28dee'
NATIVE_SHA='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
ORIGINAL_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
RENDER=D/'render_floral_dec28_rhodo_distal_v2_undenoised_draft.py'
RENDER_SHA='54534cb2373c228f309cb9571d55c563e7fdba304370344678569f94b2010588'
AP_SHA='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
AP3_SHA='e71033314975acc9e97c33a7a154890f853433d9563a599b9dff63b284e57a22'
WALL=420;RAW=16*1024**2;OUTPUT_CAP=120*1024**2
PERMIT='ROOT_COORDINATED_FLORAL_DEC28_RHODO_DISTAL_V2_UNDENOISED_DRAFT_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact source/stock hash differs '+str(p))
def load_guard():
 pin(ORIGINAL,ORIGINAL_SHA);pin(COLD,COLD_SHA);pin(COLD_OUTER,COLD_OUTER_SHA)
 spec=importlib.util.spec_from_file_location('exact_dec28_cold_native_supervisor',COLD);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
 need(g.NATIVE==Path('/usr/bin/blender')and g.NATIVE_SHA==NATIVE_SHA and g.AS==6*1024**3 and g.FILE==96*1024**2 and g.RSS==2800*1024 and g.FLOOR==4608*1024 and g.WALL=={'author':240,'reopen':150},'same original reviewed native resources, separate installed-runtime identity')
 pin(g.NATIVE,NATIVE_SHA)
 return g
def load_outer():
 pin(COLD_OUTER,COLD_OUTER_SHA)
 spec=importlib.util.spec_from_file_location('actual_dec28_cam_cold_outer',COLD_OUTER);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);return g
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
 markers=[json.loads(l[len('NATIVE_AP3_RHODO_DISTAL_V2_ARTIST_OPTIC_DRAFT_RENDERED '):]) for l in logs if l.startswith('NATIVE_AP3_RHODO_DISTAL_V2_ARTIST_OPTIC_DRAFT_RENDERED ')];need(len(w)==1 and len(markers)==1,'actual native one-frame artist marker/worker proof absent')
 q=w[0];need(q['cpus']==cpus and q['as_bytes']==g.AS and q['file_bytes']==g.FILE and q['blocked_syscalls']==21 and q['socket_eperm_proofs']==3,'actual optical effective worker resources/no-network proof differs')
 return markers[0],dict(rc=0,seconds=round(time.monotonic()-start,3),peak_rss_kib=peak,min_host_kib=minhost,guard=q)


SPECIES='rhododendron-arboreum'
INPUT_SHA='b2e46008224fa07f04d21eb6ade5b2bbcaf427b57941805f2df83aa32103e260'
AUTHOR_RECEIPT_SHA='4559620365e6b65461c83493da4dbc270543068c172ec8892c6e680cc0d546a1'
AUTHOR_GUARD_SHA='24cb995906d9261106f09b2daee0bc9cc24962dcc6fac5544ba0dacd991b6ab9'
STOCK_RECEIPT_SHA='68d888f010dab14fef57aeb71dc4a4e87b01cb669cbcea830235f808b09eddfb'
STOCK_GUARD_SHA='dd667b73e62f18b2142c489c4dea590ad51e374635f54c760375e0f668051be3'
def custody(a,g,outer):
 base=outer.check();pin(RENDER,RENDER_SHA);pin(a.input,INPUT_SHA)
 aa=read(a.author_receipt,AUTHOR_RECEIPT_SHA);ag=read(a.author_guard,AUTHOR_GUARD_SHA)
 rr=read(a.stock_receipt,STOCK_RECEIPT_SHA);rg=read(a.stock_guard,STOCK_GUARD_SHA)
 need(outer.same_scope(aa,base)and outer.same_scope(rr,base),'exact corrected Rhodo source and geometry')
 need(aa['sha256']==ag['native_sha256']==rr['sha256']==rg['native_sha256']==INPUT_SHA and aa['species']==ag['species']==rr['species']==rg['species']==SPECIES,'actual corrected native author/reopen')
 need(aa['source_manifest_sha256']==ag['source_manifest_sha256']==rr['source_manifest_sha256']==rg['source_manifest_sha256']==AP_SHA and aa['artist_source_contract_sha256']==ag['artist_source_contract_sha256']==rr['artist_source_contract_sha256']==rg['artist_source_contract_sha256']==AP3_SHA,'exact source lineage')
 need(ag['scope']=='distinct Dec28 Rhodo distal V2 co-growth compact author; no lifecycle master' and rg['scope']=='distinct Dec28 Rhodo distal V2 co-growth independent reopen; no art acceptance' and ag['native_runtime_sha256']==rg['native_runtime_sha256']==NATIVE_SHA,'new distinct successful installed-runtime candidate')
 need(ag['composed_source_proof_sha256']==rg['composed_source_proof_sha256']==aa['composed_source_proof_sha256']==rr['composed_source_proof_sha256']==outer.Q_SHA and ag['native_receipt_sha256']==rg['native_receipt_sha256']==AUTHOR_RECEIPT_SHA and rg['native_reopen_sha256']==STOCK_RECEIPT_SHA and ag['Cam_installed_runtime_prerequisite']==rg['Cam_installed_runtime_prerequisite'],'exact independent source receipts and runtime provenance')
 prior_resource(ag,'author',g);prior_resource(rg,'reopen',g)
 need(aa['actual_raw_wood_sha256']==rr['actual_raw_wood_sha256']==outer.RAW and aa['actual_raw_faces_sha256']==rr['actual_raw_faces_sha256']==outer.FACES and rr['actual_source_site_ids']==[q['site']for q in aa['actual_visible_source_actors']]and len(rr['actual_source_site_ids'])==54,'exact original site ids and corrected wood stock')
 need(rr['actual_pose_max_error_m']<2e-6 and rr['actual_root_grade_packed_readback_max_height_error_m']<=.00005 and rr['actual_root_grade_green_readback_max_error']<=.0005 and aa['actual_qualified_new_actor_native_source_readback']==rr['actual_qualified_new_actor_native_source_readback'],'exact independent stock')
 fit=aa['actual_f115_artist_portrait_fit']
 need(aa['actual_native_objects']==rr['actual_native_objects']==122 and fit==rr['actual_f115_artist_portrait_fit'] and fit['location']==[1.0699567794799805,-3.410613775253296,1.337092399597168] and fit['target']==[0.01563059166073799,0.21626803278923035,0.7044966220855713] and not rr['native_optical_acceptance'],'same matched original camera, not pre-existing art acceptance')
 return aa
def main():
 if len(sys.argv)>2 and sys.argv[1]=='--_worker':
  load_guard().worker([int(i)for i in sys.argv[2].split(',')],sys.argv[3:]);return
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',required=True,choices=[PERMIT])
 for n in ('input','author-receipt','author-guard','stock-receipt','stock-guard','output','state'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();src=a.input.resolve(strict=True);out=a.output.absolute();state=a.state.absolute()
 need(src.name=='rhododendron-arboreum-AP3-dec28-distal-v2-f115-artist-specimen.blend' and not a.input.is_symlink() and not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink() and out.parent.resolve()==D and state.parent.resolve()==D and out!=state and src.parent not in out.parents and src.parent not in state.parents,'fresh disjoint single draft scope')
 g=load_guard();outer=load_outer();aa=custody(a,g,outer)
 with open('/tmp/anuxeve-native.lock','a')as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(g.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,'same prior optical host/disk floor')
  custody(a,g,outer);state.mkdir(mode=0o700)
  cmd=[str(g.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(RENDER),'--','--input',str(src),'--input-sha256',INPUT_SHA,'--receipt',str(a.author_receipt),'--receipt-sha256',AUTHOR_RECEIPT_SHA,'--artist-contract',str(outer.C),'--artist-contract-sha256',AP3_SHA,'--output',str(out)]
  try:r,proof=run(g,cmd,state)
  finally:custody(a,g,outer)
  rr=out/'artist-draft-optic-receipt.json';png=out/(SPECIES+'-AP3-f115-DISTAL-V2-UNDENOISED-DRAFT.png')
  need(set(q.name for q in out.iterdir())=={rr.name,png.name}and json.loads(rr.read_text())==r,'exact one native draft artist output')
  need(r['species']==SPECIES and r['source_frame']==115 and r['native_source_sha256']==INPUT_SHA and r['native_receipt_sha256']==AUTHOR_RECEIPT_SHA and r['artist_source_contract_sha256']==AP3_SHA and r['source_camera_fit']==aa['actual_f115_artist_portrait_fit'] and r['dimensions']==[384,682] and r['not_full_lifecycle_master'] and r['optical_review_pending'] and r['draft_undenoised'] and r['samples']==24 and not r['identical_denoised_optic_claim'],'exact genuine matched camera un-denoised draft')
  pin(png,r['pixel_sha256']);need(png.stat().st_size==r['pixel_bytes']and png.stat().st_size<=OUTPUT_CAP,'one actual native PNG')
  with png.open('rb')as f:hdr=f.read(24)
  need(hdr[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack('>2I',hdr[16:24])==(384,682),'actual native PNG raster')
  record={'species':SPECIES,'native_source_sha256':INPUT_SHA,'native_author_receipt_sha256':AUTHOR_RECEIPT_SHA,'native_stock_receipt_sha256':STOCK_RECEIPT_SHA,'artist_source_contract_sha256':AP3_SHA,'candidate_source_proof_sha256':outer.Q_SHA,'optic_receipt_sha256':sha(rr),'pixel_sha256':sha(png),'pixel_bytes':png.stat().st_size,'camera_fit':r['source_camera_fit'],'guard_proof':proof,'runtime_sha256':g.NATIVE_SHA,'scope':'actual juvenile Rhodo distal V2 same-camera 24-sample un-denoised native geometry draft; not historic optical equivalence, no full lifecycle or art acceptance'}
  (state/'artist-optical-guard.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n');print('SEALED_DEC28_RHODO_DISTAL_V2_UNDENOISED_DRAFT '+json.dumps(record),flush=True)
if __name__=='__main__':main()
