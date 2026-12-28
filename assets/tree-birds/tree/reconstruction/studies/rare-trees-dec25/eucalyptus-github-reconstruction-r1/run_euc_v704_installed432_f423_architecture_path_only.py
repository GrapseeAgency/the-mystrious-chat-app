#!/usr/bin/python3
from pathlib import Path
import argparse,fcntl,hashlib,json,os,subprocess,sys,time
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True
oldrunner=HERE/'run_euc_v703_fresh_installed432_baseline_guarded.py'
assert oldrunner.is_file()and not oldrunner.is_symlink()and hashlib.sha256(oldrunner.read_bytes()).hexdigest()=='409c739d7756d7525cd9ddb9d547739255419ae7ffc45fd8ec74ad086be76fb0'
sys.path.insert(0,str(HERE));import run_euc_v703_fresh_installed432_baseline_guarded as old
S=HERE/'stock_euc_v704_fresh_installed432_f423_architecture_path.py';SPIN='9d3f50181ae1e27b29454fe4e4d10ea1c4a80a38a1e3d8cdc2cbfd788a264dac'
MASTER_SHA='a10598955388ac7ee0b203aa3ca986ce30b538095bb2b928cbe8805cdf9131c8';AUTHOR_SHA='5503e46c634c67f452b13fe4852c431d8ccc57c9e8b32e722d0387c07211cb41';FAILED_LOG_SHA='5dafed96e93ae3a52adee4ff1ba4be2b39b8cfbfb38fc2acc5863e2b108e1991'
O=old.O;M=old.MASTER;AUTH=old.AUTH;FAILED=old.SLOG;STOCK=O/'fresh-f423-stock-architecture-v1-seal.json';LOG=O/'fresh-f423-reopen-architecture-v1.log';ENV=O/'reopen-architecture-v1-environment'
def check():
 context=old.closure();old.info();old.exact(S,SPIN,1081);old.exact(M,MASTER_SHA,38298041);old.exact(AUTH,AUTHOR_SHA);old.exact(FAILED,FAILED_LOG_SHA)
 q=json.loads(AUTH.read_bytes());old.require(q['actual_fresh_baseline_author']and q['runtime_sha256']==old.PINS[old.B]and q['source_closure']==context and q['master_sha256']==MASTER_SHA and q['master_bytes']==38298041 and not q['historical_native_recovered'],'actual sealed baseline identity');old.exact(old.ALOG,q['author_log_sha256'])
 text=FAILED.read_text();old.require("ModuleNotFoundError: No module named 'architecture'" in text and '"exit": 17' in text,'original failed route preserved exactly');old.require(not old.STOCK.exists()and not old.STOCK.is_symlink(),'failed route must not have a success seal');return context
def main():
 old.require(sys.flags.isolated and not sys.flags.optimize,'use /usr/bin/python3 -I -B');a=argparse.ArgumentParser();a.add_argument('--permit',required=True);q=a.parse_args();old.require(q.permit=='ROOT_COORDINATED_EUC_V704_INSTALLED432_ARCHITECTURE_PATH_STOCK_ONCE','one distinct root-coordinated stock permit');os.umask(0o077);check()
 with open('/tmp/anuxeve-native.lock','a+')as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: shared native lane busy')
  context=check();old.fresh(STOCK,LOG,ENV);ENV.mkdir(mode=0o700)
  for n in ('home','tmp','config','cache'):(ENV/n).mkdir(mode=0o700)
  env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(ENV/'home'),'TMPDIR':str(ENV/'tmp'),'BLENDER_USER_CONFIG':str(ENV/'config'),'XDG_CACHE_HOME':str(ENV/'cache'),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
  cmd=['/usr/bin/timeout','--kill-after=9s','120s','/usr/bin/nice','-n8','/usr/bin/python3','-I','-B',str(old.N),'--disable-autoexec','--factory-startup','--background',str(M),'--threads','2','--python-exit-code','17','-P',str(S),'--',str(M),MASTER_SHA,'ROOT_COORDINATED_EUC_FRESH_INSTALLED432_F423_ARCHITECTURE_PATH_ONLY']
  with LOG.open('x')as f:
   f.write(json.dumps({'mode':'distinct f423 stock with verified E5 architecture import path','source_closure':context,'new_stock_sha256':SPIN,'original_failed_log_sha256':FAILED_LOG_SHA,'original_author_seal_sha256':AUTHOR_SHA,'resources':old.info(),'wall_seconds':120,'native_caps':{'AS_bytes':7*1024**3,'CPU_soft_hard_s':[280,300],'file_size_bytes':512*1024**2,'nofile':512,'core':0,'threads':2},'historical_native_recovered':False},sort_keys=True)+'\n');f.flush();t=time.monotonic();rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,cwd=O,env=env,close_fds=True).returncode;f.write(json.dumps({'exit':rc,'wall_seconds':round(time.monotonic()-t,3)})+'\n')
  old.require(rc==0,'stock child exit '+str(rc)+'; preserve failure and no retry');text=LOG.read_text(errors='replace');old.require(text.count('FRESH_INSTALLED432_EUC_OFFLINE_GUARD_OK')==1 and not any(k in text for k in ('Error in PyDriver','BPY_driver_exec: restricted','Traceback (most recent')),'same offline/driver guard')
  reports=[]
  for line in text.splitlines():
   if line.startswith('{'):
    try:reports.append(json.loads(line))
    except json.JSONDecodeError:pass
  d=[x for x in reports if x.get('actual_candidate_ready')and x.get('actual_master_sha256')==MASTER_SHA and x.get('actual_frame')==423 and x.get('actual_years')==27.5 and x.get('actual_day')==203. and x.get('historical_native_recovered')is False];old.require(len(d)==1,'actual all original f423 stock assertions absent');check()
  old.write(STOCK,{'actual_fresh_independent_f423_stock_pass':True,'runtime_sha256':old.PINS[old.B],'source_closure':context,'master_sha256':MASTER_SHA,'author_seal_sha256':AUTHOR_SHA,'original_failed_log_sha256':FAILED_LOG_SHA,'new_stock_source_sha256':SPIN,'reopen_log_sha256':old.H(LOG),'actual_f423_report':d[0],'historical_native_recovered':False,'specimen_correction_pending':True,'art_accepted':False})
  print(json.dumps({'actual_same_master_sha256':MASTER_SHA,'new_stock_seal_sha256':old.H(STOCK),'specimen_correction_pending':True},sort_keys=True))
if __name__=='__main__':main()
