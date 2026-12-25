#!/usr/bin/env python3
"""Separately reviewed native C3.7 exact same master stock label-corrected inspection only."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
Q=Path(__file__).resolve().parent;R=Q.parent;OLD=R/'native-juvenile-stock-v4'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
BIND='2f44e39ab76e22f02f6205b1a5e591996b34c5b6ef3f5dc226d695752aef4004';COMPACT='6105988bda3168c616630e01d5d5fe45b3128ebe8172e6543f238e384a64e224';FAIL='af2669f7524274a2be917b54f2f4b4b6e9bd07acafe510ff879a7c7e7d937d0a'
TOKEN='ROOT_GRANTED_REDBUD_C37_SCALAR_SAFE_STOCK_INSPECT_ONLY'
STEM='Rising-Sun-Redbud-Cambial-Rootplate-C3-7-Cultivar-Lamina-Pigment'
NEWPROBE='212e4bf580c2339aa37b7c399d5d13250b752fd7ba015ba5902498a481aca3f2';NEWHELPER='9567db14cd5b75b2ede52d7d76e9a556a7f81177db6a0b047a87ac8f83436393'
def need(c,m):
 if not c:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'exact regular file');return hashlib.sha256(p.read_bytes()).hexdigest()
def check():
 p=OLD/'run_seasonal_stock.py';need(sha(p)=='51c87c07311c0ae5f9159829484a59fc3afeb5ce3cdb9b093e654e4e23208a79','exact old reviewed stock wrapper')
 spec=importlib.util.spec_from_file_location('old_exact_check',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 e,b,scene,w=m.check(BIND);need(b['compactSHA256']==COMPACT and sha(scene)==COMPACT and w.STOCK==STOCK,'same exact local compact and guard')
 old=R/'proof-native-seasonal';log=old/(STEM+'.compact.inspect.log');need(sha(log)==FAIL and not (old/(STEM+'.compact.inspect.json')).exists(),'exact old failed label-only stock attempt preserved')
 need(sha(Q/'juvenile_native_checks_scalar_v2.py')==NEWHELPER and sha(Q/'probe_scalar_readback_v2.py')==NEWPROBE and sha(R/'native-juvenile-stock-v4-label-readback-v1'/'ACTUAL-SDNA-NODE-LABEL-IDENTITY.json')=='4a4f8b7106cae070aa319205954ccf7e54da863fee4e35de15a2486dd6b2eaf8' and sha(Q/'ACTUAL-INCOMPLETE-STOCK-SCALAR-RECEIPT.json')=='5608af0effdd58db88f30ed69e4aca13b7e8042249c6878e09a484cd9a407d35','exact new distinct probe and actual native stored label/link proof')
 partial=R/'proof-native-seasonal-v4-label-readback-v1';need(sha(partial/(STEM+'.compact.inspect.json'))=='4b06675320cccb04a7fd3cc4e31e88b6fb51ac1045326f4116d8abcd1660dfad' and sha(partial/(STEM+'.compact.inspect.log'))=='d6482fd99488cc5ec5d02eaf2a8ddb2ba10e1f10eca4c4c01b7ad4c288acbb91','actual failed previous partial source preserved')
 out=R/'proof-native-seasonal-v4-serialization-readback-v2';need(out.is_dir() and not out.is_symlink() and not any(out.iterdir()),'fresh isolated readback outputs; no retry')
 return e,b,scene,w,out
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','inspect'));p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args()
 e,b,scene,w,out=check()
 if a.operation=='preflight':
  need(a.permit is None and a.blender is None,'pure source preflight only')
  print(json.dumps({'priorBinding':BIND,'compactSHA256':COMPACT,'preservedFailedStockLogSHA256':FAIL,'nativeStarted':False,'exactSourceAndLabelsMatched':True}));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and sha(a.blender)==STOCK,'explicit distinct exact native inspect permit only')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: original sole native lane occupied')
  e,b,scene,w,out=check();need(sha(a.blender)==STOCK,'binary pinned inside same sole memory lock')
  report=out/(STEM+'.compact.inspect.json');log=out/(STEM+'.compact.inspect.log')
  argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),'-P',str(Q/'probe_scalar_readback_v2.py'),'--','inspect','--pins-sha256',BIND,'--report',str(report),'--execution','BOUNDED_EXACT_SEASONAL_STOCK_PROBE']
  w.OUTPUT=out;rc=w.run(argv,165,log,'inspect-juvenile-scalar-serialization-corrected-neutral',report)
  if rc==0:
   z=json.loads(report.read_text());sq=json.loads((OLD/'JUVENILE-CAMBIUM-SUPPLEMENT.json').read_text())
   need(z['sourceSHA256']==COMPACT and z['nativeLoaded'] and z['sourceUnchanged'] and not z['actualRendered'] and z['allOriginalAndNewNativeStoredPoseFieldsExact'] and sha(scene)==COMPACT,'actual exact old stock proof with same full checks')
   need(len(z['actualEvaluatedNativeFrames'])==len(e['nativeTopologyInspectFrames']) and len(z['actualSeasonalNativeInstanceFrames'])==len(e['nativeSeasonInstanceInspectFrames']) and z['actualCurrentNativeSeasonalFields']['actualChangedSeasonRowsVerified']==len(e['expectedCurrentSeasonalChangedRows']) and 'actualMatchedLateRootStage' in z,'actual all original native proof assertions')
   need(z['actualNewJuvenileStoredProof']['actualNewIndividualLeafRows']==sq['newJuvenileGroup']['pointCount'] and z['actualNewJuvenileStoredProof']['actualNativeNewSharedOriginalNurseryMesh'] and [q['frame'] for q in z['actualNewJuvenileInstanceFrames']]==sq['nativeJuvenileInspectFrames'] and len(z['actualStoredLocalCambialWitnesses'])==2 and len(next(q['actualLocalNativeContactWitnesses'] for q in z['actualEvaluatedNativeFrames'] if q['frame']==282))==2,'actual local physical juvenile and root/fine branch native proof')
   need(len(z['actualCultivarMatureNativeMaterial'])==4 and all(q['actualAllNativeSourceKeyValuesAndWiringExact'] for q in z['actualCultivarMatureNativeMaterial']) and {q['frame'] for q in z['actualNativeLeafFoldFrameWitnesses']}=={51,282,470,651} and all(q['actualCorrectOpenOrPreservedCurl'] for q in z['actualNativeLeafFoldFrameWitnesses']) and z['actualFruitNodeContinuity']['actualUniqueOriginalFlowerNodes']==99 and z['actualFruitNodeContinuity']['actualAllNativeFruitAndFlowerPointBasesExact'],'actual four precise adult cultivar graph/keys and earlier exact season and fruit source proof')
  return rc
if __name__=='__main__':sys.exit(main())
