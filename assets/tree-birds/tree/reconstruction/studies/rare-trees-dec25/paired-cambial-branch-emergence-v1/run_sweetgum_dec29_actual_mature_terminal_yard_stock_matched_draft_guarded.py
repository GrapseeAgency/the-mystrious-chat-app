"""Root-owned single native camera draft render. Fresh one-shot output,
same actual static author host, RSS, time/file and offline restrictions."""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,time
from pathlib import Path
D=Path(__file__).resolve().parent
G=D/'no_network_sweetgum_dec29_actual_mature_terminal_yard_stock_matched_draft_exec.py'
GH='7c27dfd4d2d5010ad81e07f15816a73d942bcc48bc5a947df831ff2e8f84338e'
MASTER='46469f87c12e245f4c1a3707d413befebe8fdc400074b96fd51740fb61c68c90'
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
 p=argparse.ArgumentParser();p.add_argument('camera',choices=('whole',));p.add_argument('permit',choices=('ROOT_COORDINATED_SWEETGUM_DEC29_MATURE_TERMINAL_YARD_STOCK_MATCHED_DRAFT_ONLY',));p.add_argument('workspace',type=Path);p.add_argument('stock_sha');p.add_argument('stock_guard_sha');a=p.parse_args()
 w=a.workspace.resolve(strict=True);need(w.is_dir() and not a.workspace.is_symlink(),'actual existing workspace')
 work=w/f'sweetgum-dec29-actual-mature-terminal-yard-stock-matched-draft-{a.camera}';need(not work.exists() and sha(G)==GH,'new one-shot camera state only')
 master=w/'sweetgum-dec29-actual-mature-terminal-yard-native-author'/'actual-sweetgum-mature-terminal-yard.blend';need(master.is_file() and not master.is_symlink() and sha(master)==MASTER,'exact existing independently stocked master')
 stock=w/'sweetgum-dec29-actual-mature-terminal-yard-native-reopen';need(len(a.stock_sha)==len(a.stock_guard_sha)==64 and sha(stock/'receipt.json')==a.stock_sha and sha(stock/'guard.json')==a.stock_guard_sha,'exact root verified independent stock inputs')
 with open('/tmp/anuxeve-native.lock','a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(available()>=8*1024**2 and shutil.disk_usage(w).free>=400*1024**2,'same-or-stricter host and disk floor')
  work.mkdir(mode=0o700)
  for n in ('home','tmp','config','cache'):(work/n).mkdir(mode=0o700)
  env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(work/'home'),'TMPDIR':str(work/'tmp'),'BLENDER_USER_CONFIG':str(work/'config'),'XDG_CACHE_HOME':str(work/'cache'),'SDL_AUDIODRIVER':'dummy','OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
  start=time.monotonic();peak=0;held=None
  with (work/'native.log').open('xb')as log:
   job=subprocess.Popen(['/usr/bin/python3','-B',str(G),a.camera,str(w),str(work),a.stock_sha,a.stock_guard_sha],stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True)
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
  r={'schema':'anuxeve.sweetgum.dec29.mature-terminal-yard-stock-matched-draft-optic-guard','camera':a.camera,'result':'success' if ok else 'held','exit':rc,'held_reason':held,'wall_s':round(time.monotonic()-start,3),'sampled_peak_rss_kib':peak,'native_log_sha256':sha(work/'native.log'),'master_unchanged':sha(master)==MASTER}
  if ok:
   j=json.loads(rec.read_bytes());need(j['camera']==a.camera and j['master_sha256']==MASTER and r['master_unchanged'] and j['image_sha256']==sha(im) and j['image_bytes']==im.stat().st_size and j['dimensions']==[360,540] and j['denoising'] is False and j['actual_independent_stock_sha256']==a.stock_sha,'actual independent exact draft render')
   r.update(receipt_sha256=sha(rec),image_sha256=sha(im),image_bytes=im.stat().st_size)
  with (work/'guard.json').open('x')as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
  print(sha(work/'guard.json'),r['result'],flush=True)
  need(r['result']=='success','held native render; preserve state and stop')
if __name__=='__main__':main()
