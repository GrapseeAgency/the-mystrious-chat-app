"""Root-only distinct actual Cam peer-limited crown un-denoised same-camera draft after verified author/reopen.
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
COLD_OUTER=D/'guard_floral_dec28_cam_peer_limited_crown_cold_native.py'
COLD_OUTER_SHA='3dade9b8303de26ef2da56599669d2a6f18362f5d3d601bf4d28232b69e7ae74'
NATIVE_SHA='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
ORIGINAL_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
RENDER=D/'render_floral_dec28_future_undenoised_draft.py'
RENDER_SHA='7ccc351d4f8b168458c5b3c33940294242a72c6814eb47b44755d3071ca4d377'
AP_SHA='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
AP3_SHA='7b98ba93c80d50bd602cb1f95f4baa5aa0b13071e8517b614b88fa86e0fe25ff'
WALL=420;RAW=16*1024**2;OUTPUT_CAP=120*1024**2
PERMIT='ROOT_COORDINATED_FLORAL_DEC28_CAM_PEER_LIMITED_CROWN_UNDENOISED_DRAFT_ONLY'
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
 markers=[json.loads(l[len('NATIVE_AP3_ARTIST_OPTIC_DRAFT_RENDERED '):]) for l in logs if l.startswith('NATIVE_AP3_ARTIST_OPTIC_DRAFT_RENDERED ')];need(len(w)==1 and len(markers)==1,'actual native one-frame artist marker/worker proof absent')
 q=w[0];need(q['cpus']==cpus and q['as_bytes']==g.AS and q['file_bytes']==g.FILE and q['blocked_syscalls']==21 and q['socket_eperm_proofs']==3,'actual optical effective worker resources/no-network proof differs')
 return markers[0],dict(rc=0,seconds=round(time.monotonic()-start,3),peak_rss_kib=peak,min_host_kib=minhost,guard=q)


def main():
 if len(sys.argv)>2 and sys.argv[1]=='--_worker':
  load_guard().worker([int(i)for i in sys.argv[2].split(',')],sys.argv[3:]);return
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',required=True,choices=[PERMIT])
 for n in ('input','author-receipt','author-guard','stock-receipt','stock-guard','output','state'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('input-sha256','author-receipt-sha256','author-guard-sha256','stock-receipt-sha256','stock-guard-sha256'):p.add_argument('--'+n,required=True)
 a=p.parse_args();src=a.input.resolve(strict=True);out=a.output.absolute();state=a.state.absolute()
 need(src.name=='camellia-japonica-AP3-dec28-peer-limited-crown-f115-artist-specimen.blend' and a.input_sha256=='eb994d42c36ebe3d5dc2a3e75e8feb52fdcadef18ff3da165f6afb26f5db24ff' and not a.input.is_symlink() and not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink() and out.parent.resolve()==D and state.parent.resolve()==D and out!=state and src.parent not in out.parents and src.parent not in state.parents,'fresh disjoint single optic scope')
 need((a.input_sha256,a.author_receipt_sha256,a.author_guard_sha256,a.stock_receipt_sha256,a.stock_guard_sha256)==('eb994d42c36ebe3d5dc2a3e75e8feb52fdcadef18ff3da165f6afb26f5db24ff', 'fcbc25872fe908bfbb2526f9ce110bfb46e7be0cdfc8f4fe2e32f1a3e2e707db', '0dcbf78715ca136f13bfa2d40d14aeef4792654431f4945583548dbb918548c6', 'f7a09094966cfbfdc4e53defd000ee220e866b7296b50b2a7e6ea8faca4536f2', '3397fc7341bdb3b65e8122eefe476cd56aee954ec7a352041f5cd851805d5e17'),'exact actual Cam peer-limited crown candidate source and author/reopen receipts')
 need((src,a.author_receipt.resolve(),a.author_guard.resolve(),a.stock_receipt.resolve(),a.stock_guard.resolve())==tuple(D/n for n in ('ap3-dec28-cam-peer-limited-crown-cold-native-author-v1/camellia-japonica-AP3-dec28-peer-limited-crown-f115-artist-specimen.blend', 'ap3-dec28-cam-peer-limited-crown-cold-native-author-v1/artist-specimen-receipt.json', 'ap3-dec28-cam-peer-limited-crown-cold-native-author-v1-state/artist-author-guard.json', 'ap3-dec28-cam-peer-limited-crown-cold-native-reopen-v1/artist-specimen-reopen-receipt.json', 'ap3-dec28-cam-peer-limited-crown-cold-native-reopen-v1-state/artist-reopen-guard.json')),'exact reviewed actual candidate custody files')
 g=load_guard();outer=load_outer()
 def custody():
  base=outer.check();pin(RENDER,RENDER_SHA);pin(src,a.input_sha256);pin(outer.C,AP3_SHA);need(outer.C.name=='ap3-dec28-camellia-peer-limited-crown-candidate-source-contract.json','exact new candidate contract')
  aa=read(a.author_receipt,a.author_receipt_sha256);ag=read(a.author_guard,a.author_guard_sha256);rr=read(a.stock_receipt,a.stock_receipt_sha256);rg=read(a.stock_guard,a.stock_guard_sha256)
  need(outer.same_scope(aa,base) and outer.same_scope(rr,base),'exact previous actual camera/geometry/source scope')
  need(aa['sha256']==ag['native_sha256']==rr['sha256']==rg['native_sha256']==a.input_sha256 and aa['species']==ag['species']==rr['species']==rg['species']=='camellia-japonica','actual cold author/reopen native identity')
  need(aa['source_manifest_sha256']==ag['source_manifest_sha256']==rr['source_manifest_sha256']==rg['source_manifest_sha256']==AP_SHA and aa['artist_source_contract_sha256']==ag['artist_source_contract_sha256']==rr['artist_source_contract_sha256']==rg['artist_source_contract_sha256']==AP3_SHA,'exact source lineage')
  need(ag['scope']=='distinct Dec28 Cam peer-limited crown author; no lifecycle master' and rg['scope']=='distinct Dec28 Cam peer-limited crown independent reopen; no art acceptance' and ag['native_runtime_sha256']==rg['native_runtime_sha256']==NATIVE_SHA,'actual distinct installed-runtime author and independently reopened candidate')
  need(ag['candidate_source_proof_sha256']==rg['candidate_source_proof_sha256']==aa['root_transition_source_proof_sha256']==outer.Q_SHA and ag['native_receipt_sha256']==rg['native_receipt_sha256']==a.author_receipt_sha256 and rg['native_reopen_sha256']==a.stock_receipt_sha256,'actual independently proven source and native receipts')
  prior_resource(ag,'author',g);prior_resource(rg,'reopen',g)
  need(rr['actual_cam_native_dual_root_attributes_exact'] and aa['actual_cam_peer_limited_crown_source_proof_sha256']==rr['actual_cam_peer_limited_crown_source_proof_sha256']==outer.PQ_SHA and outer.actor_scope(aa) and outer.actor_scope(rr) and aa['actual_cam_dual_root_attribute_source_proof_sha256']==rr['actual_cam_dual_root_attribute_source_proof_sha256']==outer.AQ_SHA and aa['actual_cam_changed_native_source_readback']==rr['actual_cam_changed_native_source_readback'],'exact peer-limited crown material attributes and 56 original actor arrays readback')
  need(aa['actual_raw_wood_sha256']==rr['actual_raw_wood_sha256']==outer.RAW and aa['actual_raw_faces_sha256']==rr['actual_raw_faces_sha256']==outer.FACES and rr['actual_source_site_ids']==[q['site']for q in aa['actual_visible_source_actors']] and len(rr['actual_source_site_ids'])==55,'exact original actor and corrected physical stock proof')
  need(rr['actual_pose_max_error_m']<2e-6 and rr['actual_root_grade_packed_readback_max_height_error_m']<=.00005 and rr['actual_root_grade_green_readback_max_error']<=.0005,'actual exact coordinate and grade stock proof')
  need(aa['actual_native_objects']==rr['actual_native_objects'] and aa['actual_f115_artist_portrait_fit']==rr['actual_f115_artist_portrait_fit']==base['actual_f115_artist_portrait_fit'],'same previous absolute lens/camera and actual object counts')
  fit=aa['actual_f115_artist_portrait_fit'];need(fit['location']==[0.861125111579895,-2.699949026107788,0.9590566158294678] and fit['target']==[0.052897002547979355,0.08035542070865631,0.47411972284317017],'fixed original absolute Cam camera')
  return aa
 aa=custody()
 with open('/tmp/anuxeve-native.lock','a')as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(g.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,'same prior optical host/disk floor')
  custody();state.mkdir(mode=0o700)
  cmd=[str(g.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(RENDER),'--','--input',str(src),'--input-sha256',a.input_sha256,'--receipt',str(a.author_receipt),'--receipt-sha256',a.author_receipt_sha256,'--artist-contract',str(outer.C),'--artist-contract-sha256',AP3_SHA,'--output',str(out)]
  try:r,proof=run(g,cmd,state)
  finally:custody()
  rr=out/'artist-draft-optic-receipt.json';png=out/'camellia-japonica-AP3-f115-UNDENOISED-DRAFT.png'
  need(set(q.name for q in out.iterdir())=={rr.name,png.name}and json.loads(rr.read_text())==r,'exact single native artist output')
  need(r['species']=='camellia-japonica' and r['source_frame']==115 and r['native_source_sha256']==a.input_sha256 and r['native_receipt_sha256']==a.author_receipt_sha256 and r['artist_source_contract_sha256']==AP3_SHA and r['source_camera_fit']==aa['actual_f115_artist_portrait_fit'] and r['dimensions']==[384,682] and r['not_full_lifecycle_master'] and r['optical_review_pending'] and r['draft_undenoised'] and r['samples']==24 and not r['identical_denoised_optic_claim'],'actual exact corrected source optic scope and fixed prior absolute camera')
  pin(png,r['pixel_sha256']);need(png.stat().st_size==r['pixel_bytes']and png.stat().st_size<=OUTPUT_CAP,'actual one native PNG')
  with png.open('rb')as f:hdr=f.read(24)
  need(hdr[:8]==b"\x89PNG\r\n\x1a\n"and struct.unpack('>2I',hdr[16:24])==(384,682),'actual native PNG raster')
  record={'species':'camellia-japonica','native_source_sha256':a.input_sha256,'native_author_receipt_sha256':a.author_receipt_sha256,'native_stock_receipt_sha256':a.stock_receipt_sha256,'artist_source_contract_sha256':AP3_SHA,'candidate_source_proof_sha256':outer.Q_SHA,'optic_receipt_sha256':sha(rr),'pixel_sha256':sha(png),'pixel_bytes':png.stat().st_size,'camera_fit':r['source_camera_fit'],'guard_proof':proof,'runtime_sha256':g.NATIVE_SHA,'scope':'distinct actual Cam peer-limited crown un-denoised same-camera 24-sample geometry draft; not identical denoised quality, no full lifecycle or art acceptance'}
  (state/'artist-optical-guard.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n');print('SEALED_DEC28_CAM_PEER_LIMITED_CROWN_UNDENOISED_DRAFT '+json.dumps(record),flush=True)
if __name__=='__main__':main()
