"""Distinct root-only exact independent stock for immutable V7641 authored
master, retain held original stock log and unchanged cap. Three literal
source substrate parity proved, all actual physical predicates preserved."""
import argparse,fcntl,hashlib,json,os,subprocess,sys,time,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
src=HERE/'run_euc_v7641_layered_outer_rind_root_same_caps.py';assert H(src)=='5ac1bcb24dc824e78a797cf931f629e97b98bb45b0089ae2140cef24b4408595';spec=importlib.util.spec_from_file_location('root_euc_v7641_prior',src);p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);old=p.old
O=old.W/'euc-dec29-v7642-targeted-stock-v1';E=HERE/'native_eucalyptus_v7642_targeted_independent_stock.py';Q=HERE/'eucalyptus-v7642-exact-targeted-substrate-source-proof.json';M=p.M;A=p.A;AS=p.AS;MH='8786e06ffbc35524030846a9cd68518e4b7069f1f674ca6dbc2be6efd94f0f5f';AH='c15f78839cb54b0ffdb8870e3f8cd0d08a7f70b9f7c11a56d9804512e56ad6ec';HELD='86b6d8b1ed34453f9ba64ab41719bbc487fd4c193f645d72fe5342623f8ddfc4'
PINS={E:'1b9ef35b79e443c22b49d2bc21e08c3f809372e75189ed9f5c44020ee29eee97',Q:'cb2a4849ab1d3437b6d18b9c86c07cfc71d70e2ff0dd5f8b595aed47d28733eb',HERE/'eucalyptus_actual_v7642_targeted_substrate_source_equivalence.py':'ce209193986a43c4fe445007cf6df1505d7c56d9f354afb06a3842b7e1a2eb29'}
def check():
 c=p.check()
 for f,h in PINS.items():old.exact(f,h)
 old.exact(M,MH);old.exact(AS,AH);old.exact(p.SL,HELD);old.require(not p.S.exists()and not p.SS.exists(),'prior V7641 actual stock hold preserved')
 a=json.loads(AS.read_bytes());old.require(a['actual_native_author_pass'] and a['source_closure']==c and a['actual_master_sha256']==MH,'exact V7641 author seal');old.exact(A,a['author_receipt_sha256']);old.exact(p.AL,a['author_log_sha256'])
 return dict(actual_prior_author_source_closure=c,actual_prior_master_sha256=MH,actual_prior_author_seal_sha256=AH,actual_prior_stock_hold_log_sha256=HELD,actual_source_targeted_parity_sha256=old.H(Q),actual_new_source_pins={f.name:h for f,h in PINS.items()})
def main():
 old.require(sys.flags.isolated and not sys.flags.optimize,'isolated root invocation');a=argparse.ArgumentParser();a.add_argument('mode',choices=['stock']);a.add_argument('--permit',required=True);z=a.parse_args();old.require(z.permit=='ROOT_COORDINATED_EUC_V7642_STOCK_ONCE','distinct root permit');os.umask(0o077);check()
 with open('/tmp/anuxeve-native.lock','a+')as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: shared native lane busy')
  c=check();old.fresh(O);O.mkdir(mode=0o700);sub=O/'stock-environment';sub.mkdir(mode=0o700);S=O/'stock.json';SL=O/'stock.log';SS=O/'stock-seal.json'
  for n in ('home','tmp','config','cache'):(sub/n).mkdir(mode=0o700)
  env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(sub/'home'),'TMPDIR':str(sub/'tmp'),'BLENDER_USER_CONFIG':str(sub/'config'),'XDG_CACHE_HOME':str(sub/'cache'),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
  cmd=['/usr/bin/timeout','--kill-after=9s','120s','/usr/bin/nice','-n8','/usr/bin/python3','-I','-B',str(old.N),'--disable-autoexec','--factory-startup','--background',str(M),'--threads','2','--python-exit-code','17','-P',str(E),'--','stock',str(p.P),str(p.PS),str(p.PR),str(p.PR7),str(M),str(S),p.SH,'--permit','ROOT_EUC_V7642_STOCK_CHILD_ONLY','--author',str(A)]
  with SL.open('x')as f:
   f.write(json.dumps(dict(mode='stock',source_closure=c,resources=old.info(),wall_seconds=120,native_caps=dict(AS_bytes=7*1024**3,CPU_soft_hard_s=[280,300],file_size_bytes=512*1024**2,nofile=512,core=0,threads=2)),sort_keys=True)+'\n');f.flush();t=time.monotonic();rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,cwd=O,env=env,close_fds=True).returncode;f.write(json.dumps(dict(exit=rc,wall_seconds=round(time.monotonic()-t,3)))+'\n')
  old.require(rc==0,'distinct exact native stock held; preserve log, no retry');txt=SL.read_text(errors='replace');old.require(txt.count('FRESH_INSTALLED432_EUC_OFFLINE_GUARD_OK')==1 and not any(z in txt for z in ('Error in PyDriver','BPY_driver_exec: restricted','Traceback (most recent')),'native offline and driver guard');q=json.loads(S.read_bytes());a=json.loads(A.read_bytes());old.require(q['mode']=='stock' and p.equal(a,q) and q['actual_master_sha256']==MH,'exact full independently checked native author/stock report equal');check();old.write(SS,dict(actual_independent_stock_pass=True,actual_master_sha256=MH,author_seal_sha256=AH,stock_receipt_sha256=old.H(S),stock_log_sha256=old.H(SL),source_closure=c,same_date_only=True,art_accepted=False));print(old.H(SS))
if __name__=='__main__':main()
