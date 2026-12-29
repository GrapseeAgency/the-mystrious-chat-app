"""Root-only same optics from actual V7661 independent exact physical stock.
Original V7643 optical timeout and V766 author hold retained. No repeated physical contact solve
because current actual world geometry and all source custody are rechecked.
Same180s cap and original native offline/lock/reserve."""
import argparse,fcntl,hashlib,json,os,subprocess,sys,time,importlib.util,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p0=HERE/'run_euc_v7661_visible_front_ribbon_root_same_caps.py';assert H(p0)=='e6a5d4680f3a7615a148fb8fb0899342089f14224c64115300ba9e2f17df90ba';s=importlib.util.spec_from_file_location('root_euc_v7661',p0);v=importlib.util.module_from_spec(s);s.loader.exec_module(v);old=v.old;M=v.M;AS=v.AS;AH='a9b05478045258a627d690aba9ec8f6a729299a4caf7e71d57cf00162ae87320';MH='57841b82c19636740ed5c4361b2b13790b08fe34fd3ee0ecfb0b6bfba49e7055'
O=old.W/'euc-dec29-v7662-exact-stock-render-v1';E=HERE/'native_eucalyptus_v7662_exact_stock_render_only.py';ST=v.S;SS=v.SS;SL=v.SL;SH='7233f6d846651b9176c33f024a66a8a5e6849f40ee22380fb979af856bebdea5'
def check():
 c=v.check();old.exact(E,'a47309cfbf7c214d391a620255bc8873a1b1ee2d57d7283a86d12a62c0b1ae07');old.exact(AS,AH);old.exact(SS,SH);old.exact(M,MH);s=json.loads(SS.read_bytes());a=json.loads(AS.read_bytes());old.require(s['actual_independent_stock_pass'] and a['actual_native_author_pass'] and s['actual_master_sha256']==a['actual_master_sha256']==MH and s['author_seal_sha256']==AH and s['source_closure']==a['source_closure']==c,'exact V7661 same native stock');old.exact(ST,s['stock_receipt_sha256']);old.exact(SL,s['stock_log_sha256']);old.exact(v.A,a['author_receipt_sha256']);old.exact(v.AL,a['author_log_sha256']);return c
def main():
 old.require(sys.flags.isolated and not sys.flags.optimize,'isolated root invocation');a=argparse.ArgumentParser();a.add_argument('mode',choices=['render']);a.add_argument('--permit',required=True);z=a.parse_args();old.require(z.permit=='ROOT_COORDINATED_EUC_V7662_RENDER_ONCE','distinct root permit');os.umask(0o077);check()
 with open('/tmp/anuxeve-native.lock','a+')as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD shared native lane busy')
  c=check();old.fresh(O);O.mkdir(mode=0o700);sub=O/'render-environment';sub.mkdir(mode=0o700);rd=O/'matched-close';rd.mkdir(mode=0o700);rr=rd/'receipt.json';png=rd/'actual.png';log=O/'matched-close.log';seal=O/'matched-close-seal.json'
  for n in ('home','tmp','config','cache'):(sub/n).mkdir(mode=0o700)
  env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(sub/'home'),'TMPDIR':str(sub/'tmp'),'BLENDER_USER_CONFIG':str(sub/'config'),'XDG_CACHE_HOME':str(sub/'cache'),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
  cmd=['/usr/bin/timeout','--kill-after=9s','180s','/usr/bin/nice','-n8','/usr/bin/python3','-I','-B',str(old.N),'--disable-autoexec','--factory-startup','--background',str(M),'--threads','2','--python-exit-code','17','-P',str(E),'--',str(M),str(AS),str(SS),str(ST),str(v.PR),str(v.PR10),str(v.PR7),str(rd),str(rr),'--permit','ROOT_EUC_V7662_RENDER_CHILD_ONLY']
  with log.open('x')as f:
   f.write(json.dumps(dict(mode='render',source_closure=c,resources=old.info(),wall_seconds=180,native_caps=dict(AS_bytes=7*1024**3,CPU_soft_hard_s=[280,300],file_size_bytes=512*1024**2,nofile=512,core=0,threads=2)),sort_keys=True)+'\n');f.flush();t=time.monotonic();rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,cwd=O,env=env,close_fds=True).returncode;f.write(json.dumps(dict(exit=rc,wall_seconds=round(time.monotonic()-t,3)))+'\n')
  old.require(rc==0,'distinct render held; preserve output and log; no retry');txt=log.read_text(errors='replace');old.require(txt.count('FRESH_INSTALLED432_EUC_OFFLINE_GUARD_OK')==1 and not any(z in txt for z in ('Error in PyDriver','BPY_driver_exec: restricted','Traceback (most recent')),'native offline and driver guard');q=json.loads(rr.read_bytes());old.require(q['actual_native_render_completed'] and q['actual_same_geometry_stock_contact_reused'] and q['actual_master_sha256']==MH and q['actual_stock_seal_sha256']==SH and q['actual_samples']==8 and not q['actual_denoising'] and not q['art_accepted'],'actual exact same stock same optics');old.exact(png,q['actual_image_sha256']);b=png.read_bytes()[:33];old.require(b[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',b[16:24])==(432,832)and b[24:26]==b'\x08\x02','actual PNG');check();old.write(seal,dict(actual_native_matched_draft_pass=True,actual_master_sha256=MH,stock_seal_sha256=SH,draft_receipt_sha256=old.H(rr),draft_log_sha256=old.H(log),draft_png_sha256=old.H(png),actual_same_geometry_stock_contact_reused=True,same_date_only=True,art_accepted=False));print(old.H(seal),old.H(png))
if __name__=='__main__':main()
