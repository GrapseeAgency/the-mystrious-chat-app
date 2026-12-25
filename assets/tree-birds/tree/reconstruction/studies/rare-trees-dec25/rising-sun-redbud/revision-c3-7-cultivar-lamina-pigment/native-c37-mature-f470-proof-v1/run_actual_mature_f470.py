#!/usr/bin/env python3
"""One exact C3.7 current mature f470 whole portrait, after actual full stock proof."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
Q=Path(__file__).resolve().parent;R=Q.parent;V=R/'native-juvenile-stock-v4';S=R/'native-juvenile-stock-v4-serialization-readback-v2'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';TOKEN='ROOT_GRANTED_REDBUD_C37_CURRENT_F470_WHOLE_ONLY'
BIND='2f44e39ab76e22f02f6205b1a5e591996b34c5b6ef3f5dc226d695752aef4004';COMPACT='6105988bda3168c616630e01d5d5fe45b3128ebe8172e6543f238e384a64e224';INSPECT='d7838d495d69935ce9eca9fadf62aa8724cbf13d16475634d8ee490869a1d9ca'
STEM='Rising-Sun-Redbud-Cambial-Rootplate-C3-7-Cultivar-Lamina-Pigment'
def need(c,m):
 if not c:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'exact regular file')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def check():
 p=V/'run_seasonal_stock.py';need(sha(p)=='51c87c07311c0ae5f9159829484a59fc3afeb5ce3cdb9b093e654e4e23208a79','original exact reviewed binding source')
 spec=importlib.util.spec_from_file_location('exact_unchanged_stock_check',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);e,b,scene,w=m.check(BIND)
 need(b['compactSHA256']==COMPACT and sha(scene)==COMPACT and w.STOCK==STOCK,'same exact actual local neutral compact')
 out=R/'proof-native-seasonal-v4-serialization-readback-v2';ip=out/(STEM+'.compact.inspect.json');need(sha(ip)==INSPECT and ip.stat().st_size==57081,'actual full successful source stock proof');z=json.loads(ip.read_text())
 need(z['sourceSHA256']==COMPACT and z['sourceUnchanged'] and z['allOriginalAndNewNativeStoredPoseFieldsExact'] and not z['actualRendered'] and len(z['actualCultivarMatureNativeMaterial'])==4 and all(q['actualAllNativeSourceKeyValuesAndWiringExact'] and q['actualGate']==1. for q in z['actualCultivarMatureNativeMaterial']) and z['actualNewJuvenileInstanceFrames'][-1]['frame']==470 and z['actualNewJuvenileInstanceFrames'][-1]['actualUniqueRealNativeLeafInstances']==0,'actual exact native mature cultivar and no juvenile leakage')
 need(any(q['frame']==470 and q['shot']=='whole' for q in e['nativeOpticalScopesAfterActualStockReadback']),'source authorized single matched mature view')
 n=S/'probe_scalar_readback_v2.py';need(sha(n)=='212e4bf580c2339aa37b7c399d5d13250b752fd7ba015ba5902498a481aca3f2' and sha(S/'juvenile_native_checks_scalar_v2.py')=='9567db14cd5b75b2ede52d7d76e9a556a7f81177db6a0b047a87ac8f83436393','exact actual successful stock and one-shot source')
 a=R/'proof-native-seasonal-v4-label-readback-v1';need(sha(a/(STEM+'.compact.inspect.json'))=='4b06675320cccb04a7fd3cc4e31e88b6fb51ac1045326f4116d8abcd1660dfad','exact earlier partial preserved')
 report=out/(STEM+'.compact.f0470.whole.json');img=out/(STEM+'.compact.f0470.whole.png');log=out/(STEM+'.compact.f0470.whole.log')
 need(all(not p.exists() and not p.is_symlink() for p in (report,img,log)),'fresh exact current f470 scope only, no retry')
 return scene,w,out,n,report,img,log
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','beauty'));p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args()
 scene,w,out,n,report,img,log=check()
 if a.operation=='preflight':
  need(a.permit is None and a.blender is None,'pure exact readback source preflight')
  print(json.dumps({'sourceSHA256':COMPACT,'successfulStockSHA256':INSPECT,'nativeStarted':False,'exactSingleMatureFrame':470}));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and sha(a.blender)==STOCK,'separate exact one native scope permit')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: original sole lane occupied')
  scene,w,out,n,report,img,log=check();need(sha(a.blender)==STOCK,'exact unchanged binary inside shared lock')
  w.OUTPUT=out
  argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),'-P',str(n),'--','beauty','--pins-sha256',BIND,'--report',str(report),'--execution','BOUNDED_EXACT_SEASONAL_STOCK_PROBE','--inspect-sha256',INSPECT,'--frame','470','--shot','whole','--out',str(img)]
  rc=w.run(argv,150,log,'beauty-c37-matched-mature-neutral',report)
  if rc==0:
   z=json.loads(report.read_text());need(z['sourceSHA256']==COMPACT and z['sourceUnchanged'] and z['actualRendered'] and z['renderedFrame']==470 and z['shot']=='whole' and z['pngSHA256']==sha(img) and sha(scene)==COMPACT,'actual native matched mature current true proof')
  return rc
if __name__=='__main__':sys.exit(main())
