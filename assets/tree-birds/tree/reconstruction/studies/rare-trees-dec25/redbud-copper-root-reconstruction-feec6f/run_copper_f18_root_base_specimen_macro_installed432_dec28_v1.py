#!/usr/bin/python3
"""One separately root-coordinated macro from exact independent-stocked
f18 native Copper specimen. Reuse original unchanged offline child,
same resource caps, sole shared lane and 150s original optic budget.
No OIDN, no save, no retry, no historical full master claims."""
from pathlib import Path
import argparse,fcntl,hashlib,json,importlib.util,sys
HERE=Path(__file__).resolve().parent
G=HERE/'run_installed_432_cold_factory_and_base_stock_dec28_v1.py'
R=HERE/'render_copper_f18_root_base_specimen_macro_dec28_v1.py'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,s):
 if not c:raise SystemExit('HELD: '+s)
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('--view',choices=('root00-root01','root01-root02'),required=True);p.add_argument('--master',type=Path,required=True);p.add_argument('--stock-seal',type=Path,required=True);p.add_argument('--author-seal',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--permit',required=True);a=p.parse_args()
 need(a.permit=='ROOT_COORDINATED_COPPER_F18_BASE_STUDY_SINGLE_MACRO_ONLY','one explicit root-coordinated optical operation')
 need(H(G)=='084e19fd0af12524c9dcc172ee0cdb5fd6e64118ac502e45590f79049ee593bb' and H(R)=='7f4dd41743803c6e04bd110fb5140b1b1024f5520b2eb97c068ba861db6598f4','exact optic/guard pins')
 sp=importlib.util.spec_from_file_location('pinned_installed_guard',G);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
 D,S,legacy,_,pin=g.source_pins('copper-beech')
 g.exact(g.RUNTIME,g.RUNTIME_SHA);need(g.RUNTIME.stat().st_size==g.RUNTIME_BYTES,'actual installed runtime')
 need(a.master.stat().st_size==887836,'actual specimen size')
 def pins():
  g.exact(a.master,'6066584193c7ef0ceeb16bf64fcb1b6618f40a4b07ed5ad5b5ac1165792dcdac');g.exact(a.author_seal,'6bdaf863819755c0597769c8baf4c321ea3fc65bbd9f319bf1f394bcd27cd463');g.exact(a.stock_seal,'b2394d8f57fac1b7dff7fedf4141c48aa89b8661c7274f246072833d36e342ec')
  q=json.loads(a.author_seal.read_text());r=json.loads(a.stock_seal.read_text())
  need(q['actualNativeAuthor'] and r['actualIndependentReopen'] and q['nativeSceneSHA256']==r['nativeSceneSHA256']==H(a.master) and not q['wholeMaster'] and not r['wholeMaster'],'exact actual authored and reopened source specimen')
  g.exact(g.RUNTIME,g.RUNTIME_SHA);g.exact(R,'7f4dd41743803c6e04bd110fb5140b1b1024f5520b2eb97c068ba861db6598f4')
 pins()
 need(a.out.is_absolute() and a.out.parent.is_dir() and not a.out.is_symlink(),'fresh distinct output directory')
 png=a.out/(a.view+'.png');report=a.out/(a.view+'.json');log=a.out/(a.view+'.log');seal=a.out/(a.view+'.seal.json')
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  g.source_pins('copper-beech');pins();a.out.mkdir(exist_ok=True);g.no_existing((png,report,log,seal))
  cmd=['--exec',str(g.RUNTIME),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(R),'--','--view',a.view,'--master',str(a.master),'--stock-seal',str(a.stock_seal),'--png',str(png),'--report',str(report)]
  rc,proof=g.run_exact_child(S,legacy,a.out,cmd,150,log,'Copper f18 root-base single macro draft '+a.view,pin)
  if rc:return rc
  pins();need(png.is_file() and report.is_file() and not png.is_symlink() and not report.is_symlink(),'actual optic outputs')
  r=json.loads(report.read_text());need(r['actualNativeRendered'] and not r['nativeSourceSavedOrChanged'] and not r['OIDNUsed'] and not r['denoising'] and not r['wholeMaster'] and r['frame']==18 and r['actualPNGSHA256']==H(png) and r['masterSHA256']==H(a.master) and r['resolution']==[640,800] and r['cyclesSamples']==32,'actual optic receipt mismatch')
  g.write_new(seal,{'kind':'Actual original source specimen single macro draft','view':a.view,'nativeSceneSHA256':H(a.master),'actualPNGSHA256':H(png),'actualPNGBytes':png.stat().st_size,'actualOpticReceiptSHA256':H(report),'guardLogSHA256':H(log),'offlineChildProof':proof,'wholeMaster':False,'artAccepted':False})
  print('COPPER_F18_MACRO_SEAL',H(seal),flush=True)
 return 0
if __name__=='__main__':sys.exit(main())
