#!/usr/bin/python3
from pathlib import Path
import argparse,fcntl,hashlib,json,os,subprocess,sys,time
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True
P=HERE/'run_euc_v704_installed432_f423_architecture_path_only.py'
assert P.is_file()and not P.is_symlink()and hashlib.sha256(P.read_bytes()).hexdigest()=='e6ed4427098557a3b39d4b3115cdcf21a5e736488199566e5fb6515f66eb0fab'
sys.path.insert(0,str(HERE));import run_euc_v704_installed432_f423_architecture_path_only as prior
old=prior.old;O=prior.O;M=prior.M;S=HERE/'stock_euc_v705_fresh_installed432_f423_scope_fix.py';SPIN='2b414a065336eff841c4cba7e95646548ae909dab2910786754058e74f754194';FAIL2='1c073e8bb26e694e15f4da30177ac601758cc8adcdec03ec5639ad42cd79d0d7';LOG=O/'fresh-f423-reopen-scope-fix-v1.log';STOCK=O/'fresh-f423-stock-scope-fix-v1-seal.json';ENV=O/'reopen-scope-fix-v1-environment'
def check():
 context=prior.check();old.exact(prior.LOG,FAIL2);old.exact(S,SPIN,2009);old.require(not prior.STOCK.exists()and not prior.STOCK.is_symlink(),'prior failed route must not have success seal');txt=prior.LOG.read_text();old.require("UnboundLocalError: cannot access local variable 'source'" in txt and '"exit": 17' in txt,'prior actual local-scope failure must be intact');return context
def main():
 old.require(sys.flags.isolated and not sys.flags.optimize,'use python3 -I -B');p=argparse.ArgumentParser();p.add_argument('--permit',required=True);q=p.parse_args();old.require(q.permit=='ROOT_COORDINATED_EUC_V705_INSTALLED432_SCOPE_FIX_STOCK_ONCE','distinct root-coordinated stock permit');os.umask(0o077);check()
 with open('/tmp/anuxeve-native.lock','a+')as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: shared native lane busy')
  context=check();old.fresh(STOCK,LOG,ENV);ENV.mkdir(mode=0o700)
  for n in ('home','tmp','config','cache'):(ENV/n).mkdir(mode=0o700)
  env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(ENV/'home'),'TMPDIR':str(ENV/'tmp'),'BLENDER_USER_CONFIG':str(ENV/'config'),'XDG_CACHE_HOME':str(ENV/'cache'),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
  cmd=['/usr/bin/timeout','--kill-after=9s','120s','/usr/bin/nice','-n8','/usr/bin/python3','-I','-B',str(old.N),'--disable-autoexec','--factory-startup','--background',str(M),'--threads','2','--python-exit-code','17','-P',str(S),'--',str(M),prior.MASTER_SHA,'ROOT_COORDINATED_EUC_FRESH_INSTALLED432_F423_SCOPE_FIX_ONLY']
  with LOG.open('x')as f:
   f.write(json.dumps({'mode':'distinct f423 stock, exact AST local-name-only correction','source_closure':context,'new_stock_sha256':SPIN,'original_failed_log_sha256':prior.FAILED_LOG_SHA,'second_failed_log_sha256':FAIL2,'author_seal_sha256':prior.AUTHOR_SHA,'resources':old.info(),'wall_seconds':120,'native_caps':{'AS_bytes':7*1024**3,'CPU_soft_hard_s':[280,300],'file_size_bytes':512*1024**2,'nofile':512,'core':0,'threads':2},'historical_native_recovered':False},sort_keys=True)+'\n');f.flush();t=time.monotonic();rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,cwd=O,env=env,close_fds=True).returncode;f.write(json.dumps({'exit':rc,'wall_seconds':round(time.monotonic()-t,3)})+'\n')
  old.require(rc==0,'stock child exit '+str(rc)+'; preserve failure and stop, no retry');txt=LOG.read_text(errors='replace');old.require(txt.count('FRESH_INSTALLED432_EUC_OFFLINE_GUARD_OK')==1 and not any(k in txt for k in ('Error in PyDriver','BPY_driver_exec: restricted','Traceback (most recent')),'same offline/driver guard')
  reports=[]
  for line in txt.splitlines():
   if line.startswith('{'):
    try:reports.append(json.loads(line))
    except json.JSONDecodeError:pass
  d=[x for x in reports if x.get('actual_candidate_ready')and x.get('actual_master_sha256')==prior.MASTER_SHA and x.get('actual_frame')==423 and x.get('actual_years')==27.5 and x.get('actual_day')==203. and x.get('historical_native_recovered')is False];old.require(len(d)==1,'actual all original f423 stock assertions absent');check()
  old.write(STOCK,{'actual_fresh_independent_f423_stock_pass':True,'runtime_sha256':old.PINS[old.B],'source_closure':context,'master_sha256':prior.MASTER_SHA,'author_seal_sha256':prior.AUTHOR_SHA,'original_failed_log_sha256':prior.FAILED_LOG_SHA,'second_failed_log_sha256':FAIL2,'new_stock_source_sha256':SPIN,'reopen_log_sha256':old.H(LOG),'actual_f423_report':d[0],'historical_native_recovered':False,'specimen_correction_pending':True,'art_accepted':False});print(json.dumps({'actual_same_master_sha256':prior.MASTER_SHA,'new_stock_seal_sha256':old.H(STOCK),'specimen_correction_pending':True},sort_keys=True))
if __name__=='__main__':main()
