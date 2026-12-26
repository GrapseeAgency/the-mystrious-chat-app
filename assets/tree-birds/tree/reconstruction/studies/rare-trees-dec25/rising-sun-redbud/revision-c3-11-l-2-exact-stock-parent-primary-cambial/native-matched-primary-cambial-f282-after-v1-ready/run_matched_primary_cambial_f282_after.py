#!/usr/bin/env python3
"""Exact one current native same-camera AFTER only after actual C311L2 stock. No worker native."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
Q=Path(__file__).resolve().parent;D=Q.parent
STEM='Rising-Sun-Redbud-Cambial-Primary-C311-L2-Exact-Stock-Parent'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';TOKEN='ROOT_GRANTED_REDBUD_C311L2_MATCHED_F282_PRIMARY_AFTER_ONLY'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def mod(p):
 s=importlib.util.spec_from_file_location('exact_'+p.stem,p);w=importlib.util.module_from_spec(s);s.loader.exec_module(w);return w
def check(pins,binding,stock):
 pin=Q/'EXECUTION-PINS.json';need(H(pin)==pins,'exact scope pins');v=J(pin);s=Q/'SCOPE.json';probe=Q/'probe_matched_primary_cambial_f282_after.py';need(H(s)==v['scopeSHA256'] and H(probe)==v['probeSHA256'] and H(Path(__file__).resolve())==v['wrapperSHA256'],'exact actual primary matched optical scope');s=J(s)
 parent=D.parent/'revision-c3-10-1-l-2-exact-l2-material-retained-root-crest';prior=parent/'proof-native-matched-actual-l2-root03-f282-v1/after';old=next(prior.glob('*.json'));need(H(old)==s['actualPriorNativeBeforeReceiptSHA256'] and H(old.with_suffix('.png'))==s['actualPriorNativeBeforePNGSHA256'] and J(old)['actualCameraWitness']==s['actualExactRootCameraAndQualityBefore'] and J(old)['actualMatchedOpticalQuality']==s['actualExactQualityBefore'],'same actual original source before image and camera')
 m=D/'SOURCE-CHECKPOINT-C3-11-L-2.json';j=J(m);need(H(m)==s['actualSourceManifestSHA256'] and all(H(D/n)==x['sha256'] and (D/n).stat().st_size==x['bytes'] for n,x in j['files'].items()),'exact reviewed current source closure')
 f0=D/'src/ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json';need(H(f0)==s['actualPerDateFixtureSHA256'],'exact source local primary fixture');f=J(f0);need(f['actualNewWoodSourceHashes']['282']==s['actualExactCurrentF282WoodSourceSHA256'] and f['actualNewBarkSHA256']==s['actualExactCurrentMatureBarkFieldSHA256'],'exact wood/bark current source')
 q=D/'native-actual-primary-material-stock-v10-ready';bp=q/'NATIVE-PRIMARY-MATERIAL-PINS.json';ip=D/'proof-native-actual-primary-material-v10'/(STEM+'.compact.inspect.json');need(H(bp)==binding and H(ip)==stock,'explicit actual independent accepted C311L2 pins');b=J(bp);r=J(ip);scene=D/'compressed-portable-v1'/(STEM+'.portable.blend')
 need(b['sourceManifestSHA256']==H(m) and b['actualCurrentParentStockSHA256']==s['actualPriorIndependentStockSHA256'] and r['sourceSHA256']==b['compactSHA256']==H(scene) and r['actualBindingSHA256']==binding and r['nativeLoaded'] and r['sourceUnchanged'] and not r['nativeRendered'] and r['actualNativePrimaryMaterialStoredDeckVerified'] and r['actualSourceNativeLeafContinuityVerified'] and r['actualOriginalMaterialFakeUserPreserved'] and r['actualCurrentWholeNativeSourceInventorySHA256']==b['actualCurrentExpectedNativeInventorySHA256'] and r['actualWholeAcceptedParentNativeSourceInventoryReconstructedSHA256']==b['actualExactParentNativeInventorySHA256'],'exact actual current physical material native stock')
 for f,k in [(D/'deliver'/(STEM+'.blend'),'originalNativeSHA256'),(D/'deliver'/(STEM+'.author.json'),'actualAuthorReceiptSHA256'),(D/'deliver'/(STEM+'.author.log'),'actualPrivateGuardLogSHA256'),(D/'sanitized-v1'/(STEM+'.portable.blend'),'neutralRawSHA256'),(D/'sanitized-v1'/(STEM+'.metadata-only.json'),'metadataOnlyReceiptSHA256'),(D/'compressed-portable-v1'/(STEM+'.compression-only.json'),'compressionOnlyReceiptSHA256')]:need(H(f)==b[k],'exact local original and neutral provenance')
 g=D/'src/bounded_local_primary_cambial_entry.py';w=mod(g);w.check();need(H(g)==j['nativeGuardSHA256']==b['sourceGuardSHA256'] and w.STOCK==STOCK and w.PINS==j['executionClosureSHA256'],'same original reviewed guard')
 out=D/'proof-native-matched-primary-cambial-f282-after-v1';need(not out.exists() and not out.is_symlink(),'fresh separate one-shot native result')
 return s,b,scene,w,out,probe
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'exact isolated system python');p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','beauty'));p.add_argument('--execution-pins-sha256',required=True);p.add_argument('--actual-binding-sha256',required=True);p.add_argument('--actual-stock-sha256',required=True);p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args();args=(a.execution_pins_sha256,a.actual_binding_sha256,a.actual_stock_sha256);s,b,f,w,out,probe=check(*args)
 if a.operation=='preflight':
  need(a.blender is None and a.permit is None,'pure exact source preflight');print(json.dumps({'actualAcceptedNativePrimaryStockSHA256':a.actual_stock_sha256,'actualCurrentCompactSHA256':b['compactSHA256'],'nativeStarted':False}));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and H(a.blender)==STOCK,'explicit sole-root exact native one-shot')
 with open('/tmp/anuxeve-native.lock','a+') as l:
  try:fcntl.flock(l,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: native lane occupied')
  s,b,f,w,out,probe=check(*args);need(H(a.blender)==STOCK,'stock binary inside lane');out.mkdir();w.OUTPUT=out;stem=STEM+'.compact.f0282.matched-primary-after';rep=out/(stem+'.json');img=out/(stem+'.png');log=out/(stem+'.log')
  argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(f),'-P',str(probe),'--','--stock-sha256',a.actual_stock_sha256,'--binding-sha256',a.actual_binding_sha256,'--report',str(rep),'--output',str(img),'--execution','BOUNDED_REDBUD_C311L2_MATCHED_F282_PRIMARY_AFTER_ONLY']
  rc=w.run(argv,150,log,'beauty-redbud-c311-l2-matched-primary-after',rep)
  if rc==0:
   r=J(rep);need(r['sourceSHA256']==b['compactSHA256']==H(f) and r['actualPriorIndependentStockSHA256']==a.actual_stock_sha256 and r['actualCameraWitness']==s['actualExactRootCameraAndQualityBefore'] and r['actualMatchedOpticalQuality']==s['actualExactQualityBefore'] and r['actualOriginalBaselinePNGSHA256']==s['actualPriorNativeBeforePNGSHA256'] and r['sourceUnchanged'] and r['actualRendered'] and r['renderedFrame']==282 and r['pngSHA256']==H(img) and r['pngCriticalOnlyRGB8'],'actual matched native primary after proof')
  return rc
if __name__=='__main__':sys.exit(main())
