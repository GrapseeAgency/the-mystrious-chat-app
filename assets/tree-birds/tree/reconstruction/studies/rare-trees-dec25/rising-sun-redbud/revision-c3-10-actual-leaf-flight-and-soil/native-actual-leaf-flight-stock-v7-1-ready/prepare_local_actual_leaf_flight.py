#!/usr/bin/env python3
"""Pure local exact neutral native source binding for newly corrected wood/tissue.
Reuses the previous proven metadata-only stock format and hard byte limits.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,shutil,sys
Q=Path(__file__).resolve().parent;D=Q.parent;slug=D.parent.name;bee=slug=='copper-beech';PARENT=D.parent/'revision-c3-9-true-root-collar-continuity';STEM='Rising-Sun-Redbud-Cambial-Rootplate-C3-10-Actual-Leaf-Flight-And-Soil';SOURCE='b59c0a45708fa12cf0171cc812593fb2eb14c95ac0ca9365f3d0c6758b3bd80a';LEAF='4c166646a1bf778df4f02f2f69bb4391949a5f2d9f597ea842302f893b3814b3';PROFILES='a3a6777e81814cc7186e795ec7134f5c2b0931b3436bc325f809926a3eb10057'
P=D.parent/('revision-c2-6-juvenile-node-coverage' if bee else 'revision-c3-7-cultivar-lamina-pigment')
OLD=P/'native-juvenile-stock-v4'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
EXPECTED={'rising-sun-redbud':'aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48'}
TOKEN='ROOT_GRANTED_REDBUD_C310_ACTUAL_LEAF_FLIGHT_LOCAL_PORTABLE_ONLY'
def need(c,m):
 if not c:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def params():
 need(D.name=='revision-c3-10-actual-leaf-flight-and-soil' and not bee,'exact additive Redbud source')
 e=PARENT/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';need(sha(e)==EXPECTED[slug],'exact current parent physical root source expectation')
 x=J(e);x['sourceManifestName']='SOURCE-CHECKPOINT-C3-10.json';x['sourceManifestSHA256']=SOURCE;x['nativeFileStem']=STEM;m=D/x['sourceManifestName'];j=J(m)
 need(sha(m)==SOURCE and sha(D/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json')==LEAF and sha(D/'src/VERIFIED-REDBUD-LEAF-CONTACT-PROFILES.json')==PROFILES and sha(D/'src/DISTAL-HOST-SEAT-POLICY.json')==x['policySHA256'] and sha(D/'src/ROOT-PLATE-COLLAR-CONTINUITY-POLICY.json')==x['actualRootPolicySHA256'] and sha(D/'src/bounded_native_entry.py')==j['nativeGuardSHA256'] and sha(D/'EXECUTION-PINS.json')==j['executionClosureSHA256'],'exact sealed new source and unchanged old root/wood source')
 need(sha(PARENT/'SOURCE-CHECKPOINT-C3-9.json')=='3a22dcce626c0221b24fc1363b8af7b19b244a16fa43c291f0a5d0947f15c8e4' and sha(PARENT/'proof-native-true-root/Rising-Sun-Redbud-Cambial-Rootplate-C3-9-True-Root-Collar-Continuity.compact.inspect.json')=='dce8ca3aa1c476b5b6b09c8357f3de723ab2bbc13cd7e283b42d4b5176c1d0f7','actual parent independent native root/source proof retained')
 need(all(sha(D/n)==v['sha256'] and (D/n).stat().st_size==v['bytes'] for n,v in j['files'].items()),'every exact source member including readable physical profile fixtures')
 p=OLD/'prepare_local_seasonal.py';need(sha(p)=='49ce7f0b4b9dd31dbe620b24df733de30cf3c545e58ef2a0e54894be60e738c1','old exact proven SDNA parser/packer source')
 spec=importlib.util.spec_from_file_location('exact_stock_local_metadata',p);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 need(w.z.__version__=='0.25.0' and w.STOCK==STOCK,'same pinned stock codec');return x,j,w
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke exact codec Python -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','materialize'));p.add_argument('--permit',choices=(TOKEN,));p.add_argument('--source-sha256');p.add_argument('--author-sha256');p.add_argument('--private-guard-sha256');a=p.parse_args()
 e,j,w=params();N=e['nativeFileStem']
 if a.operation=='preflight':
  need(all(v is None for k,v in vars(a).items() if k!='operation'),'pure source preflight')
  print(json.dumps({'exactSourcePinsMatched':True,'candidate':N,'expectedStockSHA256':EXPECTED[slug],'codec':w.z.__version__,'nativeStarted':False},sort_keys=True));return
 need(a.permit==TOKEN and all(w.valid(x) for x in (a.source_sha256,a.author_sha256,a.private_guard_sha256)),'actual native author and explicit local-only materialization permit')
 root=D/'deliver';orig=root/(N+'.blend');author=root/(N+'.author.json');log=root/(N+'.author.log')
 old,ar,au=w.read(orig),w.read(author,w.MIB),w.read(log,8*w.MIB)
 need(w.sha(old)==a.source_sha256 and w.sha(ar)==a.author_sha256 and w.sha(au)==a.private_guard_sha256,'actual immutable source author and guard pins')
 A=json.loads(ar);first,last=json.loads(au.splitlines()[0]),json.loads(au.splitlines()[-1]);model=A['model'];m=model['distalMeasuredHostContinuity']
 need(A['species']==slug and A['blenderVersion']=='4.3.2' and A['nativeSceneSHA256']==a.source_sha256 and A['nativeSceneBytes']==len(old) and A['hostIndependentAssetFiles']==0 and A['framesAuthored']==672 and A['authoredClockFPS']==24 and A['executedBeautyFrames']==0,'actual exact current source author')
 need(model['axisCount']==e['expectedAxisCount'] and model['woodVertices']==e['expectedWoodVertices'] and model['woodPolygons']==e['expectedWoodPolygons'] and model['cambialSharedVertexGraftCount']==e['expectedOriginalSharedGrafts'] and model['woodKeyFrames']==e['expectedWoodDates'] and model['groups']==e['expectedOrgansByGroup'] and model['organStationCount']==sum(e['expectedOrgansByGroup'].values()),'exact original indexed topology and group identities')
 vr=model['actualRootPlateCollarSourceContinuity']
 need(vr['all35ActualRootSourceHashesExact'] and vr['allFourOriginalPrimaryRootCollarsPhysicallyRefined'] and vr['actualOriginalRootAndProximalVertexScope']==1016 and vr['allOriginalOtherWoodVerticesExact']==98490 and vr['allOriginalOuterRootAndTrunkGeometryExact'] and vr['actualMaturityRadiusGate']==.45 and vr['actualOriginalRootCameraExact'] and vr['actualOriginalRootCameraNewGeometryProjectionNDC']==e['actualOriginalRootCameraNewGeometrySourceProjectionNDC'] and vr['actualMatureAllFourLocalNoNewIntersectionAndNoPriorCrossings'] and vr['actualRootSourceProofSHA256']==e['actualRootContinuitySourceProofSHA256'] and vr['allOriginalOrganSeatOwnersAndClocksExact'],'actual new exact rooted cambial source and prior geometry preserved')
 need(model['newLocalBarkAxisField']['nativeFloat32SHA256']==e['newActualBarkAxisField']['sha256'],'actual new root local axial bark field exact')
 need(A['cameraWitness']==e['previousExactCameraWitness'] and model['rootPlateCameraSourceWitness']==e['previousExactRootCameraWitness'],'original exact camera/source pose witness')
 pol=J(D/'src/DISTAL-HOST-SEAT-POLICY.json')
 need(m['rigorousOldDetachedAxesCorrected']==len(pol['selectedStrictDetachedAxes']) and m['allOldRootTrunkScaffoldCoordinatesExactAtDistalStage'] and m['allOtherRootTrunkScaffoldCoordinatesExactAfterProximalRootCorrection'] and m['allSourceDatesCollisionAuditExact'] and m['allParentChildSourceClocksAndDimensionsRetained'] and m['actualStationSourceUsesMeasuredCorrectedPhysicalHostRing'],'actual new authored proof-gated geometry/source')
 if bee:need(m['allExactPhysicallyCorrectedSourceStationReleaseDeckHashesMatched'] and m['allActualCopperDetachedGroupReleaseAnchorsFrozen']=={k:v['actualRows'] for k,v in e['sourceAllDetachedGroupReleaseAndGradeHashes'].items()},'actual all corrected source station/release equality')
 else:need(m['allExactPhysicallyCorrectedSourceStationDeckHashesMatched'] and m['allExactPhysicallyCorrectedSourceReleaseDeckHashesMatched'],'actual all corrected station/release equality')
 leaf=J(D/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json');actual=model['actualDirectLeafReleaseMassAndSoilContinuity'];need(set(actual)==set(leaf['actualAllOriginalDirectLeafSourceActorTransfers']) and sum(x['actualOriginalSameDirectLeafActorRows'] for x in actual.values())==14870,'actual same direct existing leaf actor identities and count')
 for g,v in actual.items():
  ex=leaf['actualAllOriginalDirectLeafSourceActorTransfers'][g];need(v['actualSourceFieldsSHA256']==ex['actualSourceFieldsSHA256'] and v['actualOnlyMeasuredShortGroundLifetimeRowsExtended']==ex['actualOnlyMeasuredShortGroundLifetimeRowsExtended'] and v['actualOldEndFramesAllOtherRowsExact'] and v['actualSameBladeFrozenOldVisibleDimensionsUntilContact'] and v['actualAttachedOriginalLivingSourceSizeAndPhenologyUnmodified'] and v['actualSoilSourceFoldAndSettleContact']['actualExactReadOnlyProvenContactProfileUsed'],'actual exact new source original direct leaf and physical contact source fields')
 need(first['kind']=='author' and first['pinManifestSHA256']==j['executionClosureSHA256'] and first['binarySHA256']==STOCK and first['asAndProcessRssUpperBoundBytes']==5*w.GIB//2 and first['fileCapBytes']==w.FILE_LIMIT and first['wallBudgetSec']==260 and len(set(first['CPUs']))==2 and first['network']=='mandatory child unprivileged seccomp; no fallback' and last['exit']==0 and last['outputExists'] and 0<last['wallSeconds']<=265,'same actual full author guard')
 need(0<A['runtimeSeconds']<=last['wallSeconds']+1 and 0<A['processRssPeakKiB']<=5*w.GIB//2//1024 and not any(k in ar for k in w.PATHS),'actual safe author provenance')
 rd=D/'sanitized-v1';cd=D/'compressed-portable-v1';out=D/'proof-native-actual-leaf-flight-v7';bind=Q/'NATIVE-ACTUAL-LEAF-FLIGHT-PINS.json'
 need(all(not x.exists() and not x.is_symlink() for x in (rd,cd,out,bind)),'fresh exact local materialization only')
 _,_,rawsize=w.seek_rows(old);available=next(int(x.split()[1])*1024 for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'))
 need(available>=5*w.GIB and shutil.disk_usage(D).free>600*w.MIB+rawsize+w.FILE_LIMIT,'original local-only resource guard')
 raw,rows=w.unpack(old);clean,changes,count=w.strip(raw,slug,D.name);compact,seek=w.pack(clean)
 rd.mkdir();cd.mkdir();out.mkdir();rawp=rd/(N+'.portable.blend');cp=cd/(N+'.portable.blend');mr=rd/(N+'.metadata-only.json');pr=cd/(N+'.compression-only.json')
 w.write_new(rawp,clean);w.write_new(cp,compact);dec,rs=w.unpack(w.read(cp),len(clean));need(dec==clean and rs==seek and w.read(rawp,w.RAW_LIMIT)==clean,'exact original neutral raw complete decoded equality')
 mm={'sourceManifestSHA256':e['sourceManifestSHA256'],'sealedOriginalSHA256':a.source_sha256,'originalDecodedSHA256':w.sha(raw),'candidateUncompressedNativeSHA256':w.sha(clean),'candidateBytes':len(clean),'changes':changes,'changedByteCount':count,'bytesOutsideFieldUnchanged':True,'sameStockBLENDERSDNAAndBlockInventory':True,'knownLocalPathNeedlesAbsent':True,'actualAuthorReceiptSHA256':a.author_sha256,'originalPreserved':True,'nativeReopenPerformed':False}
 w.write_new(mr,w.blob(mm));pp={'format':'stock Blender-native one ZSTD frame + stock seek table','codec':'zstandard 0.25.0 level12 checksum/content size','sourceManifestSHA256':e['sourceManifestSHA256'],'metadataOnlyReceiptSHA256':sha(mr),'originalNativeSHA256':a.source_sha256,'neutralRawSHA256':w.sha(clean),'neutralRawBytes':len(clean),'compressedSHA256':w.sha(compact),'compressedBytes':len(compact),'fullDecodedBytesEqualNeutralRaw':True,'seekRows':seek,'nativeReopenPerformed':False,'localOnlyNoPartsOrUpload':True};w.write_new(pr,w.blob(pp))
 bind0={'edition':D.name,'sourceManifestSHA256':e['sourceManifestSHA256'],'expectedStockSHA256':EXPECTED[slug],'sourceProofSHA256':e['sourceProofSHA256'],'rootContinuitySourceProofSHA256':e['actualRootContinuitySourceProofSHA256'],'sourceGuardSHA256':j['nativeGuardSHA256'],'executionClosureSHA256':j['executionClosureSHA256'],'originalNativeSHA256':a.source_sha256,'actualAuthorReceiptSHA256':a.author_sha256,'actualPrivateGuardLogSHA256':a.private_guard_sha256,'stockBlenderSHA256':STOCK,'metadataOnlyReceiptSHA256':sha(mr),'compressionOnlyReceiptSHA256':sha(pr),'neutralRawSHA256':w.sha(clean),'compactSHA256':w.sha(compact),'compactBytes':len(compact),'localOnlyNoOpaqueTransfer':True,'actualNativeReopenPerformed':False,'localHelperSHA256':sha(Path(__file__).resolve()),'nativeProbeSHA256':sha(Q/'probe_actual_leaf_flight_stock.py'),'wrapperSHA256':sha(Q/'run_actual_leaf_flight_stock.py'),'newActualLeafFlightExpectationSHA256':LEAF,'newActualExactContactProfileManifestSHA256':PROFILES}
 need(sha(orig)==a.source_sha256 and sha(author)==a.author_sha256 and sha(log)==a.private_guard_sha256,'original actual native author untouched')
 w.write_new(bind,w.blob(bind0));pub={'publicationBase':J(D/'C3-10-PUBLICATION.json')['publicationBase'],'sourceManifestSHA256':e['sourceManifestSHA256'],'actualPrivateOriginalNativeSHA256':a.source_sha256,'localCompactSHA256':w.sha(compact),'binaryAndPrivateLogExcluded':True,'files':{p.relative_to(D).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p)} for p in (author,mr,pr,bind)}};w.write_new(Q/'LOCAL-ACTUAL-LEAF-FLIGHT-READABLE-PUBLICATION.json',w.blob(pub))
 print(json.dumps({'bindingSHA256':sha(bind),'compactSHA256':w.sha(compact),'compactBytes':len(compact),'neutralRawSHA256':w.sha(clean),'localReadableManifestSHA256':sha(Q/'LOCAL-ACTUAL-LEAF-FLIGHT-READABLE-PUBLICATION.json'),'noNativeLaunchOrUpload':True},sort_keys=True))
if __name__=='__main__':main()
