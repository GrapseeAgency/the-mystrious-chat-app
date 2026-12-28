#!/usr/bin/python3
from pathlib import Path
import argparse,fcntl,hashlib,json,os,shutil,subprocess,sys,time
R=Path('/workspace/shared/rare-trees-dec25');E=R/'eucalyptus-github-reconstruction-r1';W=Path('/workspace/scratch/95c7f6fd97aa');Q=W/'euc-dec28-fresh-source-reconstruction-run1';C=Q/'caches';D=R/'fresh-replay-native-root-lane-v1'
CONTRACT=D/'euc_dec28_fresh_ordinary_source_reconstruction_contract.json';CONTRACT_SHA='d2b0bf2c060dc4113b2693cca2479a7bb389be8dd2f875461f6a46521b00a759'
REC=Q/'fresh-source-reconstruction-complete.json';REC_SHA='e292b0b9c12c1678d3f4d9f6c5b4f3c975b776b9006acf9fbb53c07394ce16c7'
A=E/'author_euc_v703_fresh_v65_v66_baseline.py';S=E/'stock_euc_v703_fresh_installed432_f423.py';N=E/'installed432_euc_offline_child.py';B=Path('/usr/bin/blender')
PINS={A:'0a4b40cc17307f34c2d75bcd72cdb9fe2d14625eda0a874b7f04d287da227f5f',S:'7cf403bdb31977156d842d9f9791591fbfd6f618e5e6750d5cc40e7cb4353bdf',N:'1dc9f76d83020d46b53b7786f9aa0376b8361a6f5d59387a73bceb3a85a3b02b',B:'0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'}
O=W/'euc-dec28-v703-fresh-installed432-baseline-v1';MASTER=O/'Eucalyptus-V703-Fresh-Baseline-Installed432.blend';AUTH=O/'fresh-author-seal.json';STOCK=O/'fresh-f423-stock-seal.json';ALOG=O/'fresh-author.log';SLOG=O/'fresh-f423-reopen.log'
PERMIT={'author':'ROOT_COORDINATED_EUC_V703_INSTALLED432_FRESH_AUTHOR_ONCE','reopen':'ROOT_COORDINATED_EUC_V703_INSTALLED432_FRESH_F423_REOPEN_ONCE'}
def require(v,m):
 if not v:raise SystemExit('HELD: '+m)
def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact(p,h,n=None):
 require(p.is_file() and not p.is_symlink() and (n is None or p.stat().st_size==n) and H(p)==h,'exact input mismatch '+str(p))
def info():
 av=next(int(x.split()[1])for x in Path('/proc/meminfo').read_text().splitlines()if x.startswith('MemAvailable:'));disk=shutil.disk_usage(W).free
 require(av>=4900000 and disk>2000000000,'original Euc host reserve')
 return {'mem_available_kib':av,'disk_available_bytes':disk}
def closure():
 exact(CONTRACT,CONTRACT_SHA);exact(REC,REC_SHA)
 j=json.loads(CONTRACT.read_bytes());q=json.loads(REC.read_bytes());rows=j['surviving_original_inputs'];expected=j['generated_exact_expected'];actual=q['actual_outputs_exact']
 require(len(rows)==142 and len({r['path']for r in rows})==142 and len(j['missing_historical_provenance'])==2 and not j['original_exact_gate_passed'],'new ordinary-source contract scope')
 require(len(expected)==len(actual)==60 and sorted(expected,key=lambda r:(r['stage'],r['filename']))==sorted(actual,key=lambda r:(r['stage'],r['filename'])),'all 60 expected/output receipt rows exact')
 require(q['contract_sha256']==CONTRACT_SHA and q['full_source_reconstruction_completed'] and q['surviving_exact_inputs']==142 and q['actual_output_count']==60 and len(q['actual_completed_stages'])==33 and q['runtime_exact'] and not q['historical_exact_gate_passed'] and not q['actual_native_execution'] and not q['native_eligible'],'fresh reconstruction receipt scope')
 for r in rows:
  p=(R/r['path']);require(p.resolve().is_relative_to(R.resolve()),'source path escapes root');exact(p,r['sha256'],r['bytes'])
 for r in expected:
  p=C/r['stage']/r['filename'];require(p.resolve().is_relative_to(C.resolve()),'cache path escapes root');exact(p,r['sha256'],r['bytes'])
 for p,h in PINS.items():exact(p,h,94967000 if p==B else None)
 return {'contract_sha256':CONTRACT_SHA,'source_reconstruction_receipt_sha256':REC_SHA,'recovered_source_inputs':142,'exact_generated_outputs':60,'historical_gate_passed':False,'new_wrapper_pins':{str(p.name):h for p,h in PINS.items()}}
def fresh(*ps):require(all(not p.exists() and not p.is_symlink()for p in ps),'fresh immutable output already exists; no automatic retry')
def write(p,x):
 with p.open('x')as f:json.dump(x,f,sort_keys=True,indent=2);f.write('\n')
def run(op,script,tail,wall,log,context):
 sub=O/('author-environment'if op=='author'else'reopen-environment');fresh(sub,log);sub.mkdir(mode=0o700)
 for n in ('home','tmp','config','cache'):(sub/n).mkdir(mode=0o700)
 env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(sub/'home'),'TMPDIR':str(sub/'tmp'),'BLENDER_USER_CONFIG':str(sub/'config'),'XDG_CACHE_HOME':str(sub/'cache'),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
 cmd=['/usr/bin/timeout','--kill-after=9s',str(wall)+'s','/usr/bin/nice','-n8','/usr/bin/python3','-I','-B',str(N),'--disable-autoexec','--factory-startup','--background']
 if op=='reopen':cmd.append(str(MASTER))
 cmd+=['--threads','2','--python-exit-code','17','-P',str(script),'--',*map(str,tail)]
 with log.open('x')as f:
  f.write(json.dumps({'mode':op,'source_closure':context,'resources':info(),'wall_seconds':wall,'native_caps':{'AS_bytes':7*1024**3,'CPU_soft_hard_s':[280,300],'file_size_bytes':512*1024**2,'nofile':512,'core':0,'threads':2},'runtime':'distinct installed Blender 4.3.2','historical_native_recovered':False},sort_keys=True)+'\n');f.flush();t=time.monotonic();rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,cwd=O,env=env,close_fds=True).returncode;f.write(json.dumps({'exit':rc,'wall_seconds':round(time.monotonic()-t,3)})+'\n')
 require(rc==0,'native child exit '+str(rc)+'; preserve partial output/log')
 txt=log.read_text(errors='replace');require(txt.count('FRESH_INSTALLED432_EUC_OFFLINE_GUARD_OK')==1 and not any(s in txt for s in ('Error in PyDriver','BPY_driver_exec: restricted','Traceback (most recent')),'offline or driver log guard')
 reports=[]
 for line in txt.splitlines():
  if line.startswith('{'):
   try:reports.append(json.loads(line))
   except json.JSONDecodeError:pass
 return reports
def main():
 require(sys.flags.isolated and not sys.flags.optimize,'run python3 -I -B');ap=argparse.ArgumentParser();ap.add_argument('mode',choices=PERMIT);ap.add_argument('--permit',required=True);a=ap.parse_args();require(a.permit==PERMIT[a.mode],'single distinct root-coordinated permit');os.umask(0o077);info();closure()
 with open('/tmp/anuxeve-native.lock','a+')as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: shared native lane busy')
  info();context=closure()
  if a.mode=='author':
   fresh(O);O.mkdir(mode=0o700);fresh(MASTER,AUTH,ALOG)
   reports=run('author',A,[MASTER,'ROOT_COORDINATED_EUC_FRESH_V703_BASELINE_ONLY'],240,ALOG,context)
   require(MASTER.is_file() and not MASTER.is_symlink() and 0<MASTER.stat().st_size<=512*1024**2,'fresh local baseline missing or exceeds original file cap');h=H(MASTER)
   q=[x for x in reports if x.get('actual_native_author_file_sha256')==h and x.get('actual_native_author_bytes')==MASTER.stat().st_size];require(len(q)==1,'actual native author receipt/hash missing');closure()
   write(AUTH,{'actual_fresh_baseline_author':True,'runtime_sha256':PINS[B],'source_closure':context,'master_sha256':h,'master_bytes':MASTER.stat().st_size,'author_log_sha256':H(ALOG),'actual_author_report':q[0],'historical_native_recovered':False,'independent_f423_stock_pending':True,'art_accepted':False})
   print(json.dumps({'mode':'author','actual_master_sha256':h,'seal_sha256':H(AUTH),'reopen_pending':True},sort_keys=True));return
  require(O.is_dir() and not O.is_symlink() and AUTH.is_file() and not AUTH.is_symlink(),'same-route fresh author seal required');q=json.loads(AUTH.read_bytes());require(q['actual_fresh_baseline_author'] and q['runtime_sha256']==PINS[B] and q['source_closure']==context and not q['historical_native_recovered'],'author seal distinct source identity');h=q['master_sha256'];exact(MASTER,h,q['master_bytes']);exact(ALOG,q['author_log_sha256']);fresh(STOCK,SLOG)
  reports=run('reopen',S,[MASTER,h,'ROOT_COORDINATED_EUC_FRESH_INSTALLED432_F423_REOPEN_ONLY'],120,SLOG,context)
  d=[x for x in reports if x.get('actual_candidate_ready') and x.get('actual_master_sha256')==h and x.get('actual_frame')==423 and x.get('actual_years')==27.5 and x.get('actual_day')==203. and x.get('historical_native_recovered')is False];require(len(d)==1,'actual f423 stock receipt missing');exact(MASTER,h,q['master_bytes']);exact(ALOG,q['author_log_sha256']);closure()
  write(STOCK,{'actual_fresh_independent_f423_stock_pass':True,'runtime_sha256':PINS[B],'source_closure':context,'master_sha256':h,'author_seal_sha256':H(AUTH),'reopen_log_sha256':H(SLOG),'actual_f423_report':d[0],'historical_native_recovered':False,'specimen_correction_pending':True,'art_accepted':False})
  print(json.dumps({'mode':'reopen','actual_master_sha256':h,'seal_sha256':H(STOCK),'specimen_correction_pending':True},sort_keys=True))
if __name__=='__main__':main()
