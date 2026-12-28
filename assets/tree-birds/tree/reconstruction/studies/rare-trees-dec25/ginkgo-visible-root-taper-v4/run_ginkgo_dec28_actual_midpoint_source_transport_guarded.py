"""Only root launches this actual direct source midpoint evaluation in the
exclusive shared native/source slot. Prior source 4GiB AS/240s CPU,
80MB file limit and one CPU affinity unchanged. No native program,
network access, credential, PC or Library use."""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;A=D/'evaluate_ginkgo_dec28_actual_midpoint_source_transport.py'
AH='6df1234b183a45dbf40a2496a8191298a08a0542ab3de58b59f6c20cd8e5de0f'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def available():
 return int(next(r.split()[1]for r in Path('/proc/meminfo').read_text().splitlines()if r.startswith('MemAvailable:')))
def rss(pid):
 try:return int(next(r.split()[1]for r in Path(f'/proc/{pid}/status').read_text().splitlines()if r.startswith('VmRSS:')))
 except (FileNotFoundError,ProcessLookupError,StopIteration):return 0
def main():
 p=argparse.ArgumentParser();p.add_argument('permit',choices=('ROOT_COORDINATED_GINKGO_DEC28_EXACT_SOURCE_MIDPOINTS_ONLY',));p.add_argument('workspace',type=Path);a=p.parse_args()
 w=a.workspace.resolve(strict=True);need(w.is_dir() and not a.workspace.is_symlink() and sha(A)==AH,'actual exact evaluator and authorized workspace')
 cache=w/'ginkgo-dec28-v3-cache-cold';anchor=w/'Ginkgo-Dec28-Actual-Young236-Established-Leader-Dormant29-Corrected.f32le';out=w/'ginkgo-dec28-exact-source-midpoint-transport'
 need(not out.exists() and sha(anchor)=='0e9bfb6030ec4e283d5c54b03c2485c66700fd9365781bed650c19ad7697ac12' and sha(cache/'Reconstructed-Cambial-Source-Cache.json')=='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a','fresh source state and exact actual anchor')
 with open('/tmp/anuxeve-native.lock','a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(available()>=8*1024**2 and shutil.disk_usage(w).free>=400*1024**2,'unchanged shared host and disk floor')
  out.mkdir(mode=0o700);(out/'home').mkdir(mode=0o700);(out/'tmp').mkdir(mode=0o700)
  env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(out/'home'),'TMPDIR':str(out/'tmp'),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
  cmd=[sys.executable,'-B',str(A),'--workspace',str(w),'--cache',str(cache),'--anchor',str(anchor),'--out',str(out)]
  start=time.monotonic();peak=0;held=None
  with (out/'source.log').open('xb')as log:
   pr=subprocess.Popen(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
   while pr.poll()is None:
    peak=max(peak,rss(pr.pid))
    if available()<6*1024**2:held='shared host available memory below unchanged 6GiB floor'
    elif peak>2368*1024:held='unchanged shared source/native sampled RSS ceiling 2368MiB'
    elif time.monotonic()-start>240:held='unchanged 240 second source budget'
    if held:
     os.killpg(pr.pid,signal.SIGTERM)
     try:pr.wait(timeout=3)
     except subprocess.TimeoutExpired:os.killpg(pr.pid,signal.SIGKILL);pr.wait()
     break
    time.sleep(.25)
   rc=pr.wait()
  r={'schema':'anuxeve.ginkgo.dec28.exact_source_midpoint_guard','result':'held','exit':rc,'held_reason':held,'actual_sampled_peak_rss_kib':peak,'actual_wall_s':round(time.monotonic()-start,3),'source_log_sha256':sha(out/'source.log'),'actual_original_anchor_unchanged':sha(anchor)=='0e9bfb6030ec4e283d5c54b03c2485c66700fd9365781bed650c19ad7697ac12'}
  if rc==0 and held is None and (out/'receipt.json').is_file():
   j=json.loads((out/'receipt.json').read_bytes());need(j['actual_exact_regenerated_topology'] and j['actual_regenerated_exact_original_anchor_sha256']=='4a0e81e01f3f1d07ce92de9946fa4903121340ea625f646786f7ede04659ce96' and len(j['actual_midpoint_rows'])==2 and j['actual_midpoint_contact_not_run'],'actual original source reproduction receipt')
   for row in j['actual_midpoint_rows']:
    for n,h in (('actual_original_key','actual_original_key_sha256'),('actual_corrected_key','actual_corrected_key_sha256')):
     p0=out/row[n];need(p0.is_file() and p0.stat().st_size==6359880 and sha(p0)==row[h],'actual exact direct midpoint readback')
   r['receipt_sha256']=sha(out/'receipt.json');r['result']='held'if j['actual_dormant_structure_held']else 'success';r['held_reason']='actual source dormant structure hold'if j['actual_dormant_structure_held']else None
  with (out/'guard.json').open('x')as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
  print(sha(out/'guard.json'),r['result'],flush=True)
  if r['result']!='success':raise SystemExit(1)
if __name__=='__main__':main()
