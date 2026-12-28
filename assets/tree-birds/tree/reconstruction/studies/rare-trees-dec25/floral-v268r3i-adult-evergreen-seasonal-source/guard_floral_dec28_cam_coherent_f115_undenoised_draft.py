"""Exact actual independently reopened coherent Cam f115 same-camera
one-frame undenoised geometry scout. Root permit only, original native
optical caps and runtime, no source save or final art/lifecycle claim."""
import argparse,fcntl,hashlib,importlib.util,json,os,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
ORIGINAL=ROOT/'floral-pair-engine-v2.3-root-ribs/guard_native_author.py'
COLD=D/'floral_dec28_cold_native_supervisor.py';COLD_SHA='ef2fbe083e137e25ee0ba791cdfc88244c0735a2d64cfac0eaac2f51ff749899'
COLD_OUTER=D/'guard_floral_dec28_cam_coherent_f115_world_cold_native.py';COLD_OUTER_SHA='2d9e60467cf124121e771e6114f502d28b4f4a024ad87ac493650423fbbcfef1'
NATIVE_SHA='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4';ORIGINAL_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
RENDER=D/'render_floral_dec28_cam_coherent_f115_undenoised_draft.py';RENDER_SHA='727ac4d4f10884bdea17627e88ff3f6659c2aed3e423cf494cfee159d7b59b8e'
C_SHA='6ba9f07dea580deb159f0d898794fbabfc7cd4e2060b0a84691880d82bdd060b'
N_SHA='14f70c8b9ddd9200383131e7499654257531f821042460fb6c22f20d4306a4f5'
A_SHA='eef9b6202f391136c210ad16c30833b0fb1c08dd83de1bbbee0b78ac55e6eb50'
AG_SHA='5a3138e2bba5427649eef2887699c1149b74f235c19bfd66a81ac8cd7fa59c36'
R_SHA='bbda5af67e6da94b222ceae82581db2bd8e748795f7636a36464d1b98169e0ec'
RG_SHA='c0a3d37f04e6472bab01289150f6f9ad4046007a5494174688c49ade9aa8a38e'
I=D/'ap3-dec28-cam-coherent-f115-author-v1/camellia-japonica-AP3-dec28-coherent-f115-artist-specimen.blend'
A=D/'ap3-dec28-cam-coherent-f115-author-v1/artist-specimen-receipt.json'
AG=D/'ap3-dec28-cam-coherent-f115-author-v1-state/artist-author-guard.json'
R=D/'ap3-dec28-cam-coherent-f115-reopen-v1/artist-specimen-reopen-receipt.json'
RG=D/'ap3-dec28-cam-coherent-f115-reopen-v1-state/artist-reopen-guard.json'
WALL=420;RAW=16*1024**2;OUTPUT_CAP=120*1024**2
PERMIT='ROOT_COORDINATED_FLORAL_DEC28_CAM_COHERENT_F115_UNDENOISED_DRAFT_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact actual source/runtime mismatch '+str(p))
def module(n,p):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def load_guard():
 for p,h in ((ORIGINAL,ORIGINAL_SHA),(COLD,COLD_SHA),(COLD_OUTER,COLD_OUTER_SHA),(RENDER,RENDER_SHA)):pin(p,h)
 g=module('exact_coherent_optic_supervisor',COLD)
 need(g.NATIVE==Path('/usr/bin/blender')and g.NATIVE_SHA==NATIVE_SHA and g.AS==6*1024**3 and g.FILE==96*1024**2 and g.RSS==2800*1024 and g.FLOOR==4608*1024 and g.WALL=={'author':240,'reopen':150},'unchanged prior optical envelope')
 pin(g.NATIVE,NATIVE_SHA);return g
def custody():
 g=load_guard();outer=module('actual_coherent_cold_outer',COLD_OUTER);c,_,prior,q=outer.check();pin(outer.C,C_SHA)
 for p,h in ((I,N_SHA),(A,A_SHA),(AG,AG_SHA),(R,R_SHA),(RG,RG_SHA)):pin(p,h)
 aa,ag,rr,rg=[json.loads(x.read_text())for x in(A,AG,R,RG)]
 need(outer.scope(aa,c,q)and outer.scope(rr,c,q)and aa['sha256']==rr['sha256']==ag['native_sha256']==rg['native_sha256']==N_SHA and aa['source_contract_sha256']==rr['source_contract_sha256']==ag['source_contract_sha256']==rg['source_contract_sha256']==C_SHA,'actual distinct exact source/stock lineage')
 need(ag['native_receipt_sha256']==rg['native_receipt_sha256']==A_SHA and rg['native_reopen_sha256']==R_SHA and ag['scope']=='distinct coherent Cam f115 author; no lifecycle or art acceptance'and rg['scope']=='distinct coherent Cam f115 independent stock; no art acceptance'and outer.resource(ag,g,'author')and outer.resource(rg,g,'reopen'),'actual exact native/guard receipts')
 need(aa['actual_unchanged_fields_sha256']==rr['actual_unchanged_fields_sha256']and aa['actual_unchanged_scene']==rr['actual_unchanged_scene']and aa['actual_periderm']==rr['actual_periderm']and len(aa['actual_actor_rows'])==len(rr['actual_actor_rows'])==57,'exact material/all actor/unchanged camera and floor stock')
 need(sum(x['changed']for x in aa['actual_actor_rows'])==20 and all(x['actual_new_world_error_m']<=1e-6 for x in aa['actual_actor_rows']) and all(x['actual_world_error_m']<=1e-6 for x in rr['actual_actor_rows']),'actual corrected actor world readback')
 cam=aa['actual_unchanged_scene']['camera'];need(cam['lens']==43 and cam['sensor_height']==24 and cam['resolution']==[384,682]and cam['samples']==24 and cam['device']=='CPU','same absolute prior optical camera')
 need([cam['matrix'][i]for i in(3,7,11)]==[0.861125111579895,-2.699949026107788,0.9590566158294678],'no camera refit')
 return g,outer,c,aa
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
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',required=True,choices=[PERMIT]);p.add_argument('--output',type=Path,required=True);p.add_argument('--state',type=Path,required=True)
 a=p.parse_args();out=a.output.absolute();state=a.state.absolute()
 need(out.parent.resolve()==D and state.parent.resolve()==D and out!=state and not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink(),'fresh disjoint exact one optic output/state')
 g,outer,c,aa=custody()
 with open('/tmp/anuxeve-native.lock','a')as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(g.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,'same old host/disk preflight floor');custody();state.mkdir(mode=0o700)
  cmd=[str(g.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(RENDER),'--','--input',str(I),'--input-sha256',N_SHA,'--receipt',str(A),'--receipt-sha256',A_SHA,'--artist-contract',str(outer.C),'--artist-contract-sha256',C_SHA,'--output',str(out)]
  try:r,proof=run(g,cmd,state)
  finally:custody()
  rr=out/'artist-draft-optic-receipt.json';png=out/'camellia-japonica-AP3-f115-UNDENOISED-DRAFT.png'
  need(set(x.name for x in out.iterdir())=={rr.name,png.name}and json.loads(rr.read_text())==r,'single exact native optic output')
  need(r['species']=='camellia-japonica'and r['source_frame']==115 and r['native_source_sha256']==N_SHA and r['native_receipt_sha256']==A_SHA and r['artist_source_contract_sha256']==C_SHA and r['source_proof_sha256']==c['new_source_proof_sha256'] and r['actual_camera_matrix']==aa['actual_unchanged_scene']['camera']['matrix']and r['dimensions']==[384,682]and r['not_full_lifecycle_master']and r['draft_undenoised']and r['optical_review_pending']and r['samples']==24 and not r['identical_denoised_optic_claim'],'exact coherent source optic and same absolute camera')
  pin(png,r['pixel_sha256']);need(png.stat().st_size==r['pixel_bytes'] and png.stat().st_size<=OUTPUT_CAP,'one native PNG exact bytes')
  with png.open('rb')as f:hdr=f.read(24)
  need(hdr[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>2I',hdr[16:24])==(384,682),'actual native raster')
  result=dict(species='camellia-japonica',native_source_sha256=N_SHA,native_author_receipt_sha256=A_SHA,native_stock_receipt_sha256=R_SHA,artist_source_contract_sha256=C_SHA,candidate_source_proof_sha256=c['new_source_proof_sha256'],optic_receipt_sha256=sha(rr),pixel_sha256=sha(png),pixel_bytes=png.stat().st_size,camera_fit=r['source_camera_fit'],guard_proof=proof,runtime_sha256=NATIVE_SHA,scope='distinct actual coherent Cam f115 same-camera CPU24 un-denoised draft; not identical denoised quality, no lifecycle/art acceptance')
  (state/'artist-optical-guard.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print('SEALED_DEC28_CAM_COHERENT_F115_UNDENOISED '+json.dumps(result),flush=True)
if __name__=='__main__':main()
