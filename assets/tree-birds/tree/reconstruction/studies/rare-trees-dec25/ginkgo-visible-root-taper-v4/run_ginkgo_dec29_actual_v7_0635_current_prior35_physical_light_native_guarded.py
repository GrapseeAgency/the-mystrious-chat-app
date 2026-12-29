"""Root-only distinct actual mature wood bark macro native source supervisor. Fresh state, exact installed runtime/no network/old caps; no worker native launch."""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,time
from pathlib import Path
D=Path(__file__).resolve().parent;G=D/'no_network_ginkgo_dec29_actual_v7_0635_current_prior35_physical_light_native_exec.py';GH='bc05ed41b810a16504764e6c2c5373d0dbfcf31d33dc85576a55f6cf9b55b369'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def available():return int(next(x for x in Path('/proc/meminfo').read_text().splitlines()if x.startswith('MemAvailable:')).split()[1])
def rss(pid):
 try:return int(next(x for x in (Path('/proc')/str(pid)/'status').read_text().splitlines()if x.startswith('VmRSS:')).split()[1])
 except (FileNotFoundError,ProcessLookupError,StopIteration):return 0
def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','reopen'));p.add_argument('species',choices=('ginkgo',));p.add_argument('permit',choices=('ROOT_COORDINATED_GINKGO_DEC29_ACTUAL_V7_0635_CURRENT_PRIOR35_PHYSICAL_LIGHT_DIAGNOSTIC_ONLY',));p.add_argument('workspace',type=Path);a=p.parse_args();w=a.workspace.resolve(strict=True);need(w.is_dir()and not a.workspace.is_symlink(),'authorized root workspace');work=w/f'ginkgo-dec29-actual-v7-0635-current-prior35-physical-light-native-{a.mode}';master=w/f'ginkgo-dec29-actual-v7-0635-current-prior35-physical-light-native-author'/f'actual-autumn-gold-v7-0635-current-prior35-physical-light.blend';need(not work.exists()and sha(G)==GH,'exact source and fresh state')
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
  receipt=work/'receipt.json';r={'schema':'anuxeve.ginkgo.dec29.actual_v7_0635.current_prior35_physical_light_native_diagnostic_guard','species':a.species,'mode':a.mode,'result':'success'if rc==0 and held is None and receipt.is_file()else 'held','exit':rc,'wall_s':round(time.monotonic()-start,3),'sampled_peak_rss_kib':peak,'held_reason':held,'native_log_sha256':sha(work/'native.log')}
  if r['result']=='success':
   j=json.loads(receipt.read_bytes());need(j['mode']==a.mode and j['master_sha256']==sha(master)and j['master_bytes']==master.stat().st_size,'actual independent native macro receipt')
   if a.mode=='reopen':need(j['proof']==ar['proof'],'actual independent native geometry/material source proof equality')
   need(j['schema']=='anuxeve.ginkgo.dec29.actual_v7_0635.current_prior35_physical_light_native_diagnostic'and j['proof']['actual_native_source_wood_vertices']==532625 and j['proof']['actual_native_source_leaf_count']==8041 and j['proof']['actual_native_source_meadow_blades']==11351 and j['proof']['actual_native_source_living_cap_count']==25 and j['proof']['actual_native_current_scoped_physical_qualified_count']==31 and j['actual_current_actor_bank_sha256']=='bf4a314318f56f53a5f2c2350c79ae965b4d6d60969f1174e4346b65adbfa95b' and j['actual_current_radial_lineage_sha256']=='e9ca1fdff7c697d055aa88033d34ba056b7a113e94ae34737539726c3bcf8bba' and j['actual_current_light_material_sha256']=='bd99783731e3476c584f3185b342cf6aa3b08910552c404d36756db337c21af9' and j['proof']['actual_native_all_actor_record_count']==8041 and len(j['proof']['actual_native_all_actor_material_geometry_record_sha256'])==64,'actual native real geometric bark point count');r.update(master_sha256=sha(master),receipt_sha256=sha(receipt))
  with (work/'guard.json').open('x')as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
  print(sha(work/'guard.json'),r['result'],flush=True);need(r['result']=='success','held native macro; preserve all evidence and stop')
if __name__=='__main__':main()
