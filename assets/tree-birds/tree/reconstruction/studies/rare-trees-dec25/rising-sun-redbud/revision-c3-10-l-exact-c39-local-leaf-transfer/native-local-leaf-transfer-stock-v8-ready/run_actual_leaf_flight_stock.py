#!/usr/bin/env python3
"""Actual parent-only one exact Redbud direct-leaf flight stock proof.
Original source, same caps, no rendering or scene saving; pure local
preflight verifies neutral metadata and original exact native source.
"""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,re,sys
Q=Path(__file__).resolve().parent;D=Q.parent;STEM='Rising-Sun-Redbud-Cambial-Rootplate-C3-10-L-Exact-C39-Local-Leaf-Transfer';TOKEN='ROOT_GRANTED_REDBUD_C310L_EXACT_LOCAL_LEAF_STOCK_INSPECT_ONLY';STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';SOURCE='098090b37343a1865ea6fd2b89fb5052febfe1cc802bc7d442a459d3313e16ba';LEAF='4c166646a1bf778df4f02f2f69bb4391949a5f2d9f597ea842302f893b3814b3';PROFILES='a3a6777e81814cc7186e795ec7134f5c2b0931b3436bc325f809926a3eb10057'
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
 prep=mod(Q/'prepare_local_actual_leaf_flight.py');_,source,_=prep.params();need(H(D/'SOURCE-CHECKPOINT-C3-10-L.json')==SOURCE and H(D/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json')==LEAF and H((D.parent/'revision-c3-10-actual-leaf-flight-and-soil/src/VERIFIED-REDBUD-LEAF-CONTACT-PROFILES.json'))==PROFILES,'exact source proof and readable numeric profile closure')
 bind=Q/'NATIVE-ACTUAL-LEAF-FLIGHT-PINS.json';need(H(bind)==pin,'actual exact neutral local source binding');b=J(bind)
 need(b['edition']==D.name and b['sourceManifestSHA256']==SOURCE and b['newActualLeafFlightExpectationSHA256']==LEAF and b['newActualExactContactProfileManifestSHA256']==PROFILES and b['sourceGuardSHA256']==source['nativeGuardSHA256'] and b['executionClosureSHA256']==source['executionClosureSHA256'] and b['stockBlenderSHA256']==STOCK and b['localHelperSHA256']==H(Q/'prepare_local_actual_leaf_flight.py') and b['nativeProbeSHA256']==H(Q/'probe_actual_leaf_flight_stock.py') and b['wrapperSHA256']==H(Path(__file__).resolve()) and b['localOnlyNoOpaqueTransfer'] and not b['actualNativeReopenPerformed'],'exact new source local metallic no upload proof binding')
 raw=D/'sanitized-v1'/(STEM+'.portable.blend');file=D/'compressed-portable-v1'/(STEM+'.portable.blend');orig=D/'deliver'/(STEM+'.blend');author=D/'deliver'/(STEM+'.author.json');log=D/'deliver'/(STEM+'.author.log');mr=D/'sanitized-v1'/(STEM+'.metadata-only.json');pr=D/'compressed-portable-v1'/(STEM+'.compression-only.json')
 need(H(raw)==b['neutralRawSHA256'] and H(file)==b['compactSHA256'] and file.stat().st_size==b['compactBytes'] and H(orig)==b['originalNativeSHA256'] and H(author)==b['actualAuthorReceiptSHA256'] and H(log)==b['actualPrivateGuardLogSHA256'] and H(mr)==b['metadataOnlyReceiptSHA256'] and H(pr)==b['compressionOnlyReceiptSHA256'],'actual original/metadata-only, exact compressed decode receipts together')
 m=J(mr);q=J(pr);need(m['bytesOutsideFieldUnchanged'] and m['sameStockBLENDERSDNAAndBlockInventory'] and m['knownLocalPathNeedlesAbsent'] and m['originalPreserved'] and m['candidateUncompressedNativeSHA256']==b['neutralRawSHA256'] and q['fullDecodedBytesEqualNeutralRaw'] and q['localOnlyNoPartsOrUpload'] and q['neutralRawSHA256']==b['neutralRawSHA256'] and q['compressedSHA256']==b['compactSHA256'],'no authored source geometry or original file changed')
 w=mod(D/'src/bounded_local_leaf_patch_entry.py');w.check();need(w.STOCK==STOCK and w.PINS==source['executionClosureSHA256'],'same exact stock native guard')
 out=D/'proof-native-local-leaf-transfer-v8';need(out.is_dir() and not out.is_symlink() and not any(out.iterdir()),'fresh only actual independent stock output')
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
  argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(file),'-P',str(Q/'probe_actual_leaf_flight_stock.py'),'--','--pins-sha256',a.pins_sha256,'--report',str(report),'--execution','BOUNDED_EXACT_REDBUD_C310L_LOCAL_LEAF_STOCK_INSPECT_ONLY']
  rc=w.run(argv,165,log,'inspect-native-exact-composable-redbud-leaf-flight-and-soil-rays',report)
  if rc==0:
   z=J(report);need(z['sourceSHA256']==b['compactSHA256'] and z['actualBindingSHA256']==a.pins_sha256 and z['nativeLoaded'] and z['sourceUnchanged'] and not z['nativeRendered'] and z['actualSourceNativeLeafContinuityVerified'] and z['actualAllOriginalNativeSourceInventoryIndependentlyReconstructedSHA256']==b['actualOriginalSourceInventorySHA256'] and H(file)==b['compactSHA256'],'actual exact independently reopened current native source')
   need(z['actualOldExactNativeSoilAllTriangleGeometry'] and sum(x['actualRows'] for x in z['actualNativeOriginalActors'].values())==14870 and [x['actualGroup'] for x in z['actualSelectedSameLeafNativeFlightGroundEvidence']]==['young heart','adult leaf 2'] and all(x['actualNativeOriginalTerrainVertexRays']==290 and -.00035<=x['actualNativeMinimumVertexSoilClearanceM']<.0015 for x in z['actualSelectedSameLeafNativeFlightGroundEvidence']),'actual real same leaf air continuity and native mesh contact for measured old short young and adult fall defect')
  return rc
if __name__=='__main__':sys.exit(main())
