#!/usr/bin/env python3
"""Exact one isolated real native bough, never a substitute for the failed full portrait."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
Q=Path(__file__).resolve().parent;D=Q.parent;S=D/'native-open-lamina-readiness-v3'
TOKEN='ROOT_GRANTED_COPPER_ISOLATED_EXISTING_BOUGH_F470_ONLY'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
BIND='92c83a1822c4cfac45173fbaa789b16b648256efdda3e047b1d07305e8b3dcd3'
COMPACT='1858eb36be8ba20019ec936afd24c0f2cfbf7fc221187dedf4003821fbca4a18'
INSPECT='ced6dcd6f53f68165a09772879a8b8f7d0b3384aa3f13e3daf898b9e8f420b9e'
FAIL='3d999d177ab0e55a6a465a05aa40b0ce0f3f66525946716b20fa0291d030cba1'
SELECTION='54b961475271567acd1266d6385673ded58ebcc811e757c024033f724633ef2d'
DETAIL='0e6e73713e61645d9417281bc8379fb917ac6739ffff693ce3633c5a1a3b4119'
NATIVE='5d80cee4de0529f563f1f0d619911253191ac9d5f914865321c054ab16b4b8c8'
STEM='Copper-Beech-Cambial-Rootplate-C2-5-1-Open-Lamina'
OUT='Copper-Beech-C2-5-1-Isolated-Existing-Bough-f0470'
def need(c,m):
 if not c:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'exact regular file input')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def check():
 wrapper=S/'run_seasonal_stock.py'
 need(sha(wrapper)=='0261e427b52ec556d962ca75bf95e0d3123aed82d5290b8fbe233ea1d0b7f5cb','unchanged old complete binding checker')
 spec=importlib.util.spec_from_file_location('exact_existing_readiness',wrapper);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 e,b,scene,w=m.check(BIND)
 need(e['species']=='copper-beech' and b['compactSHA256']==COMPACT and sha(scene)==COMPACT and w.STOCK==STOCK,'exact current native stock')
 prior=D/'proof-native-seasonal';ip=prior/(STEM+'.compact.inspect.json');f=prior/(STEM+'.compact.f0470.whole.log')
 need(sha(ip)==INSPECT and sha(f)==FAIL and not (prior/(STEM+'.compact.f0470.whole.png')).exists(),'original failed whole scope and actual stock evidence unchanged')
 i=J(ip);need(i['sourceSHA256']==COMPACT and i['sourceUnchanged'] and not i['actualRendered'] and i['allOriginalAndNewNativeStoredPoseFieldsExact'],'actual independent native stock')
 need(len(i['actualRetainedSprayNativeDonors'])==4 and all(len(t['actualExactRetainedSprayInstances'])==4 for t in i['actualSeasonalNativeInstanceFrames'] if t['frame']>=470) and all(t['actualCorrectOpenOrPreservedCurl'] for t in i['actualNativeLeafFoldFrameWitnesses']),'actual original full native adult donor evidence')
 n=Q/'branch_study_native.py';sp=Q/'EXACT-BOUGH-SOURCE-SELECTION.json';dp=Q/'EXACT-BOUGH-LOCAL-DETAIL.json'
 need(sha(n)==NATIVE and sha(sp)==SELECTION and sha(dp)==DETAIL,'exact new isolated source closure')
 x=J(sp);y=J(dp);need(x['actualLocalCompactSHA256']==COMPACT and x['sourceSelectedSprayPoints']==349 and x['actualSourceSelectedBough']=='arm/02/05' and y['actualBough']==x['actualSourceSelectedBough'] and y['unchangedBoughSelectionSHA256']==SELECTION and y['sourceSelectedMatureSprayPointsUnchanged']==349,'exact existing single bough identity')
 need(sum(z['actualSourceSelectedRows'] for z in x['groups'].values())==349 and sum(z['oldAllRowCount'] for z in x['groups'].values())==26955,'exact whole-original and selected leaf count')
 out=Q/'output';need(out.is_dir() and not out.is_symlink() and not any(out.iterdir()),'fresh isolated output only, never retry')
 return scene,w,out,n
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','study'));p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args()
 scene,w,out,n=check()
 if a.operation=='preflight':
  need(a.blender is None and a.permit is None,'pure read-only source preflight')
  print(json.dumps({'exactCurrentCompactSHA256':COMPACT,'exactPreviousFailedWholeLogSHA256':FAIL,'selectedExistingSprayPoints':349,'sourcePinsMatched':True,'nativeStarted':False},sort_keys=True));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and sha(a.blender)==STOCK,'separate explicit one exact stock lane grant')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: original sole native lane occupied')
  scene,w,out,n=check();need(sha(a.blender)==STOCK,'stock binary still exact inside original sole lock')
  report=out/(OUT+'.json');log=out/(OUT+'.log');img=out/(OUT+'.png')
  argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),'-P',str(n),'--','--detail-sha256',DETAIL,'--report',str(report),'--out',str(img),'--execution','BOUNDED_COPPER_ISOLATED_EXISTING_BOUGH_F470_ONLY']
  w.OUTPUT=out;rc=w.run(argv,150,log,'beauty-isolated-existing-bough',report)
  if rc==0:
   z=J(report);need(z['sourceSHA256']==COMPACT and z['sourceUnchanged'] and z['originalFullWholeFailureSHA256']==FAIL and z['priorActualStockSHA256']==INSPECT and z['actualSourceSelectionSHA256']==SELECTION and z['actualDetailPlanSHA256']==DETAIL and sha(scene)==COMPACT,'exact actual original source untouched')
   need(z['actualBough']=='arm/02/05' and z['actualSelectedNativeSprayPoints']==349 and z['actualSelectedTrueNativeFullSizedBlades']==3490 and z['actualHiddenOutsideBoughAdultSprayPoints']==26606 and z['actualNativeNoScaleOrTopologySubstitution'] and z['actualOriginalMainWoodVisible'] and z['actualRendered'] and z['renderedFrame']==470 and z['shot']=='isolated-bough-local-detail' and z['pngSHA256']==sha(img) and z['pngCriticalOnlyRGB8'] and z['notWholeTreeOrCameraEquivalence'] and z['nonselectedMatureCanopyDeliberatelyHiddenAndLightingOcclusionDiffer'] and z['noSaveOfScene'],'actual explicitly distinct isolated-bough optical result')
  return rc
if __name__=='__main__':sys.exit(main())
