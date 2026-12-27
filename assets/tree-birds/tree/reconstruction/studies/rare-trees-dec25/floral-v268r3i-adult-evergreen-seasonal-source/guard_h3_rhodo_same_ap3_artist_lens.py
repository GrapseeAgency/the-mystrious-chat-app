"""Root-only AP3 actual f115 artist optic after exact author and reopen.
Original reviewed H optical supervisor copied, same native worker,
420s, 2CPU, 6GiB AS, 2800MiB RSS, 4608MiB host floor, no retry.
No save, one 384x682 actual current source camera.
"""
import argparse,fcntl,hashlib,importlib.util,json,os,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
ORIGINAL=ROOT/'floral-pair-engine-v2.3-root-ribs/guard_native_author.py'
ORIGINAL_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
RENDER=D/'render_h3_rhodo_same_ap3_artist_lens.py'
RENDER_SHA='68e000249624e93ad889d7626e6c6499828f135a33d4d22ee54de1d242174f75'
AP_SHA='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
AP3_SHA='c2b5a3908150cb4278265da9bbe4c0cf98a5103206cd4a70a06cc7279b7b65f4'
WALL=420;RAW=16*1024**2;OUTPUT_CAP=120*1024**2
PERMIT='ROOT_GRANTED_FLORAL_H3_AP3_SAME_LENS_BASELINE_ONLY'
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
 markers=[json.loads(l[len('NATIVE_H3_AP3_SAME_LENS_BASELINE_RENDERED '):]) for l in logs if l.startswith('NATIVE_H3_AP3_SAME_LENS_BASELINE_RENDERED ')];need(len(w)==1 and len(markers)==1,'actual native one-frame artist marker/worker proof absent')
 q=w[0];need(q['cpus']==cpus and q['as_bytes']==g.AS and q['file_bytes']==g.FILE and q['blocked_syscalls']==21 and q['socket_eperm_proofs']==3,'actual optical effective worker resources/no-network proof differs')
 return markers[0],dict(rc=0,seconds=round(time.monotonic()-start,3),peak_rss_kib=peak,min_host_kib=minhost,guard=q)


def main():
 if len(sys.argv)>2 and sys.argv[1]=='--_worker':
  load_guard().worker([int(i)for i in sys.argv[2].split(',')],sys.argv[3:]);return
 p=argparse.ArgumentParser();p.add_argument('--permit',required=True,choices=[PERMIT])
 for n in ('parent-contract','artist-receipt','artist-optic-guard','artist-png','output','state'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('artist-receipt-sha256','artist-optic-guard-sha256'):p.add_argument('--'+n,required=True)
 a=p.parse_args();out=a.output.absolute();state=a.state.absolute();g=load_guard()
 PARENT_SHA='5aa5cbd5b3b5728b8f5d6318dea6e9115720ee9bc920c0b50bf20468d51763c3'
 need(g.NATIVE.is_file()and sha(g.NATIVE)==g.NATIVE_SHA,'exact native runtime')
 need(not out.exists()and not state.exists()and out.parent.is_dir()and state.parent.is_dir()and out!=state and out not in state.parents and state not in out.parents,'fresh comparison scope')
 def custody():
  pin(a.parent_contract,PARENT_SHA);pin(RENDER,RENDER_SHA);c=json.loads(a.parent_contract.read_text());files=c['actual_prior_H3_parent']
  for n,v in files.items():pin(Path(v['path']),v['sha256']);need(Path(v['path']).stat().st_size==v['bytes'],'actual H3 prior native source bytes')
  n=files['baseline_native']['sha256'];aa=json.loads(Path(files['baseline_author_receipt']['path']).read_text());ag=json.loads(Path(files['baseline_author_guard']['path']).read_text());rr=json.loads(Path(files['baseline_stock_receipt']['path']).read_text());rg=json.loads(Path(files['baseline_stock_guard']['path']).read_text())
  need(aa['sha256']==ag['native_sha256']==rr['sha256']==rg['native_sha256']==n and ag['native_receipt_sha256']==files['baseline_author_receipt']['sha256'] and rg['native_reopen_receipt_sha256']==files['baseline_stock_receipt']['sha256'],'actual original H3 author/stock custody')
  prior_resource(ag,'author',g);prior_resource(rg,'reopen',g)
  a3=read(a.artist_receipt,a.artist_receipt_sha256);o3=read(a.artist_optic_guard,a.artist_optic_guard_sha256)
  need(a3['species']==o3['species']=='rhododendron-arboreum'and a3['source_manifest_sha256']==AP_SHA and a3['artist_source_contract_sha256']==o3['artist_source_contract_sha256']==AP3_SHA and a3['sha256']==o3['native_source_sha256']and a3['actual_f115_artist_portrait_fit']==o3['camera_fit']and o3['native_author_receipt_sha256']==a.artist_receipt_sha256,'actual AP3 same-lens optic custody')
  pin(a.artist_png,o3['pixel_sha256']);need(a.artist_png.stat().st_size==o3['pixel_bytes'],'actual AP3 native PNG readback')
  pp=o3['guard_proof'];qq=pp['guard'];need(pp['rc']==0 and 0<pp['seconds']<WALL and pp['peak_rss_kib']<g.RSS and pp['min_host_kib']>=g.FLOOR and len(set(qq['cpus']))==2 and qq['as_bytes']==g.AS and qq['file_bytes']==g.FILE and qq['blocked_syscalls']==21 and qq['socket_eperm_proofs']==3,'prior AP3 optic exact effective guard')
  return c,a3
 c,a3=custody()
 with open('/tmp/anuxeve-native.lock','a')as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB);need(g.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,'same prior optical host/disk floor')
  state.mkdir(mode=0o700)
  cmd=[str(g.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(RENDER),'--','--parent-contract',str(a.parent_contract),'--parent-contract-sha256',PARENT_SHA,'--artist-receipt',str(a.artist_receipt),'--artist-receipt-sha256',a.artist_receipt_sha256,'--artist-optic-guard',str(a.artist_optic_guard),'--artist-optic-guard-sha256',a.artist_optic_guard_sha256,'--output',str(out)]
  try:r,proof=run(g,cmd,state)
  finally:custody()
  rr=out/'same-lens-baseline-receipt.json';png=out/'rhododendron-H3-f115-absolute-AP3-lens-baseline.png'
  need(set(q.name for q in out.iterdir())=={rr.name,png.name}and json.loads(rr.read_text())==r,'exact one baseline optic')
  need(r['baseline_native_sha256']==c['actual_prior_H3_parent']['baseline_native']['sha256']and r['AP3_native_sha256']==a3['sha256']and r['AP3_artist_receipt_sha256']==a.artist_receipt_sha256 and r['AP3_optic_guard_sha256']==a.artist_optic_guard_sha256 and r['exact_AP3_camera_fit']==a3['actual_f115_artist_portrait_fit']and r['old_visibility_unchanged']and r['old_source_unchanged']and r['dimensions']==[384,682],'exact baseline comparison and no save')
  pin(png,r['pixel_sha256']);need(png.stat().st_size==r['pixel_bytes']and png.stat().st_size<=OUTPUT_CAP,'actual baseline pixels')
  with png.open('rb')as f:hdr=f.read(24)
  need(hdr[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>2I',hdr[16:24])==(384,682),'actual baseline raster')
  record={'scope':'actual H3 prior native baseline under same absolute AP3 artist camera, no art acceptance','baseline_native_sha256':r['baseline_native_sha256'],'AP3_native_sha256':r['AP3_native_sha256'],'actual_baseline_projection':r['actual_baseline_projection'],'pixel_sha256':sha(png),'optic_receipt_sha256':sha(rr),'guard_proof':proof,'runtime_sha256':g.NATIVE_SHA}
  (state/'same-lens-baseline-guard.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n');print('SEALED_H3_AP3_SAME_LENS_BASELINE '+json.dumps(record),flush=True)
if __name__=='__main__':main()
