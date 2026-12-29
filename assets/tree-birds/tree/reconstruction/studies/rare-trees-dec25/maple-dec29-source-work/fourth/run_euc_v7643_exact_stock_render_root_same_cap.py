"""Root-only same optics from actual V7642 independent exact physical stock.
Original V7641 stock timeout retained. No repeated physical contact solve
because current actual world geometry and all source custody are rechecked.
Same180s cap and original native offline/lock/reserve."""
import argparse,fcntl,hashlib,json,os,subprocess,sys,time,importlib.util,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p0=HERE/'run_euc_v7642_targeted_stock_root_same_cap.py';assert H(p0)=='be0aeafa3b9cf83daf3ae35cc8f08e2275da680f419335288b49a648191b089e';s=importlib.util.spec_from_file_location('root_euc_v7642',p0);v=importlib.util.module_from_spec(s);s.loader.exec_module(v);p=v.p;old=v.old;M=v.M;AS=v.AS
O=old.W/'euc-dec29-v7643-exact-stock-render-v1';E=HERE/'native_eucalyptus_v7643_exact_stock_render_only.py';ST=v.O/'stock.json';SS=v.O/'stock-seal.json';SL=v.O/'stock.log';SH='a6f8d096057d4d37d3c5dbcafde819a95833f5b61bc36e4136750feccfca2420'
def check():
 c=v.check();old.exact(E,'0bd60b423c175a7cbde906bf4b69047fb771d050758ce11323da127f7eec5fe5');old.exact(SS,SH);s=json.loads(SS.read_bytes());old.require(s['actual_independent_stock_pass'] and s['actual_master_sha256']==v.MH and s['author_seal_sha256']==v.AH and s['source_closure']==c,'exact V7642 same native stock');old.exact(ST,s['stock_receipt_sha256']);old.exact(SL,s['stock_log_sha256']);return c
def main():
 old.require(sys.flags.isolated and not sys.flags.optimize,'isolated root invocation');a=argparse.ArgumentParser();a.add_argument('mode',choices=['render']);a.add_argument('--permit',required=True);z=a.parse_args();old.require(z.permit=='ROOT_COORDINATED_EUC_V7643_RENDER_ONCE','distinct root permit');os.umask(0o077);check()
 with open('/tmp/anuxeve-native.lock','a+')as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD shared native lane busy')
  c=check();old.fresh(O);O.mkdir(mode=0o700);sub=O/'render-environment';sub.mkdir(mode=0o700);rd=O/'matched-close';rd.mkdir(mode=0o700);rr=rd/'receipt.json';png=rd/'actual.png';log=O/'matched-close.log';seal=O/'matched-close-seal.json'
  for n in ('home','tmp','config','cache'):(sub/n).mkdir(mode=0o700)
  env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(sub/'home'),'TMPDIR':str(sub/'tmp'),'BLENDER_USER_CONFIG':str(sub/'config'),'XDG_CACHE_HOME':str(sub/'cache'),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
  cmd=['/usr/bin/timeout','--kill-after=9s','180s','/usr/bin/nice','-n8','/usr/bin/python3','-I','-B',str(old.N),'--disable-autoexec','--factory-startup','--background',str(M),'--threads','2','--python-exit-code','17','-P',str(E),'--',str(M),str(AS),str(SS),str(ST),str(p.PR),str(p.PR7),str(rd),str(rr),'--permit','ROOT_EUC_V7643_RENDER_CHILD_ONLY']
  with log.open('x')as f:
   f.write(json.dumps(dict(mode='render',source_closure=c,resources=old.info(),wall_seconds=180,native_caps=dict(AS_bytes=7*1024**3,CPU_soft_hard_s=[280,300],file_size_bytes=512*1024**2,nofile=512,core=0,threads=2)),sort_keys=True)+'\n');f.flush();t=time.monotonic();rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,cwd=O,env=env,close_fds=True).returncode;f.write(json.dumps(dict(exit=rc,wall_seconds=round(time.monotonic()-t,3)))+'\n')
  old.require(rc==0,'distinct render held; preserve output and log; no retry');txt=log.read_text(errors='replace');old.require(txt.count('FRESH_INSTALLED432_EUC_OFFLINE_GUARD_OK')==1 and not any(z in txt for z in ('Error in PyDriver','BPY_driver_exec: restricted','Traceback (most recent')),'native offline and driver guard');q=json.loads(rr.read_bytes());old.require(q['actual_native_render_completed'] and q['actual_same_geometry_stock_contact_reused'] and q['actual_master_sha256']==v.MH and q['actual_stock_seal_sha256']==SH and q['actual_samples']==8 and not q['actual_denoising'] and not q['art_accepted'],'actual exact same stock same optics');old.exact(png,q['actual_image_sha256']);b=png.read_bytes()[:33];old.require(b[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',b[16:24])==(432,832)and b[24:26]==b'\x08\x02','actual PNG');check();old.write(seal,dict(actual_native_matched_draft_pass=True,actual_master_sha256=v.MH,stock_seal_sha256=SH,draft_receipt_sha256=old.H(rr),draft_log_sha256=old.H(log),draft_png_sha256=old.H(png),actual_same_geometry_stock_contact_reused=True,same_date_only=True,art_accepted=False));print(old.H(seal),old.H(png))
if __name__=='__main__':main()
