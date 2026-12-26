#!/usr/bin/env python3
"""Pure local exact neutral native source binding for newly corrected wood/tissue.
Reuses the previous proven metadata-only stock format and hard byte limits.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,shutil,sys
Q=Path(__file__).resolve().parent;D=Q.parent;slug=D.parent.name;bee=slug=='copper-beech';PARENT=D.parent/'revision-c2-8-1-true-host-wind-agefill-lineage-fix';ANNUAL_PARENT=D.parent/'revision-c2-9-persistent-spray-wood-node-leaves';STEM='Copper-Beech-Cambial-Rootplate-C2-10-Actual-Leaf-Release-Continuity';SOURCE='25b5305db58ac9d8b8e48a49557f371432589354512c43a0f58c96dc09577512';ANNUAL='4edf538a988769b04c262354229cf0e379ea8ee3f96c7a7f131d8febe2f8a5a5';TRANSFER='c850d48a7fab0cb9fb4cf425af3abe9344c5b7b8a630581cae1f93693d1b3053'
P=D.parent/('revision-c2-6-juvenile-node-coverage' if bee else 'revision-c3-7-cultivar-lamina-pigment')
OLD=P/'native-juvenile-stock-v4'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
EXPECTED={'copper-beech':'5096d5fce6cb99441269d18db431e93bb185570ac4b1b9c5e6fc1ec2da0c7041'}
TOKEN='ROOT_GRANTED_COPPER_C210_ACTUAL_DETACHED_LOCAL_PORTABLE_ONLY'
def need(c,m):
 if not c:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def params():
 need(D.name=='revision-c2-10-actual-leaf-release-continuity' and bee,'exact additive Copper edition')
 e=PARENT/'native-true-host-wind-stock-v6-1/EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';need(sha(e)==EXPECTED[slug],'exact original true source native expectation')
 x=J(e);x['sourceManifestSHA256']=SOURCE;x['sourceManifestName']='SOURCE-CHECKPOINT-C2-10.json';x['nativeFileStem']=STEM
 m=D/x['sourceManifestName'];j=J(m)
 need(sha(m)==SOURCE and sha(D/'src/PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json')==ANNUAL and sha(D/'src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json')==TRANSFER and sha(ANNUAL_PARENT/'SOURCE-CHECKPOINT-C2-9.json')=='e6e221005245475c80f412bbbad3fa7606c79415bb70cbf219c4ce5693aa490f' and sha(D/'src/DISTAL-HOST-SEAT-POLICY.json')==x['policySHA256'] and sha(D/'src/TRUE-HOST-WIND-MOTION-POLICY.json')==x['actualWindPolicySHA256'] and sha(D/'src/bounded_native_entry.py')==j['nativeGuardSHA256'] and sha(D/'EXECUTION-PINS.json')==j['executionClosureSHA256'],'exact new source, untouched prior physics, source policy and actual native donor proof')
 need(sha(PARENT/'SOURCE-CHECKPOINT-C2-8-1.json')=='643275ba35936d8e7a15cd81b6fb05d065ce8b7b3c0ef31b468dc00f3a15dfcf' and sha(PARENT/'proof-native-true-host-wind-timing-readback-v2/Copper-Beech-Cambial-Rootplate-C2-8-1-True-Host-Wind-Agefill-Continuity.compact.inspect.json')=='8b407e3bd1cca4df5366183a3e87093efdc8e7b903c3dd1bb4dad2a254070b05','actual previously passed native independent stock')
 need(all(sha(D/n)==v['sha256'] and (D/n).stat().st_size==v['bytes'] for n,v in j['files'].items()),'every exact sealed source member')
 p=OLD/'prepare_local_seasonal.py';need(sha(p)=='ed8b5fb15f0cb00480f2d75134509d463969ae4ff37d53907ebb9e5b7c0a6cdb','unchanged proven metadata SDNA and native compression code')
 spec=importlib.util.spec_from_file_location('exact_stock_local_metadata',p);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 need(w.z.__version__=='0.25.0' and w.STOCK==STOCK,'same pinned stock codec');return x,j,w
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke exact codec Python -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','materialize'));p.add_argument('--permit',choices=(TOKEN,));p.add_argument('--source-sha256');p.add_argument('--author-sha256');p.add_argument('--private-guard-sha256');p.add_argument('--parent-annual-stock-sha256');a=p.parse_args()
 e,j,w=params();N=e['nativeFileStem']
 if a.operation=='preflight':
  need(all(v is None for k,v in vars(a).items() if k!='operation'),'pure source preflight')
  print(json.dumps({'exactSourcePinsMatched':True,'candidate':N,'expectedStockSHA256':EXPECTED[slug],'codec':w.z.__version__,'nativeStarted':False},sort_keys=True));return
 need(a.permit==TOKEN and all(w.valid(x) for x in (a.source_sha256,a.author_sha256,a.private_guard_sha256,a.parent_annual_stock_sha256)),'actual native author and explicit local-only materialization permit')
 parent_probe=ANNUAL_PARENT/'proof-native-persistent-spray-v7/Copper-Beech-Cambial-Rootplate-C2-9-Persistent-Spray-Wood-Node-Leaves.compact.inspect.json';need(sha(parent_probe)==a.parent_annual_stock_sha256,'actual separate passed C2.9 native stock, not inferred from source');pw=J(parent_probe);need(pw['nativeLoaded'] and pw['sourceUnchanged'] and pw['actualAllNewAnnualSourceFieldsAndNativeGraphVerified'] and not pw['nativeRendered'],'actual parent source native independent pass')
 root=D/'deliver';orig=root/(N+'.blend');author=root/(N+'.author.json');log=root/(N+'.author.log')
 old,ar,au=w.read(orig),w.read(author,w.MIB),w.read(log,8*w.MIB)
 need(w.sha(old)==a.source_sha256 and w.sha(ar)==a.author_sha256 and w.sha(au)==a.private_guard_sha256,'actual immutable source author and guard pins')
 A=json.loads(ar);first,last=json.loads(au.splitlines()[0]),json.loads(au.splitlines()[-1]);model=A['model'];m=model['distalMeasuredHostContinuity']
 need(A['species']==slug and A['blenderVersion']=='4.3.2' and A['nativeSceneSHA256']==a.source_sha256 and A['nativeSceneBytes']==len(old) and A['hostIndependentAssetFiles']==0 and A['framesAuthored']==672 and A['authoredClockFPS']==24 and A['executedBeautyFrames']==0,'actual exact current source author')
 need(model['axisCount']==e['expectedAxisCount'] and model['woodVertices']==e['expectedWoodVertices'] and model['woodPolygons']==e['expectedWoodPolygons'] and model['cambialSharedVertexGraftCount']==e['expectedOriginalSharedGrafts'] and model['woodKeyFrames']==e['expectedWoodDates'] and model['groups']==e['expectedOrgansByGroup'] and model['organStationCount']==sum(e['expectedOrgansByGroup'].values()),'exact original indexed topology and group identities')
 vm=model['physicalHostWindMotion'];ag=model['synchronizedAgeFillSource']
 need(vm['originalRestWoodGeometryAndClockExact'] and vm['actualOnlyEvidenceMeasuredWindRiskAxes']==e['newExpectedWindRouteAxes'] and vm['actualExactControlSourcePoseHashesMatched'] and vm['referencePoints']==114 and vm['explicitSameRouteForWoodAndOrganPoints'] and vm['actualSourceMotionProofSHA256']==e['actualWindAgeFillSourceProofSHA256'] and vm['actualSourceWindCollisionProofExact'] and vm['originalNativePredicateThresholdUnchangedM']==4e-6,'actual authored real measured wind reference and route proof')
 need(ag['actualGroup']=='age-fill leaf' and ag['sameOriginalOwnerDonorClock'] and ag['allOriginal16RestPoseKeysByteExact'] and ag['newWoodKeyPoseDates']==e['expectedWoodDates'] and ag['actualSevenNewPhysicalSourceKeyDates']==e['actualNewAgeFillSourceKeys'],'actual authored seven synchronized age-fill positions')
 need(A['cameraWitness']==e['previousExactCameraWitness'] and model['rootPlateCameraSourceWitness']==e['previousExactRootCameraWitness'],'original exact camera/source pose witness')
 pol=J(D/'src/DISTAL-HOST-SEAT-POLICY.json')
 need(m['rigorousOldDetachedAxesCorrected']==len(pol['selectedStrictDetachedAxes']) and m['allOldRootTrunkScaffoldCoordinatesExact'] and m['allSourceDatesCollisionAuditExact'] and m['allParentChildSourceClocksAndDimensionsRetained'] and m['actualStationSourceUsesMeasuredCorrectedPhysicalHostRing'],'actual new authored proof-gated geometry/source')
 if bee:need(m['allExactPhysicallyCorrectedSourceStationReleaseDeckHashesMatched'] and m['allActualCopperDetachedGroupReleaseAnchorsFrozen']=={k:v['actualRows'] for k,v in e['sourceAllDetachedGroupReleaseAndGradeHashes'].items()},'actual all corrected source station/release equality')
 else:need(m['allExactPhysicallyCorrectedSourceStationDeckHashesMatched'] and m['allExactPhysicallyCorrectedSourceReleaseDeckHashesMatched'],'actual all corrected station/release equality')
 annual=J(D/'src/PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json');split=model['actualPersistentAnnualSprayWood'];need(set(split)==set(annual['groupActualFields']),'actual all original annual source groups')
 for g,v in split.items():
  gidx='1' if g=='young spray' else g[-1];q=annual['actualOriginalFourDonors'][gidx];exp=annual['groupActualFields'][g]
  need(v['originalFullBasisSHA256']==q['originalActualNativeFullBasisSHA256'] and v['originalFullAlternateSHA256']==q['originalActualNativeFoldedSHA256'] and v['correctedTwigSHA256']==q['correctedTwigSHA256'] and v['correctedBothDiagonalClosedTubeContainsEveryOriginalPetioleCenter'] and v['baseAndTipRingsByteExact'] and len(v['individualBlades'])==10 and len(v['leafOnlyRetainedDonors'])==6,'actual authored exact local woody and preserved leaf geometry')
  need(v['actualGrowthFieldHashes']=={k:exp[k] for k in ('twigBirthFloat32SHA256','twigSpanFloat32SHA256')},'actual author native annual source clock field hash')
 transfer=J(D/'src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json');act=model['actualExactDetachedPetioleTransfers'];need(set(act)==set(transfer['actualSourceAndRealExistingBladeReleaseFields']) and sum(v['originalDetachedRepresentativeRows'] for v in act.values())==11988,'actual original existing detached representative count')
 for g,v in act.items():
  ex=transfer['actualSourceAndRealExistingBladeReleaseFields'][g]
  need(v['actualExactNativeSourceClockFieldHashes']==ex['actualExactNativeSourceClockFieldHashes'] and v['actualOnlyMeasuredShortSourceLifetimeExtendedRows']==ex['actualOnlyMeasuredShortSourceLifetimeExtendedRows'] and v['actualSelectedOriginalBladeRootPositionFrozenWithSourceWind'] and v['actualEveryRealLossPredicateComplementaryAtFirstFloat32NativeFrame'] and v['actualNoScaleShrinkBeforePhysicalLanding'] and v['actualMaxOriginalAttachedVersusDetachedWholeBladeOpenAndFoldedVertexSourceErrorM']<5e-6,'actual authored original source transfer and exact local terrain field hashes')
 need(first['kind']=='author' and first['pinManifestSHA256']==j['executionClosureSHA256'] and first['binarySHA256']==STOCK and first['asAndProcessRssUpperBoundBytes']==5*w.GIB//2 and first['fileCapBytes']==w.FILE_LIMIT and first['wallBudgetSec']==260 and len(set(first['CPUs']))==2 and first['network']=='mandatory child unprivileged seccomp; no fallback' and last['exit']==0 and last['outputExists'] and 0<last['wallSeconds']<=265,'same actual full author guard')
 need(0<A['runtimeSeconds']<=last['wallSeconds']+1 and 0<A['processRssPeakKiB']<=5*w.GIB//2//1024 and not any(k in ar for k in w.PATHS),'actual safe author provenance')
 rd=D/'sanitized-v1';cd=D/'compressed-portable-v1';out=D/'proof-native-actual-detached-transfer-v8';bind=Q/'NATIVE-ACTUAL-DETACHED-TRANSFER-PINS.json'
 need(all(not x.exists() and not x.is_symlink() for x in (rd,cd,out,bind)),'fresh exact local materialization only')
 _,_,rawsize=w.seek_rows(old);available=next(int(x.split()[1])*1024 for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'))
 need(available>=5*w.GIB and shutil.disk_usage(D).free>600*w.MIB+rawsize+w.FILE_LIMIT,'original local-only resource guard')
 raw,rows=w.unpack(old);clean,changes,count=w.strip(raw,slug,D.name);compact,seek=w.pack(clean)
 rd.mkdir();cd.mkdir();out.mkdir();rawp=rd/(N+'.portable.blend');cp=cd/(N+'.portable.blend');mr=rd/(N+'.metadata-only.json');pr=cd/(N+'.compression-only.json')
 w.write_new(rawp,clean);w.write_new(cp,compact);dec,rs=w.unpack(w.read(cp),len(clean));need(dec==clean and rs==seek and w.read(rawp,w.RAW_LIMIT)==clean,'exact original neutral raw complete decoded equality')
 mm={'sourceManifestSHA256':e['sourceManifestSHA256'],'sealedOriginalSHA256':a.source_sha256,'originalDecodedSHA256':w.sha(raw),'candidateUncompressedNativeSHA256':w.sha(clean),'candidateBytes':len(clean),'changes':changes,'changedByteCount':count,'bytesOutsideFieldUnchanged':True,'sameStockBLENDERSDNAAndBlockInventory':True,'knownLocalPathNeedlesAbsent':True,'actualAuthorReceiptSHA256':a.author_sha256,'originalPreserved':True,'nativeReopenPerformed':False}
 w.write_new(mr,w.blob(mm));pp={'format':'stock Blender-native one ZSTD frame + stock seek table','codec':'zstandard 0.25.0 level12 checksum/content size','sourceManifestSHA256':e['sourceManifestSHA256'],'metadataOnlyReceiptSHA256':sha(mr),'originalNativeSHA256':a.source_sha256,'neutralRawSHA256':w.sha(clean),'neutralRawBytes':len(clean),'compressedSHA256':w.sha(compact),'compressedBytes':len(compact),'fullDecodedBytesEqualNeutralRaw':True,'seekRows':seek,'nativeReopenPerformed':False,'localOnlyNoPartsOrUpload':True};w.write_new(pr,w.blob(pp))
 bind0={'edition':D.name,'sourceManifestSHA256':e['sourceManifestSHA256'],'expectedStockSHA256':EXPECTED[slug],'sourceProofSHA256':e['sourceProofSHA256'],'windAgeFillSourceProofSHA256':e['actualWindAgeFillSourceProofSHA256'],'sourceGuardSHA256':j['nativeGuardSHA256'],'executionClosureSHA256':j['executionClosureSHA256'],'originalNativeSHA256':a.source_sha256,'actualAuthorReceiptSHA256':a.author_sha256,'actualPrivateGuardLogSHA256':a.private_guard_sha256,'stockBlenderSHA256':STOCK,'metadataOnlyReceiptSHA256':sha(mr),'compressionOnlyReceiptSHA256':sha(pr),'neutralRawSHA256':w.sha(clean),'compactSHA256':w.sha(compact),'compactBytes':len(compact),'localOnlyNoOpaqueTransfer':True,'actualNativeReopenPerformed':False,'localHelperSHA256':sha(Path(__file__).resolve()),'nativeProbeSHA256':sha(Q/'probe_actual_detached_transfer_stock.py'),'wrapperSHA256':sha(Q/'run_actual_detached_transfer_stock.py'),'newPersistentAnnualExpectationSHA256':ANNUAL,'newActualDetachedTransferExpectationSHA256':TRANSFER,'actualParentAnnualStockSHA256':a.parent_annual_stock_sha256}
 need(sha(orig)==a.source_sha256 and sha(author)==a.author_sha256 and sha(log)==a.private_guard_sha256,'original actual native author untouched')
 w.write_new(bind,w.blob(bind0));pub={'publicationBase':J(D/'C2-9-PUBLICATION.json')['publicationBase'],'sourceManifestSHA256':e['sourceManifestSHA256'],'actualPrivateOriginalNativeSHA256':a.source_sha256,'localCompactSHA256':w.sha(compact),'binaryAndPrivateLogExcluded':True,'files':{p.relative_to(D).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p)} for p in (author,mr,pr,bind)}};w.write_new(Q/'LOCAL-ACTUAL-DETACHED-TRANSFER-READABLE-PUBLICATION.json',w.blob(pub))
 print(json.dumps({'bindingSHA256':sha(bind),'compactSHA256':w.sha(compact),'compactBytes':len(compact),'neutralRawSHA256':w.sha(clean),'localReadableManifestSHA256':sha(Q/'LOCAL-ACTUAL-DETACHED-TRANSFER-READABLE-PUBLICATION.json'),'noNativeLaunchOrUpload':True},sort_keys=True))
if __name__=='__main__':main()
