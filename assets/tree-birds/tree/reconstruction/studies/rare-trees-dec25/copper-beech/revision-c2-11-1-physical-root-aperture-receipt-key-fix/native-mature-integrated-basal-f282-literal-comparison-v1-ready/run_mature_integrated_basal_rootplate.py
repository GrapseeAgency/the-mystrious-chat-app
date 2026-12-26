#!/usr/bin/env python3
"""Only root-authorized distinct source crop; same existing native guard.
No native execution on preflight. If OIDN fails, preserve exact failure
and hold; never replace quality, source or crop with another render."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
Q=Path(__file__).resolve().parent;D=Q.parent
STEM='Copper-Beech-Cambial-Rootplate-C2-11-1-Physical-Root-Aperture-Receipt-Key-Fix'
TOKEN='ROOT_GRANTED_COPPER_C2111_MATURE_INTEGRATED_BASAL_F282_LITERAL_AFTER_ONLY'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
def H(p):
 assert p.is_file() and not p.is_symlink()
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def mod(p):
 s=importlib.util.spec_from_file_location('exact_'+p.stem,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def check(pin):
 source=Q/'ROOT-GEOMETRY-ONLY-DIAGNOSTIC-EXECUTION-PINS.json';assert H(source)==pin;z=J(source)
 assert H(Q/'ROOT-GEOMETRY-ONLY-DIAGNOSTIC-POLICY.json')==z['policySHA256'] and H(Q/'probe_mature_integrated_basal_rootplate.py')==z['probeSHA256'] and H(Path(__file__).resolve())==z['wrapperSHA256']
 p=J(Q/'ROOT-GEOMETRY-ONLY-DIAGNOSTIC-POLICY.json');assert p['actualOriginalOpticalArtNotClaimed'] and p['actualGeometryOnlyCPU8SamplesNoDenoising'] and p['actualOOMRetryProhibited'] and not p['nativeStarted']
 f=D/'compressed-portable-v1'/(STEM+'.portable.blend');s=D/'proof-native-physical-root-v11-1'/(STEM+'.compact.inspect.json');assert H(f)==p['actualCurrentC2111NativeCompactSHA256'] and H(s)==p['actualCurrentIndependentNativeStockSHA256'] and H(D/'SOURCE-CHECKPOINT-C2-11-1.json')==p['actualCurrentNativeSourceManifestSHA256']
 w=mod(D/'src/bounded_local_physical_root_entry.py');w.check();assert H(D/'src/bounded_local_physical_root_entry.py')==z['originalNativeGuardSHA256']
 witness=J(s);assert witness['actualAll23NewSourceWoodKeyHashesExact'] and len(witness['actualNativePhysicalRootDateWitnesses'])==8 and all(v['actualNewUnintendedNativeContactCountComparedToOldSource']==0 for v in witness['actualNativePhysicalRootDateWitnesses'])
 assert H(D/'src/PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json')==p['actualCurrentRootPhysicalPolicySHA256'] and H(D/'native-physical-root-stock-v11-1-ready/NATIVE-PHYSICAL-ROOT-PINS.json')==p['actualCurrentRootStockBindingSHA256']
 before=D/'proof-native-c2111-current-root-literal-geometry-v2'/(STEM+'.f0282.literal-root-geometry.json');assert H(before)==p['actualOriginalBeforeLiteralReceiptSHA256'] and H(before.with_suffix('.png'))==p['actualOriginalBeforeLiteralPNGSHA256']
 fixture=D/'next-basal-cambial-flare-native-source-survey-v1/MATURE-V3-F282-LITERAL-DIAGNOSTIC-FIXTURE.json';assert H(fixture)==p['actualMatureCandidateDiagnosticFixtureSHA256'];fj=J(fixture)
 csv=fixture.with_name(fj['actualCSVFileName']);assert H(csv)==fj['actualCSVSHA256']==p['actualMatureCandidateDiagnosticCSVSHA256'] and fj['actualWholeLifeHeldOtherSourceFrames']==[169,254]
 proof=fixture.with_name('ACTUAL-COPPER-BASAL-HOST-TRANSPORT-ALL-AGE-KEYS-V1.json');assert H(proof)==fj['actualExactHeldAllAgeProofSHA256']==p['actualExactMatureOnlyHeldWholeAgeProofSHA256']
 assert J(proof)['actualKeyGeometryHoldFrames']==[169,254] and J(proof)['actualOriginalSourceKeyProofs'][-1]['actualNewWholeWoodSHA256']==fj['actualTemporaryMatureCandidateF282WholeKeySHA256']
 out=D/'proof-native-c2111-mature-integrated-basal-f282-literal-comparison-v1';assert not out.exists() and not out.is_symlink()
 return p,f,w,out
def main():
 assert sys.flags.isolated and not sys.flags.optimize
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','one-diagnostic'));p.add_argument('--source-pins-sha256',required=True);p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args();v,f,w,out=check(a.source_pins_sha256)
 if a.operation=='preflight':
  assert a.blender is None and a.permit is None
  print(json.dumps({'actualCurrentNativeStockAndSourceBound':True,'actualSourceCropDimensions':v['actualCropNativePixelDimensions'],'nativeStarted':False}));return 0
 assert a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and H(a.blender)==STOCK
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: native lane occupied')
  v,f,w,out=check(a.source_pins_sha256);assert H(a.blender)==STOCK;out.mkdir();w.OUTPUT=out
  stem=STEM+'.f0282.mature-integrated-basal-literal-after';img=out/(stem+'.png');report=out/(stem+'.json');log=out/(stem+'.log')
  argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(f),'-P',str(Q/'probe_mature_integrated_basal_rootplate.py'),'--','--out',str(img),'--report',str(report),'--execution','BOUNDED_C2111_MATURE_INTEGRATED_BASAL_F282_LITERAL_AFTER_ONLY']
  rc=w.run(argv,150,log,'diagnostic-native-literal-root-geometry-no-denoise',report)
  if rc==0:
   j=J(report);assert j['actualTransientDiagnosticSceneNoSourceSaved'] and j['actualWholeLifecycleSourceHeld'] and j['actualOnlyMatureF282TemporarySourcePoseChanged'] and j['actualNotFullNativeTreeOrOriginalArtRender'] and j['actualNativeCropPixels']==v['actualCropNativePixelDimensions'] and H(img)==j['actualSafePNGSHA256'] and H(f)==v['actualCurrentC2111NativeCompactSHA256']
  return rc
if __name__=='__main__':sys.exit(main())
