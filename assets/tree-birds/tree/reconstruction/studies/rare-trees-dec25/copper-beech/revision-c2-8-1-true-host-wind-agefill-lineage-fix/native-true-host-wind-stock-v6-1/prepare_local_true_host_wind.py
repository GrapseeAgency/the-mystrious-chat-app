#!/usr/bin/env python3
"""Pure local exact neutral native source binding for newly corrected wood/tissue.
Reuses the previous proven metadata-only stock format and hard byte limits.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,shutil,sys
Q=Path(__file__).resolve().parent;D=Q.parent;slug=D.parent.name;bee=slug=='copper-beech'
P=D.parent/('revision-c2-6-juvenile-node-coverage' if bee else 'revision-c3-7-cultivar-lamina-pigment')
OLD=P/'native-juvenile-stock-v4'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
EXPECTED={'copper-beech':'5096d5fce6cb99441269d18db431e93bb185570ac4b1b9c5e6fc1ec2da0c7041'}
TOKEN='ROOT_GRANTED_EXACT_TRUE_HOST_WIND_LOCAL_PORTABLE_ONLY'
def need(c,m):
 if not c:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def params():
 e=Q/'EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';need(sha(e)==EXPECTED[slug],'exact source expectation')
 x=J(e);m=D/x['sourceManifestName'];j=J(m)
 need(sha(m)==x['sourceManifestSHA256'] and sha(D/'src/DISTAL-HOST-SEAT-POLICY.json')==x['policySHA256'] and sha(D.parent/'revision-c2-7-deformed-host-continuity/proof/FINAL-DEFORMED-HOST-SOURCE-CONTINUITY-CHECK.json')==x['sourceProofSHA256'] and sha(D/'proof/FINAL-TRUE-HOST-WIND-AGEFILL-SOURCE-PROOF.json')==x['actualWindAgeFillSourceProofSHA256'] and sha(D/'src/TRUE-HOST-WIND-MOTION-POLICY.json')==x['actualWindPolicySHA256'] and sha(D/'src/bounded_native_entry.py')==j['nativeGuardSHA256'] and sha(D/'EXECUTION-PINS.json')==j['executionClosureSHA256'],'exact sealed source and policy')
 need(all(sha(D/n)==v['sha256'] and (D/n).stat().st_size==v['bytes'] for n,v in j['files'].items()),'every exact source publication member')
 prev=D.parent/'revision-c2-8-true-host-wind-agefill-continuity';fl=prev/'deliver/Copper-Beech-Cambial-Rootplate-C2-8-True-Host-Wind-Agefill-Continuity.author.log';need(sha(fl)==x['actualPriorC28AuthorFailureLogSHA256'] and not (prev/'deliver/Copper-Beech-Cambial-Rootplate-C2-8-True-Host-Wind-Agefill-Continuity.blend').exists(),'exact prior author self-lineage failure preserved')
 p=OLD/'prepare_local_seasonal.py';need(sha(p)==('ed8b5fb15f0cb00480f2d75134509d463969ae4ff37d53907ebb9e5b7c0a6cdb' if bee else '49ce7f0b4b9dd31dbe620b24df733de30cf3c545e58ef2a0e54894be60e738c1'),'old exact proven SDNA parser/packer source')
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
 vm=model['physicalHostWindMotion'];ag=model['synchronizedAgeFillSource']
 need(vm['originalRestWoodGeometryAndClockExact'] and vm['actualOnlyEvidenceMeasuredWindRiskAxes']==e['newExpectedWindRouteAxes'] and vm['actualExactControlSourcePoseHashesMatched'] and vm['referencePoints']==114 and vm['explicitSameRouteForWoodAndOrganPoints'] and vm['actualSourceMotionProofSHA256']==e['actualWindAgeFillSourceProofSHA256'] and vm['actualSourceWindCollisionProofExact'] and vm['originalNativePredicateThresholdUnchangedM']==4e-6,'actual authored real measured wind reference and route proof')
 need(ag['actualGroup']=='age-fill leaf' and ag['sameOriginalOwnerDonorClock'] and ag['allOriginal16RestPoseKeysByteExact'] and ag['newWoodKeyPoseDates']==e['expectedWoodDates'] and ag['actualSevenNewPhysicalSourceKeyDates']==e['actualNewAgeFillSourceKeys'],'actual authored seven synchronized age-fill positions')
 need(A['cameraWitness']==e['previousExactCameraWitness'] and model['rootPlateCameraSourceWitness']==e['previousExactRootCameraWitness'],'original exact camera/source pose witness')
 pol=J(D/'src/DISTAL-HOST-SEAT-POLICY.json')
 need(m['rigorousOldDetachedAxesCorrected']==len(pol['selectedStrictDetachedAxes']) and m['allOldRootTrunkScaffoldCoordinatesExact'] and m['allSourceDatesCollisionAuditExact'] and m['allParentChildSourceClocksAndDimensionsRetained'] and m['actualStationSourceUsesMeasuredCorrectedPhysicalHostRing'],'actual new authored proof-gated geometry/source')
 if bee:need(m['allExactPhysicallyCorrectedSourceStationReleaseDeckHashesMatched'] and m['allActualCopperDetachedGroupReleaseAnchorsFrozen']=={k:v['actualRows'] for k,v in e['sourceAllDetachedGroupReleaseAndGradeHashes'].items()},'actual all corrected source station/release equality')
 else:need(m['allExactPhysicallyCorrectedSourceStationDeckHashesMatched'] and m['allExactPhysicallyCorrectedSourceReleaseDeckHashesMatched'],'actual all corrected station/release equality')
 need(first['kind']=='author' and first['pinManifestSHA256']==j['executionClosureSHA256'] and first['binarySHA256']==STOCK and first['asAndProcessRssUpperBoundBytes']==5*w.GIB//2 and first['fileCapBytes']==w.FILE_LIMIT and first['wallBudgetSec']==260 and len(set(first['CPUs']))==2 and first['network']=='mandatory child unprivileged seccomp; no fallback' and last['exit']==0 and last['outputExists'] and 0<last['wallSeconds']<=265,'same actual full author guard')
 need(0<A['runtimeSeconds']<=last['wallSeconds']+1 and 0<A['processRssPeakKiB']<=5*w.GIB//2//1024 and not any(k in ar for k in w.PATHS),'actual safe author provenance')
 rd=D/'sanitized-v1';cd=D/'compressed-portable-v1';out=D/'proof-native-true-host-wind';bind=Q/'NATIVE-TRUE-HOST-WIND-PINS.json'
 need(all(not x.exists() and not x.is_symlink() for x in (rd,cd,out,bind)),'fresh exact local materialization only')
 _,_,rawsize=w.seek_rows(old);available=next(int(x.split()[1])*1024 for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'))
 need(available>=5*w.GIB and shutil.disk_usage(D).free>600*w.MIB+rawsize+w.FILE_LIMIT,'original local-only resource guard')
 raw,rows=w.unpack(old);clean,changes,count=w.strip(raw,slug,D.name);compact,seek=w.pack(clean)
 rd.mkdir();cd.mkdir();out.mkdir();rawp=rd/(N+'.portable.blend');cp=cd/(N+'.portable.blend');mr=rd/(N+'.metadata-only.json');pr=cd/(N+'.compression-only.json')
 w.write_new(rawp,clean);w.write_new(cp,compact);dec,rs=w.unpack(w.read(cp),len(clean));need(dec==clean and rs==seek and w.read(rawp,w.RAW_LIMIT)==clean,'exact original neutral raw complete decoded equality')
 mm={'sourceManifestSHA256':e['sourceManifestSHA256'],'sealedOriginalSHA256':a.source_sha256,'originalDecodedSHA256':w.sha(raw),'candidateUncompressedNativeSHA256':w.sha(clean),'candidateBytes':len(clean),'changes':changes,'changedByteCount':count,'bytesOutsideFieldUnchanged':True,'sameStockBLENDERSDNAAndBlockInventory':True,'knownLocalPathNeedlesAbsent':True,'actualAuthorReceiptSHA256':a.author_sha256,'originalPreserved':True,'nativeReopenPerformed':False}
 w.write_new(mr,w.blob(mm));pp={'format':'stock Blender-native one ZSTD frame + stock seek table','codec':'zstandard 0.25.0 level12 checksum/content size','sourceManifestSHA256':e['sourceManifestSHA256'],'metadataOnlyReceiptSHA256':sha(mr),'originalNativeSHA256':a.source_sha256,'neutralRawSHA256':w.sha(clean),'neutralRawBytes':len(clean),'compressedSHA256':w.sha(compact),'compressedBytes':len(compact),'fullDecodedBytesEqualNeutralRaw':True,'seekRows':seek,'nativeReopenPerformed':False,'localOnlyNoPartsOrUpload':True};w.write_new(pr,w.blob(pp))
 bind0={'edition':D.name,'sourceManifestSHA256':e['sourceManifestSHA256'],'expectedStockSHA256':EXPECTED[slug],'sourceProofSHA256':e['sourceProofSHA256'],'windAgeFillSourceProofSHA256':e['actualWindAgeFillSourceProofSHA256'],'sourceGuardSHA256':j['nativeGuardSHA256'],'executionClosureSHA256':j['executionClosureSHA256'],'originalNativeSHA256':a.source_sha256,'actualAuthorReceiptSHA256':a.author_sha256,'actualPrivateGuardLogSHA256':a.private_guard_sha256,'stockBlenderSHA256':STOCK,'metadataOnlyReceiptSHA256':sha(mr),'compressionOnlyReceiptSHA256':sha(pr),'neutralRawSHA256':w.sha(clean),'compactSHA256':w.sha(compact),'compactBytes':len(compact),'localOnlyNoOpaqueTransfer':True,'actualNativeReopenPerformed':False,'localHelperSHA256':sha(Path(__file__).resolve()),'nativeProbeSHA256':sha(Q/'probe_true_host_wind_stock.py'),'wrapperSHA256':sha(Q/'run_true_host_wind_stock.py')}
 need(sha(orig)==a.source_sha256 and sha(author)==a.author_sha256 and sha(log)==a.private_guard_sha256,'original actual native author untouched')
 w.write_new(bind,w.blob(bind0));pub={'publicationBase':j['publicationBase'],'sourceManifestSHA256':e['sourceManifestSHA256'],'actualPrivateOriginalNativeSHA256':a.source_sha256,'localCompactSHA256':w.sha(compact),'binaryAndPrivateLogExcluded':True,'files':{p.relative_to(D).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p)} for p in (author,mr,pr,bind)}};w.write_new(Q/'LOCAL-TRUE-HOST-WIND-READABLE-PUBLICATION.json',w.blob(pub))
 print(json.dumps({'bindingSHA256':sha(bind),'compactSHA256':w.sha(compact),'compactBytes':len(compact),'neutralRawSHA256':w.sha(clean),'localReadableManifestSHA256':sha(Q/'LOCAL-TRUE-HOST-WIND-READABLE-PUBLICATION.json'),'noNativeLaunchOrUpload':True},sort_keys=True))
if __name__=='__main__':main()
