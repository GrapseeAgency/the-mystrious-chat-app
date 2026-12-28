"""Root-owned single native camera draft render. Fresh one-shot output,
same actual static author host, RSS, time/file and offline restrictions."""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,time
from pathlib import Path
D=Path(__file__).resolve().parent
G=D/'no_network_ginkgo_dec28_young236_v3_static_draft_exec.py'
GH='c8102cb87ba56775ab479e050d6307cdfcc511e46b70aacfc0e93c76dd38aef7'
MASTER='ffd4c0a6978f4b1b839b0d5c3a0d6ec43a952ef32c9eb4335de542df1ee513f3'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def available():
 return int(next(x for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')).split()[1])
def rss(pid):
 try:return int(next(x for x in (Path('/proc')/str(pid)/'status').read_text().splitlines() if x.startswith('VmRSS:')).split()[1])
 except (FileNotFoundError,ProcessLookupError,StopIteration):return 0
def main():
 p=argparse.ArgumentParser();p.add_argument('camera',choices=('whole','root','collar','active-collar'));p.add_argument('permit',choices=('ROOT_COORDINATED_GINKGO_DEC28_V3_STOCK_MATCHED_DRAFT_ONLY',));p.add_argument('workspace',type=Path);a=p.parse_args()
 w=a.workspace.resolve(strict=True);need(w.is_dir() and not a.workspace.is_symlink(),'actual existing workspace')
 work=w/f'ginkgo-dec28-young236-native-v3-draft-{a.camera}';need(not work.exists() and sha(G)==GH,'new one-shot camera state only')
 master=w/'ginkgo-dec28-young236-native-v3-author'/'actual-autumn-gold-young236-v3.blend';need(master.is_file() and not master.is_symlink() and sha(master)==MASTER,'exact existing independently stocked master')
 with open('/tmp/anuxeve-native.lock','a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(available()>=8*1024**2 and shutil.disk_usage(w).free>=400*1024**2,'same-or-stricter host and disk floor')
  work.mkdir(mode=0o700)
  for n in ('home','tmp','config','cache'):(work/n).mkdir(mode=0o700)
  env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(work/'home'),'TMPDIR':str(work/'tmp'),'BLENDER_USER_CONFIG':str(work/'config'),'XDG_CACHE_HOME':str(work/'cache'),'SDL_AUDIODRIVER':'dummy','OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
  start=time.monotonic();peak=0;held=None
  with (work/'native.log').open('xb')as log:
   job=subprocess.Popen(['/usr/bin/python3','-B',str(G),a.camera,str(w),str(work)],stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True)
   while job.poll() is None:
    peak=max(peak,rss(job.pid))
    if time.monotonic()-start>210:held='original wall cap'
    elif peak>2368*1024:held='original early RSS cap'
    elif available()<6*1024**2:held='original host memory floor'
    if held:
     os.killpg(job.pid,signal.SIGTERM)
     try:job.wait(timeout=5)
     except subprocess.TimeoutExpired:os.killpg(job.pid,signal.SIGKILL);job.wait()
     break
    time.sleep(.5)
   rc=job.wait()
  rec=work/'receipt.json';im=work/'draft.png';ok=rc==0 and held is None and rec.is_file() and im.is_file()
  r={'schema':'anuxeve.ginkgo.dec28.v3-native-static-draft-optic-guard','camera':a.camera,'result':'success' if ok else 'held','exit':rc,'held_reason':held,'wall_s':round(time.monotonic()-start,3),'sampled_peak_rss_kib':peak,'native_log_sha256':sha(work/'native.log'),'master_unchanged':sha(master)==MASTER}
  if ok:
   j=json.loads(rec.read_bytes());need(j['camera']==a.camera and j['master_sha256']==MASTER and r['master_unchanged'] and j['image_sha256']==sha(im) and j['image_bytes']==im.stat().st_size and j['dimensions']==[360,540] and j['denoising'] is False,'actual independent exact draft render')
   r.update(receipt_sha256=sha(rec),image_sha256=sha(im),image_bytes=im.stat().st_size)
  with (work/'guard.json').open('x')as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
  print(sha(work/'guard.json'),r['result'],flush=True)
  need(r['result']=='success','held native render; preserve state and stop')
if __name__=='__main__':main()
