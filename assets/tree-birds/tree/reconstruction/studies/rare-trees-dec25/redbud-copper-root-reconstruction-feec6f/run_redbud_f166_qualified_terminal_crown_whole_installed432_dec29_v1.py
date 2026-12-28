#!/usr/bin/python3
"""One root-coordinated actual independent-stocked f166 whole portrait.
Reuse original exact installed runtime native guard, unchanged 2.5GiB AS,
2 CPU,128MiB per file,150s original optic cap. No OIDN, no source save.
"""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent;G=D/'run_installed_432_cold_factory_and_base_stock_dec28_v1.py';R=D/'render_redbud_f166_qualified_terminal_crown_whole_dec29_v1.py'
RH='7a8026d863da32f1db4dc3169cf77d28de867f079907a85bfb0df9bb6a1576d5';GH='084e19fd0af12524c9dcc172ee0cdb5fd6e64118ac502e45590f79049ee593bb';MASTER='8915b8b151d6f552f403ab859f591f249b9a97bb92c0ef8ef6daab64d2ed60e8';AUTHOR='148ff401aa8c46ca56e8503926daa94348cf4cb2cbd455ff8b0803a6db474386';STOCK='86cb0a6b7f4b0b77ba1ddc07e6e5375e84cc48db140e2b646cb892ab14aa8e02'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise SystemExit('HELD: '+m)
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('plan','render'));p.add_argument('--native-dir',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--permit');a=p.parse_args()
 need(H(G)==GH and H(R)==RH,'exact old guard and new optical source')
 sp=importlib.util.spec_from_file_location('pinned_installed_guard',G);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
 src,S,legacy,_,pin=g.source_pins('rising-sun-redbud');stem='Redbud-F166-Qualified-Terminal-Crown-Specimen-Dec29-V1';m=a.native_dir/(stem+'.blend');auth=a.native_dir/(stem+'.author-seal.json');stock=a.native_dir/(stem+'.stock-seal.json')
 def pins():
  g.exact(m,MASTER);need(m.stat().st_size==4502676,'actual exact source master size');g.exact(auth,AUTHOR);g.exact(stock,STOCK);g.exact(R,RH);g.exact(g.RUNTIME,g.RUNTIME_SHA);need(g.RUNTIME.stat().st_size==g.RUNTIME_BYTES,'actual installed runtime')
  q=json.loads(auth.read_text());r=json.loads(stock.read_text());need(q['actualNativeAuthor'] and r['actualIndependentReopen'] and q['nativeSceneSHA256']==r['nativeSceneSHA256']==MASTER and q['sourceBundleSHA256']==r['sourceBundleSHA256']=='eb559887cf083f82b5b9131b0ef7202791711df398cfc73e6e2138fb5913fe32' and q['overrideBundleSHA256']==r['overrideBundleSHA256']=='8cbae86ae52dccf0eb53308ab1bad877eb6bfbfb25eae1d83c678e4d0d5ded05' and q['compositionSHA256']==r['compositionSHA256']=='c4cb23a5eaf025ae7b8b87665857f012285935472b2bf52a431323a6970aa65d' and not q['wholeMaster'] and not r['wholeMaster'],'actual original author and independent stock')
 pins();need(a.out.is_absolute() and a.out.parent.is_dir() and not a.out.exists() and not a.out.is_symlink(),'fresh independent output directory only')
 if a.operation=='plan':
  need(a.permit is None,'plan cannot receive native permission');print(json.dumps({'masterSHA256':MASTER,'authorSealSHA256':AUTHOR,'stockSealSHA256':STOCK,'originalCamera':'Actual f166 whole active Redbud portrait','renderSourceSHA256':RH,'output':str(a.out),'nativeStarted':False},sort_keys=True));return 0
 need(a.permit=='ROOT_COORDINATED_REDBUD_F166_QUALIFIED_TERMINAL_SINGLE_WHOLE_DRAFT_ONLY','exact one native optical permit')
 png=a.out/'whole.png';report=a.out/'whole.json';log=a.out/'whole.log';seal=a.out/'whole.seal.json'
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: shared native lane occupied')
  g.source_pins('rising-sun-redbud');pins();a.out.mkdir();g.no_existing((png,report,log,seal))
  cmd=['--exec',str(g.RUNTIME),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(m),'-P',str(R),'--','--master',str(m),'--stock-seal',str(stock),'--png',str(png),'--report',str(report)]
  rc,proof=g.run_exact_child(S,legacy,a.out,cmd,150,log,'Redbud f166 actual qualified terminal active source whole draft',pin)
  if rc:return rc
  pins();need(png.is_file() and report.is_file() and not png.is_symlink() and not report.is_symlink(),'actual optic output')
  r=json.loads(report.read_text());need(r['actualNativeRendered'] and not r['nativeSourceSavedOrChanged'] and not r['OIDNUsed'] and not r['denoising'] and not r['wholeMaster'] and r['frame']==166 and r['actualPNGSHA256']==H(png) and r['masterSHA256']==MASTER and r['resolution']==[640,900] and r['cyclesSamples']==32,'actual optic receipt')
  g.write_new(seal,{'kind':'Actual f166 Redbud qualified terminal active source whole draft','nativeSceneSHA256':MASTER,'stockSealSHA256':STOCK,'actualPNGSHA256':H(png),'actualPNGBytes':png.stat().st_size,'actualOpticReceiptSHA256':H(report),'guardLogSHA256':H(log),'offlineChildProof':proof,'wholeMaster':False,'artAccepted':False})
  print('REDBUD_F166_QUALIFIED_TERMINAL_WHOLE_DRAFT_SEAL',H(seal),flush=True)
 return 0
if __name__=='__main__':sys.exit(main())
