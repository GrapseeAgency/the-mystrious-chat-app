#!/usr/bin/env python3
"""Actual parent-only one exact Redbud direct-leaf flight stock proof.
Original source, same caps, no rendering or scene saving; pure local
preflight verifies neutral metadata and original exact native source.
"""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,re,sys
Q=Path(__file__).resolve().parent;D=Q.parent;STEM='Rising-Sun-Redbud-Cambial-Rootplate-C3-11-Primary-Cambial-Material-Continuity';TOKEN='ROOT_GRANTED_REDBUD_C311_PRIMARY_MATERIAL_STOCK_INSPECT_ONLY';STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';SOURCE='ed225ae4e17d22a88a305592af67171487f0d6b0c24a8ddf777d1a3c7d973ec3';LEAF='43cd8ca9d2807e46e630adac6c80d8c68ec96bd012c726bd41b76f4d03b6419b';PROFILES='be7a4bd9fe8c0fd3f0a6c567231605a73ad88caefba3b27b4c5884766b3ad461';CREST='c3ee32fe930ec1a58ebaaf418dcc3bfaeff1be41041ac293e4049f39e06604d5';LEAF_PARENT=D.parent/'revision-c3-10-1-aperture-root-crest';PRIMARY='768c1fc87b71acfc9960bc76fddc2119c4598ca006d1f4f8595f720f7b1290cb';CONTRACT='c1c3d55b28cfbc1bcf5c84f69c69e6b9f583fd9830994dde7c1276187bd15c4f'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def mod(p):
 s=importlib.util.spec_from_file_location('exact_'+p.stem,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def check(pin):
 need(isinstance(pin,str) and re.fullmatch('[0-9a-f]{64}',pin) is not None,'explicit exact actual binding SHA')
 prep=mod(Q/'prepare_local_primary_material.py');_,source,_=prep.params();need(H(D/'SOURCE-CHECKPOINT-C3-11.json')==SOURCE and H(D/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json')==LEAF and H(D/'src/VERIFIED-REDBUD-LEAF-CONTACT-PROFILES.json')==PROFILES,'exact source proof and readable numeric profile closure')
 bind=Q/'NATIVE-PRIMARY-MATERIAL-PINS.json';need(H(bind)==pin,'actual exact neutral local source binding');b=J(bind)
 need(b['edition']==D.name and b['sourceManifestSHA256']==SOURCE and b['newActualLeafFlightExpectationSHA256']==LEAF and b['newActualExactContactProfileManifestSHA256']==PROFILES and b['sourceGuardSHA256']==source['nativeGuardSHA256'] and b['executionClosureSHA256']==source['executionClosureSHA256'] and b['stockBlenderSHA256']==STOCK and b['localHelperSHA256']==H(Q/'prepare_local_primary_material.py') and b['nativeProbeSHA256']==H(Q/'probe_primary_material_stock.py') and b['wrapperSHA256']==H(Path(__file__).resolve()) and b['localOnlyNoOpaqueTransfer'] and not b['actualNativeReopenPerformed'],'exact new source local metallic no upload proof binding')
 need(b['actualPrimaryMaterialPolicySHA256']==PRIMARY and b['actualBundledPrimaryHelperContractSHA256']==CONTRACT and H(D/'src/PRIMARY-CAMBIAL-MATERIAL-POLICY.json')==PRIMARY and H(Q/'ACTUAL-C311-BUNDLED-HELPER-CONTRACT.json')==CONTRACT,'actual exact current measured primary material and independent contract');need(b['actualRootCrestPolicySHA256']==CREST and H(D/'src/ROOT03-EXPOSED-CREST-POLICY.json')==CREST and H(LEAF_PARENT/'proof-native-aperture-root-crest-v1/Rising-Sun-Redbud-Cambial-Rootplate-C3-10-1-Aperture-Root-Crest.compact.inspect.json')==b['actualPriorC3101StockSHA256'],'exact prior actual native C3.10 continuation and current physical root crest source')
 raw=D/'sanitized-v1'/(STEM+'.portable.blend');file=D/'compressed-portable-v1'/(STEM+'.portable.blend');orig=D/'deliver'/(STEM+'.blend');author=D/'deliver'/(STEM+'.author.json');log=D/'deliver'/(STEM+'.author.log');mr=D/'sanitized-v1'/(STEM+'.metadata-only.json');pr=D/'compressed-portable-v1'/(STEM+'.compression-only.json')
 need(H(raw)==b['neutralRawSHA256'] and H(file)==b['compactSHA256'] and file.stat().st_size==b['compactBytes'] and H(orig)==b['originalNativeSHA256'] and H(author)==b['actualAuthorReceiptSHA256'] and H(log)==b['actualPrivateGuardLogSHA256'] and H(mr)==b['metadataOnlyReceiptSHA256'] and H(pr)==b['compressionOnlyReceiptSHA256'],'actual original/metadata-only, exact compressed decode receipts together')
 m=J(mr);q=J(pr);need(m['bytesOutsideFieldUnchanged'] and m['sameStockBLENDERSDNAAndBlockInventory'] and m['knownLocalPathNeedlesAbsent'] and m['originalPreserved'] and m['candidateUncompressedNativeSHA256']==b['neutralRawSHA256'] and q['fullDecodedBytesEqualNeutralRaw'] and q['localOnlyNoPartsOrUpload'] and q['neutralRawSHA256']==b['neutralRawSHA256'] and q['compressedSHA256']==b['compactSHA256'],'no authored source geometry or original file changed')
 w=mod(D/'src/bounded_native_entry.py');w.pin_all();need(w.STOCK==STOCK and w.PINS==source['executionClosureSHA256'],'same exact stock native guard')
 out=D/'proof-native-primary-material-v1';need(out.is_dir() and not out.is_symlink() and not any(out.iterdir()),'fresh only actual independent stock output')
 return b,file,w,out

def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke exact local codec Python -I -B');p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','inspect'));p.add_argument('--pins-sha256',required=True);p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args();b,file,w,out=check(a.pins_sha256)
 if a.operation=='preflight':
  need(a.blender is None and a.permit is None,'pure local stock source preflight only');print(json.dumps({'actualBindingSHA256':a.pins_sha256,'actualCompactSHA256':b['compactSHA256'],'exactSourceClosureVerified':True,'nativeStarted':False}));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and H(a.blender)==STOCK,'explicit sole root native lane permit and actual exact pinned binary')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: native lane occupied')
  b,file,w,out=check(a.pins_sha256);need(H(a.blender)==STOCK,'same exact binary inside native lane');report=out/(STEM+'.compact.inspect.json');log=out/(STEM+'.compact.inspect.log');w.OUTPUT=out
  argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(file),'-P',str(Q/'probe_primary_material_stock.py'),'--','--pins-sha256',a.pins_sha256,'--report',str(report),'--execution','BOUNDED_EXACT_REDBUD_C311_PRIMARY_MATERIAL_STOCK_INSPECT_ONLY']
  rc=w.run(argv,165,log,'inspect-native-original-redbud-primary-cambial-material',report)
  if rc==0:
   z=J(report);need(z['sourceSHA256']==b['compactSHA256'] and z['actualBindingSHA256']==a.pins_sha256 and z['nativeLoaded'] and z['sourceUnchanged'] and not z['nativeRendered'] and z['actualSourceNativeLeafContinuityVerified'] and H(file)==b['compactSHA256'],'actual exact independently reopened current native source')
   need(z['actualNativePrimaryMaterialStoredDeckVerified'] and z['actualNativeOriginalRootSourceInheritedParentStock'] and z['actualOldExactNativeSoilAllTriangleGeometry'] and sum(x['actualRows'] for x in z['actualNativeOriginalActors'].values())==14870 and len(z['actualNativeLivingPhysicalMaterialSamples'])==4 and all(x['actualPhysicalRadialInsideNativeMarginM']>1e-6 for x in z['actualNativeLivingPhysicalMaterialSamples']) and len(z['actualSelectedSameLeafNativeFlightGroundEvidence'])==1 and z['actualSelectedSameLeafNativeFlightGroundEvidence'][0]['actualNativeOriginalTerrainVertexRays']==290,'actual live original native primary material, same leaf launch and true soil; not optical acceptance')
  return rc
if __name__=='__main__':sys.exit(main())
