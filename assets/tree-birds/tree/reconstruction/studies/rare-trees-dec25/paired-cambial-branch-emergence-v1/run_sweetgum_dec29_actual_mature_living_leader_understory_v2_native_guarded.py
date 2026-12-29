"""Root-only distinct actual mature wood bark macro native source supervisor. Fresh state, exact installed runtime/no network/old caps; no worker native launch."""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,time
from pathlib import Path
D=Path(__file__).resolve().parent;G=D/'no_network_sweetgum_dec29_actual_mature_living_leader_understory_v2_native_exec.py';GH='2343aad5a161e07cb34fddd20d22687a796cbcf181315236266574f109efab50'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def available():return int(next(x for x in Path('/proc/meminfo').read_text().splitlines()if x.startswith('MemAvailable:')).split()[1])
def rss(pid):
 try:return int(next(x for x in (Path('/proc')/str(pid)/'status').read_text().splitlines()if x.startswith('VmRSS:')).split()[1])
 except (FileNotFoundError,ProcessLookupError,StopIteration):return 0
def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','reopen'));p.add_argument('species',choices=('sweetgum',));p.add_argument('permit',choices=('ROOT_COORDINATED_SWEETGUM_DEC29_ACTUAL_MATURE_LIVING_LEADER_UNDERSTORY_V2_ONLY',));p.add_argument('workspace',type=Path);a=p.parse_args();w=a.workspace.resolve(strict=True);need(w.is_dir()and not a.workspace.is_symlink(),'authorized root workspace');work=w/f'sweetgum-dec29-actual-mature-living-leader-understory-v2-native-{a.mode}';master=w/f'sweetgum-dec29-actual-mature-living-leader-understory-v2-native-author'/f'actual-sweetgum-mature-living-leader-understory-v2.blend';need(not work.exists()and sha(G)==GH,'exact source and fresh state')
 if a.mode=='author':need(not master.exists(),'never overwrite previous source')
 else:
  ar=json.loads(master.with_name('receipt.json').read_bytes());ga=json.loads(master.with_name('guard.json').read_bytes());need(ar['master_sha256']==sha(master)==ga['master_sha256']and ga['result']=='success','actual guarded author exact master')
 with open('/tmp/anuxeve-native.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(available()>=8*1024**2 and shutil.disk_usage(w).free>=400*1024**2,'unchanged-or-stricter actual host and disk floor')
  work.mkdir(mode=0o700)
  for n in ('home','tmp','config','cache'):(work/n).mkdir(mode=0o700)
  env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(work/'home'),'TMPDIR':str(work/'tmp'),'BLENDER_USER_CONFIG':str(work/'config'),'XDG_CACHE_HOME':str(work/'cache'),'SDL_AUDIODRIVER':'dummy','OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
  wall=210 if a.mode=='author' else 135
  start=time.monotonic();peak=0;held=None
  with (work/'native.log').open('xb') as log:
   job=subprocess.Popen(['/usr/bin/python3','-B',str(G),a.mode,a.species,str(w),str(work),a.permit],stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True)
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
  receipt=work/'receipt.json';r={'schema':'anuxeve.sweetgum.dec29.actual_mature_living_leader_understory_native_guard','species':a.species,'mode':a.mode,'result':'success'if rc==0 and held is None and receipt.is_file()else 'held','exit':rc,'wall_s':round(time.monotonic()-start,3),'sampled_peak_rss_kib':peak,'held_reason':held,'native_log_sha256':sha(work/'native.log')}
  if r['result']=='success':
   j=json.loads(receipt.read_bytes());need(j['mode']==a.mode and j['species']==a.species and j['master_sha256']==sha(master)and j['master_bytes']==master.stat().st_size,'actual independent native macro receipt')
   if a.mode=='reopen':need(j['proof']==ar['proof'],'actual independent native geometry/material source proof equality')
   need(j['schema']=='anuxeve.sweetgum.dec29.actual_mature_living_leader_understory_native'and j['proof']['actual_native_source_bark_new_points']==14490 and j['proof']['actual_native_source_leaf_actor_count']==49035 and j['proof']['actual_native_source_fruit_actor_count']==180 and j['proof']['actual_native_source_living_cap_count']==29 and j['proof']['actual_native_source_rooted_grass_count']==11271 and j['proof']['actual_native_source_new_ground_blades']==6920 and j['proof']['actual_native_source_new_ground_tufts']==1062,'actual native real geometric bark point count');r.update(master_sha256=sha(master),receipt_sha256=sha(receipt))
  with (work/'guard.json').open('x')as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
  print(sha(work/'guard.json'),r['result'],flush=True);need(r['result']=='success','held native macro; preserve all evidence and stop')
if __name__=='__main__':main()
