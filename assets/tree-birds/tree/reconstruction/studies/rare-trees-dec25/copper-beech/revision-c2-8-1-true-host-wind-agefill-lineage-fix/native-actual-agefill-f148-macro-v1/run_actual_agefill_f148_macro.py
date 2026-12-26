#!/usr/bin/env python3
"""Explicit root-granted single early true age-fill f148 optical scope."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
Q=Path(__file__).resolve().parent;D=Q.parent
SCOPE='dd40c5bda0b819cb51d5b94fa9e0092a03cd39c06e5d5bcca25b91af16c9a086';PROBE='d24da7cca09d8596945dd5457b363932e4da9f02833712a6b7d6893c06a9c0db'
TOKEN='ROOT_GRANTED_COPPER_C281_ACTUAL_AGEFILL_F148_MACRO_ONLY';STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def check():
 sc=Q/'SCOPE.json';probe=Q/'probe_actual_agefill_f148_macro.py';need(H(sc)==SCOPE and H(probe)==PROBE,'exact one early physical macro')
 z=J(sc);V=D/'native-true-host-wind-stock-v6-1';ep=V/'EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';bp=V/'NATIVE-TRUE-HOST-WIND-PINS.json';e=J(ep);b=J(bp)
 need(H(ep)==z['actualCurrentExpectedStockSHA256'] and H(bp)==z['actualLocalBindingSHA256'] and b['compactSHA256']==z['actualNativeCompactSHA256'],'exact current actual source binding')
 m=D/e['sourceManifestName'];j=J(m);g=D/'src/bounded_native_entry.py'
 need(H(m)==z['sourceManifestSHA256'] and H(g)==j['nativeGuardSHA256'] and H(D/'EXECUTION-PINS.json')==j['executionClosureSHA256'] and all(H(D/n)==x['sha256'] and (D/n).stat().st_size==x['bytes'] for n,x in j['files'].items()),'exact source author closure')
 n=z['nativeFileStem'];ip=D/'proof-native-true-host-wind-timing-readback-v2'/(n+'.compact.inspect.json');need(H(ip)==z['actualSuccessfulNativePhysicalStockSHA256'] and ip.stat().st_size==56485,'exact prior actual successful native stock receipt')
 k=J(ip);need(k['sourceSHA256']==z['actualNativeCompactSHA256'] and k['actualBindingSHA256']==z['actualLocalBindingSHA256'] and k['sourceUnchanged'] and not k['nativeRendered'] and k['actualAllCorrectedNativeSourceDecksExact'] and z['actualCurrentVerifiedNativeEarlyPhysicalSeat'] in k['actualIndividuallyCorrectedAgeFillNativeInstances'],'actual unique verified earlier source physical actor')
 need(z['actualExactOriginalAgeFillSourceTarget'] in e['actualIndividuallyCorrectedAgeFillNativeTargets'] and H(D/'proof/COPPER-ACTUAL-SOURCE-INTERKEY-STATION-CONTACT.json')==z['oldActualSourceInterkeyFailureSHA256'] and z['oldMeasuredSourcePhysicalGap']['oldLinearInterpolatedBaseToAllAssignedTubeBoxLowerBoundM']>.012,'actual distinct previous failed physical early host point')
 raw=D/'sanitized-v1'/(n+'.portable.blend');orig=D/'deliver'/(n+'.blend');au=D/'deliver'/(n+'.author.json');gl=D/'deliver'/(n+'.author.log');mr=D/'sanitized-v1'/(n+'.metadata-only.json');pr=D/'compressed-portable-v1'/(n+'.compression-only.json');scene=D/'compressed-portable-v1'/(n+'.portable.blend')
 need(H(scene)==b['compactSHA256'] and H(raw)==b['neutralRawSHA256'] and H(orig)==b['originalNativeSHA256'] and H(au)==b['actualAuthorReceiptSHA256'] and H(gl)==b['actualPrivateGuardLogSHA256'] and H(mr)==b['metadataOnlyReceiptSHA256'] and H(pr)==b['compressionOnlyReceiptSHA256'],'exact native source and original unchanged local proof files')
 spec=importlib.util.spec_from_file_location('exact_source_guard',g);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);w.pin_all();need(w.STOCK==STOCK and w.PINS==j['executionClosureSHA256'],'same original native guard')
 out=D/'proof-native-agefill-f148-macro';need(not out.is_symlink() and (not out.exists() or (out.is_dir() and not any(out.iterdir()))),'fresh separate earlier macro only; no old mature scope repeat')
 return z,scene,w,out,probe
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','beauty'));p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args()
 z,scene,w,out,probe=check()
 if a.operation=='preflight':
  need(a.blender is None and a.permit is None,'pure source bound preflight only')
  print(json.dumps({'actualBinding':z['actualLocalBindingSHA256'],'actualCompact':z['actualNativeCompactSHA256'],'actualPriorNativeStock':z['actualSuccessfulNativePhysicalStockSHA256'],'frame':148,'nativeStarted':False}));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and H(a.blender)==STOCK,'explicit root sole-lane new distinct scope only')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: original sole native lane occupied')
  z,scene,w,out,probe=check();need(H(a.blender)==STOCK,'same exact stock native binary inside lock')
  if not out.exists():out.mkdir()
  stem=z['nativeFileStem']+'.compact.f0148.actual-agefill-seat';report=out/(stem+'.json');img=out/(stem+'.png');log=out/(stem+'.log')
  argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),'-P',str(probe),'--','--report',str(report),'--output',str(img),'--execution','BOUNDED_COPPER_C281_ACTUAL_AGEFILL_F148_MACRO_ONLY']
  w.OUTPUT=out;rc=w.run(argv,150,log,'beauty-c281-early-agefill-physical-seat-f148',report)
  if rc==0:
   j=J(report);need(j['sourceSHA256']==z['actualNativeCompactSHA256'] and H(scene)==z['actualNativeCompactSHA256'] and j['actualPriorSuccessfulStockSHA256']==z['actualSuccessfulNativePhysicalStockSHA256'] and j['sourceUnchanged'] and j['actualRendered'] and j['renderedFrame']==148 and j['actualOriginalAgeFillRow']==0 and j['actualOriginalHost']=='arm/00/00' and j['actualCurrentPhysicalParentRingMarginM']>0. and j['nativeStockCPUOIDNSamples']==16 and j['pngSHA256']==H(img) and j['pngCriticalOnlyRGB8'] and j['noOriginalGeometryHiddenOrChanged'],'actual exact source early physical seat macro only')
  return rc
if __name__=='__main__':sys.exit(main())
