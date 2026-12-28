"""Root-only actual static author/reopen supervisor. No command issued by this source draft.
Fresh outputs, exact installed runtime, same no-network and tighter original
Sweetgum caps. Preserve held state and never retry or silently change limits."""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,time
from pathlib import Path
D=Path(__file__).resolve().parent
G=D/'no_network_ginkgo_dec28_young236_native_static_v3_exec.py'
GH='6b68694d148a9f04ad22fbc1203faf9803d61775dc0b99a914c6e02001381f87'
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
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','reopen'));p.add_argument('permit',choices=('ROOT_COORDINATED_GINKGO_DEC28_YOUNG236_STATIC_NATIVE_V3_ONLY',));p.add_argument('workspace',type=Path);a=p.parse_args()
 w=a.workspace.resolve(strict=True);need(w.is_dir() and not a.workspace.is_symlink(),'authorized actual workspace')
 work=w/f'ginkgo-dec28-young236-native-v3-{a.mode}';need(not work.exists() and sha(G)==GH,'exact source, new state only')
 master=w/'ginkgo-dec28-young236-native-v3-author'/'actual-autumn-gold-young236-v3.blend'
 prior=w/'ginkgo-dec28-young236-native-author'/'actual-autumn-gold-young236.blend'
 need(sha(prior)=='4f0ea6fe7ebd0357cfb81cfca529b698630a3d6b410f14a815261c96f0656068' and sha(w/'Ginkgo-Dec28-Actual-Young236-Initial-Native-Custody.json')=='417252e3a3175e06ed8a8e5980297f19b8d55a693e831e557fac707a37b4fae3','actual prior native custody')
 # Comparison draft must remain separately completed and preserved before
 # the V2 guard may start; root inspects visual evidence before permit.
 draft=w/'ginkgo-dec28-young236-native-initial-draft-whole'
 dg=json.loads((draft/'guard.json').read_bytes());dr=json.loads((draft/'receipt.json').read_bytes())
 need(dg['result']=='success' and dg['master_unchanged'] and dg['receipt_sha256']==sha(draft/'receipt.json') and dg['image_sha256']==dr['image_sha256']==sha(draft/'draft.png') and dr['master_sha256']==sha(prior),'actual initial whole optics captured and preserved')
 prior_v2=w/'ginkgo-dec28-young236-native-v2-author'/'actual-autumn-gold-young236-v2.blend';prior_v2_sha=sha(prior_v2) if prior_v2.is_file() else None
 need(dg['image_sha256']=='944f6c20c5c326e56f67b913e83de1c55142271c4c7cc640271ee0e58e92cbec','actual initial rejected comparison image exact')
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
  receipt=work/'receipt.json';r={'schema':'anuxeve.ginkgo.dec28.young236.native-static-specimen-v3-guard','mode':a.mode,'result':'success' if rc==0 and held is None and receipt.is_file() else 'held','exit':rc,'wall_s':round(time.monotonic()-start,3),'sampled_peak_rss_kib':peak,'held_reason':held,'native_log_sha256':sha(work/'native.log')}
  if r['result']=='success':
   j=json.loads(receipt.read_bytes());need(j['mode']==a.mode and j['master_sha256']==sha(master) and j['master_bytes']==master.stat().st_size,'actual author/independent reopen receipt')
   if a.mode=='reopen':need(j['proof']==ar['proof'],'independent actual static geometry and soil grade proof equality')
   need(j['schema']=='anuxeve.ginkgo.dec28.actual_young236.native_static_specimen_v3' and j['proof']['actual_native_source_leaf_count']==28 and j['proof']['actual_native_root_grade_rays']==1622 and j['proof']['actual_original_native_grass_blades']==1084 and j['proof']['actual_native_grass_base_rays']==2168 and j['proof']['actual_native_grain_projector_graph_verified'] and j['actual_prior_native_master_sha256']==sha(prior) and dg['image_sha256']==sha(draft/'draft.png'),'actual original Ginkgo native geometry/grade and leaf source evidence')
   need((sha(prior_v2)if prior_v2.is_file()else None)==prior_v2_sha,'previous distinct V2 native preserved if it existed')
   r.update(master_sha256=sha(master),receipt_sha256=sha(receipt),prior_v2_master_if_present_sha256=prior_v2_sha)
  with (work/'guard.json').open('x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
  print(sha(work/'guard.json'),r['result'],flush=True)
  need(r['result']=='success','held native lane; preserve all files and stop')
if __name__=='__main__':main()
