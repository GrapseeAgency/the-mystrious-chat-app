"""Root-only actual static author/reopen supervisor. No command issued by this source draft.
Fresh outputs, exact installed runtime, same no-network and tighter original
Sweetgum caps. Preserve held state and never retry or silently change limits."""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,time
from pathlib import Path
D=Path(__file__).resolve().parent
G=D/'no_network_sweetgum_dec28_static_specimen_exec.py'
GH='d305d5cfaeadb13461e57a7cc682fd58f3e224cdad0ccc187200b6ab65750fb8'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def available():
 return int(next(x for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')).split()[1])
def rss(pid):
 p=Path('/proc')/str(pid)/'status'
 try:return int(next(x for x in p.read_text().splitlines() if x.startswith('VmRSS:')).split()[1])
 except (FileNotFoundError,ProcessLookupError,StopIteration):return 0
def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','reopen'));p.add_argument('permit',choices=('ROOT_COORDINATED_SWEETGUM_DEC28_STATIC_NATIVE_ONLY',));p.add_argument('workspace',type=Path);a=p.parse_args()
 w=a.workspace.resolve(strict=True);need(w.is_dir() and not a.workspace.is_symlink(),'authorized actual workspace')
 base=w/'sweetgum-dec28-cold-source';key=w/'Sweetgum-Dec28-Actual-Juvenile-Taper-Age0236.f32le';work=w/f'sweetgum-dec28-native-static-0236-{a.mode}';need(not work.exists() and sha(G)==GH,'exact source, new state only')
 master=w/'sweetgum-dec28-native-static-0236-author'/'actual-sweetgum-juvenile.blend'
 if a.mode=='author':need(not master.exists(),'never replace any prior scene')
 else:
  ar=json.loads(master.with_name('receipt.json').read_bytes());ga=json.loads(master.with_name('guard.json').read_bytes())
  need(ar['master_sha256']==sha(master)==ga['master_sha256'] and ga['result']=='success','actual earlier guarded exact master')
 with open('/tmp/anuxeve-native.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(available()>=8*1024**2 and shutil.disk_usage(w).free>=400*1024**2,'unchanged-or-stricter actual host and disk floor')
  work.mkdir(mode=0o700)
  for n in ('home','tmp','config','cache'):(work/n).mkdir(mode=0o700)
  env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(work/'home'),'TMPDIR':str(work/'tmp'),'BLENDER_USER_CONFIG':str(work/'config'),'XDG_CACHE_HOME':str(work/'cache'),'SDL_AUDIODRIVER':'dummy','OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
  wall=210 if a.mode=='author' else 135
  start=time.monotonic();peak=0;held=None
  with (work/'native.log').open('xb') as log:
   job=subprocess.Popen(['/usr/bin/python3','-B',str(G),a.mode,str(base),str(key),str(work)],stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True)
   while job.poll() is None:
    peak=max(peak,rss(job.pid))
    if time.monotonic()-start>wall:held='wall cap'
    elif peak>2368*1024:held='original early RSS cap'
    elif available()<6*1024**2:held='original host memory floor'
    if held:
     os.killpg(job.pid,signal.SIGTERM)
     try:job.wait(timeout=5)
     except subprocess.TimeoutExpired:os.killpg(job.pid,signal.SIGKILL);job.wait()
     break
    time.sleep(.5)
   rc=job.wait()
  receipt=work/'receipt.json';r={'schema':'anuxeve.sweetgum.dec28.native-static-specimen-guard','mode':a.mode,'result':'success' if rc==0 and held is None and receipt.is_file() else 'held','exit':rc,'wall_s':round(time.monotonic()-start,3),'sampled_peak_rss_kib':peak,'held_reason':held,'native_log_sha256':sha(work/'native.log')}
  if r['result']=='success':
   j=json.loads(receipt.read_bytes());need(j['mode']==a.mode and j['master_sha256']==sha(master) and j['master_bytes']==master.stat().st_size,'actual author/independent reopen receipt')
   if a.mode=='reopen':need(j['proof']==ar['proof'],'independent actual static geometry and soil grade proof equality')
   r.update(master_sha256=sha(master),receipt_sha256=sha(receipt))
  with (work/'guard.json').open('x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
  print(sha(work/'guard.json'),r['result'],flush=True)
  need(r['result']=='success','held native lane; preserve all files and stop')
if __name__=='__main__':main()
