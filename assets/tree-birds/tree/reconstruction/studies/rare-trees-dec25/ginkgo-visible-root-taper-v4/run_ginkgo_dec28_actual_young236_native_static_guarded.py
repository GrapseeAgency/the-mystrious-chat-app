"""Root-only actual static author/reopen supervisor. No command issued by this source draft.
Fresh outputs, exact installed runtime, same no-network and tighter original
Sweetgum caps. Preserve held state and never retry or silently change limits."""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,time
from pathlib import Path
D=Path(__file__).resolve().parent
G=D/'no_network_ginkgo_dec28_young236_native_static_exec.py'
GH='0c3ff04ad62a17d33a01595b25a6406e1ff1b3e340ccb050d711919fc9a6613b'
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
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','reopen'));p.add_argument('permit',choices=('ROOT_COORDINATED_GINKGO_DEC28_YOUNG236_STATIC_NATIVE_ONLY',));p.add_argument('workspace',type=Path);a=p.parse_args()
 w=a.workspace.resolve(strict=True);need(w.is_dir() and not a.workspace.is_symlink(),'authorized actual workspace')
 work=w/f'ginkgo-dec28-young236-native-{a.mode}';need(not work.exists() and sha(G)==GH,'exact source, new state only')
 master=w/'ginkgo-dec28-young236-native-author'/'actual-autumn-gold-young236.blend'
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
   job=subprocess.Popen(['/usr/bin/python3','-B',str(G),a.mode,str(w),str(work),a.permit],stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True)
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
  receipt=work/'receipt.json';r={'schema':'anuxeve.ginkgo.dec28.young236.native-static-specimen-guard','mode':a.mode,'result':'success' if rc==0 and held is None and receipt.is_file() else 'held','exit':rc,'wall_s':round(time.monotonic()-start,3),'sampled_peak_rss_kib':peak,'held_reason':held,'native_log_sha256':sha(work/'native.log')}
  if r['result']=='success':
   j=json.loads(receipt.read_bytes());need(j['mode']==a.mode and j['master_sha256']==sha(master) and j['master_bytes']==master.stat().st_size,'actual author/independent reopen receipt')
   if a.mode=='reopen':need(j['proof']==ar['proof'],'independent actual static geometry and soil grade proof equality')
   need(j['schema']=='anuxeve.ginkgo.dec28.actual_young236.native_static_specimen' and j['proof']['actual_native_source_leaf_count']==27 and j['proof']['actual_native_root_grade_rays']==1622 and j['proof']['actual_original_native_grass_blades']==1084 and j['proof']['actual_native_grass_base_rays']==2168,'actual original Ginkgo native geometry/grade and leaf source evidence')
   r.update(master_sha256=sha(master),receipt_sha256=sha(receipt))
  with (work/'guard.json').open('x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
  print(sha(work/'guard.json'),r['result'],flush=True)
  need(r['result']=='success','held native lane; preserve all files and stop')
if __name__=='__main__':main()
