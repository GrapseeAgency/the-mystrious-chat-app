#!/usr/bin/env python3
"""Explicit sole-lane exact current stock inspect; never render or save."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,re,sys
Q=Path(__file__).resolve().parent;D=Q.parent;slug=D.parent.name;bee=slug=='copper-beech'
TOKEN='ROOT_GRANTED_EXACT_TRUE_ROOT_STOCK_INSPECT_ONLY'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
EXPECT={'rising-sun-redbud': 'aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48'}
LOCAL='9b3111331ee908aa0c15bb24a14b73e478bc00c61a6d9432e5f3290dfe29b57a'
PROBE='ec2042d387c97ed0364bae49fa82fdcb2d32fc03da20e25dabc07b2db5645cbd'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def ok(h):return isinstance(h,str) and re.fullmatch('[0-9a-f]{64}',h) is not None
def check(pins):
 need(ok(pins),'explicit actual binding digest')
 ep=Q/'EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';need(H(ep)==EXPECT[slug],'exact current source expectation');e=J(ep)
 m=D/e['sourceManifestName'];s=J(m);guard=D/'src/bounded_native_entry.py'
 need(H(m)==e['sourceManifestSHA256'] and H(guard)==s['nativeGuardSHA256'] and H(D/'EXECUTION-PINS.json')==s['executionClosureSHA256'] and H(D/'src/DISTAL-HOST-SEAT-POLICY.json')==e['policySHA256'] and H(D.parent/'revision-c3-8-deformed-host-continuity/proof/FINAL-DEFORMED-HOST-SOURCE-CONTINUITY-CHECK.json')==e['sourceProofSHA256'] and H(D/'proof/COMBINED-ACTUAL-ROOT-COLLAR-SOURCE-CONTINUITY-TRIAL-V2.json')==e['actualRootContinuitySourceProofSHA256'] and H(D/'src/ROOT-PLATE-COLLAR-CONTINUITY-POLICY.json')==e['actualRootPolicySHA256'],'exact original author guard/source/collision policy')
 need(all(H(D/n)==v['sha256'] and (D/n).stat().st_size==v['bytes'] for n,v in s['files'].items()),'exact source manifest closure')
 need(H(Q/'prepare_local_true_root.py')==LOCAL and H(Q/'probe_true_root_stock.py')==PROBE,'exact local preparation and independent stock probe source')
 bind=Q/'NATIVE-TRUE-ROOT-PINS.json';need(H(bind)==pins,'exact current actual local binding');b=J(bind)
 need(b['edition']==D.name and b['sourceManifestSHA256']==e['sourceManifestSHA256'] and b['expectedStockSHA256']==EXPECT[slug] and b['sourceProofSHA256']==e['sourceProofSHA256'] and b['rootContinuitySourceProofSHA256']==e['actualRootContinuitySourceProofSHA256'] and b['sourceGuardSHA256']==s['nativeGuardSHA256'] and b['executionClosureSHA256']==s['executionClosureSHA256'] and b['stockBlenderSHA256']==STOCK and b['localHelperSHA256']==LOCAL and b['nativeProbeSHA256']==PROBE and b['wrapperSHA256']==H(Path(__file__).resolve()) and b['localOnlyNoOpaqueTransfer'] and not b['actualNativeReopenPerformed'],'exact new local source provenance, not overwrite')
 stem=e['nativeFileStem'];original=D/'deliver'/(stem+'.blend');au=D/'deliver'/(stem+'.author.json');gl=D/'deliver'/(stem+'.author.log');mr=D/'sanitized-v1'/(stem+'.metadata-only.json');pr=D/'compressed-portable-v1'/(stem+'.compression-only.json');raw=D/'sanitized-v1'/(stem+'.portable.blend');compact=D/'compressed-portable-v1'/(stem+'.portable.blend')
 need(H(original)==b['originalNativeSHA256'] and H(au)==b['actualAuthorReceiptSHA256'] and H(gl)==b['actualPrivateGuardLogSHA256'] and H(mr)==b['metadataOnlyReceiptSHA256'] and H(pr)==b['compressionOnlyReceiptSHA256'] and H(raw)==b['neutralRawSHA256'] and H(compact)==b['compactSHA256'] and compact.stat().st_size==b['compactBytes'],'all original and exact neutral local inputs retained')
 mm=J(mr);pp=J(pr)
 need(mm['sealedOriginalSHA256']==b['originalNativeSHA256'] and mm['candidateUncompressedNativeSHA256']==b['neutralRawSHA256'] and mm['bytesOutsideFieldUnchanged'] and mm['sameStockBLENDERSDNAAndBlockInventory'] and mm['knownLocalPathNeedlesAbsent'] and mm['originalPreserved'] and pp['metadataOnlyReceiptSHA256']==b['metadataOnlyReceiptSHA256'] and pp['neutralRawSHA256']==b['neutralRawSHA256'] and pp['compressedSHA256']==b['compactSHA256'] and pp['fullDecodedBytesEqualNeutralRaw'] and pp['localOnlyNoPartsOrUpload'],'exact only transient UI field neutralization and lossless native compression proof')
 prev=D.parent/'revision-c3-8-deformed-host-continuity';ip=prev/'proof-native-deformed/Rising-Sun-Redbud-Cambial-Rootplate-C3-8-Deformed-Host-Continuity.compact.inspect.json';need(H(ip)==e['actualPriorC38NativeStockSHA256'],'exact previous actual native root and distal stock evidence')
 spec=importlib.util.spec_from_file_location('exact_deformed_host_author_guard',guard);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);w.pin_all();need(w.STOCK==STOCK and w.PINS==s['executionClosureSHA256'],'same original author child seccomp/resource guard')
 out=D/'proof-native-true-root';need(out.is_dir() and not out.is_symlink() and not any(out.iterdir()),'fresh local inspect output only, no retry or overwrite')
 return e,b,compact,w,out
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','inspect'));p.add_argument('--pins-sha256',required=True);p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args()
 e,b,scene,w,out=check(a.pins_sha256)
 if a.operation=='preflight':
  need(a.blender is None and a.permit is None,'pure bound input preflight, no native');print(json.dumps({'exactLocalBinding':a.pins_sha256,'compactSHA256':b['compactSHA256'],'exactOriginalGuardAndSource':True,'nativeStarted':False}));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and H(a.blender)==STOCK,'explicit root sole-lane stock inspect and stock binary only')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  e,b,scene,w,out=check(a.pins_sha256);need(H(a.blender)==STOCK,'exact binary held inside native lane')
  report=out/(e['nativeFileStem']+'.compact.inspect.json');log=out/(e['nativeFileStem']+'.compact.inspect.log')
  argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),'-P',str(Q/'probe_true_root_stock.py'),'--','--pins-sha256',a.pins_sha256,'--report',str(report),'--execution','BOUNDED_EXACT_TRUE_ROOT_STOCK_INSPECT_ONLY']
  w.OUTPUT=out;rc=w.run(argv,165,log,'inspect-true-root-neutral',report)
  if rc==0:
   m=J(report);q=m['actualSelectedNativeContactFrames'];s=e['juvenileNativeSupplement']
   need(m['sourceSHA256']==b['compactSHA256'] and m['actualBindingSHA256']==a.pins_sha256 and m['nativeLoaded'] and m['sourceUnchanged'] and not m['nativeRendered'] and m['actualAllCorrectedNativeSourceDecksExact'] and m['actualIndependentSourceDateCollisionProofSHA256']==e['sourceProofSHA256'] and H(scene)==b['compactSHA256'],'actual new physical source reopened exact; no render')
   need(m['actualWoodStoredDeck']['actualStoredCoordinateHashesExact'] and m['actualWoodStoredDeck']['actualNativeLinearShapeClockExact'] and len(m['actualAllCorrectedNativeOrganDecks'])==len(e['expectedOrgansByGroup']) and all(v['actualStoredCoordinateHashesExact'] and v['actualAllOriginalScalarAndOwnerFieldsExact'] and v['actualRealRotatedStationAttitudeExact'] for v in m['actualAllCorrectedNativeOrganDecks']) and sum(bool(v.get('actualFrozenReleaseAndGradeExact')) for v in m['actualAllCorrectedNativeOrganDecks'])==len(e['sourceAllDetachedGroupReleaseAndGradeHashes']),'actual every source geometry, organ and detachment deck')
   need([v['frame'] for v in q]==[132,161,193,282] and q[-1]['actualSelectedCapCentresInsideMeasuredAssignedNativeHostRing']==(490 if bee else 265) and all(v['actualClosedOrientationAndNoZeroFaces'] and v['actualSelectedCapOutsideBeyondFloat32Tolerance']==0 for v in q) and len(q[-1]['actualPreservedRootAndFineSharedCollarWitnesses'])==2 and len(m['actualStoredLocalCambialWitnesses'])==2,'actual selected physical native host contact and exact older shared roots/forks')
   need(m['actualNewJuvenileStoredProof']['actualNewIndividualLeafRows']==s['newJuvenileGroup']['pointCount'] and m['actualNewJuvenileStoredProof']['actualNativeNewSharedOriginalNurseryMesh'] and [v['frame'] for v in m['actualNewJuvenileInstanceFrames']]==s['nativeJuvenileInspectFrames'] and {v['frame'] for v in m['actualNativeLeafFoldFrameWitnesses']}=={51,282,470,651} and all(v['actualCorrectOpenOrPreservedCurl'] for v in m['actualNativeLeafFoldFrameWitnesses']),'actual native chronological juvenile tissue and original leaf folding')
   roots=q[-1]['actualAllFourNativeRootCollarSurfaceWitnesses'];need(m['actualIndependentRootCollarSourceProofSHA256']==e['actualRootContinuitySourceProofSHA256'] and {r['axis'] for r in roots}=={'root/00','root/01','root/02','root/03'} and sum(r['actualNativeProximalRootIndexedVertices'] for r in roots)==1016 and all(r['actualUnintendedNativeLocalNonadjacentTriangleIntersections']==0 and r['actualOriginalTerminalRootTopRelativeGroundM']<0. and r['actualNativeHostSeamDihedralDegrees']['median']<r['previousExactSourceHostSeamDihedralDegrees']['median'] for r in roots),'actual all four root physical native surface witnesses and no intersections, not optical acceptance')
   if bee:need(len(m['actualJuvenileRetainedDonors'])==6 and m['actualSelectiveJuvenileNativeInstanceProof']['actualRealSurvivingNativeBlades']==s['actualYoungSpraySubsets']['sourceF267ExpectedRealBlades'] and [v['frame'] for v in m['actualAdultRetainedNativeDates']]==[470,583,651],'actual retained original sized plant leaf tissue, juvenile and adult')
   else:need(m['actualCorrectedLocalAxialBarkFieldSHA256']==e['newActualBarkAxisField']['sha256'] and m['actualCorrectedPairedFruitFlowerNodes']==99 and len(m['actualCultivarMatureNativeMaterial'])==4 and all(v['actualAllNativeSourceKeyValuesAndWiringExact'] for v in m['actualCultivarMatureNativeMaterial']),'actual corrected real bark orientation, preserved real fruit/flower nodes and native mature cultivar pigment')
  return rc
if __name__=='__main__':sys.exit(main())
