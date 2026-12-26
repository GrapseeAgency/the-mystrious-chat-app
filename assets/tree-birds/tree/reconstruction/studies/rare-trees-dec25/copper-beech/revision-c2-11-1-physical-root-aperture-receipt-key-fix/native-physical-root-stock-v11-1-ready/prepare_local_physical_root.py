#!/usr/bin/env python3
"""Local-only neutral metadata and exact lossless C2.11 native source binding.
No native run, archive transfer or original change."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,shutil,sys,re
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c2-10-2-exact-c29-local-transfer-patch';old=P/'native-local-transfer-patch-stock-v10-ready'
ANCESTOR=D.parent/'revision-c2-11-physical-root-aperture-local-continuity';WQ=ANCESTOR/'native-physical-root-stock-v11-ready'
STEM='Copper-Beech-Cambial-Rootplate-C2-11-1-Physical-Root-Aperture-Receipt-Key-Fix';SOURCE='81d0902721ec434be784979069abfdb233cf79f884d577287c8ea017377dc550';PARENT='25742cfb6192134716fa708be34856aa12cdf16d93313878f533c18a76a87e4b';STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
TOKEN='ROOT_GRANTED_COPPER_C2111_EXACT_PHYSICAL_ROOT_LOCAL_PORTABLE_ONLY'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def mod(p):
 spec=importlib.util.spec_from_file_location('exact_'+p.stem,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def valid(h):return isinstance(h,str) and re.fullmatch('[a-f0-9]{64}',h) is not None
def parameters():
 need(D.name=='revision-c2-11-1-physical-root-aperture-receipt-key-fix' and D.parent.name=='copper-beech','exact additive edition')
 m=D/'SOURCE-CHECKPOINT-C2-11-1.json';need(H(m)==SOURCE,'exact sealed source');j=J(m)
 need(H(D/'src/bounded_local_physical_root_entry.py')==j['nativeGuardSHA256'] and H(D/'EXECUTION-PINS.json')==j['executionClosureSHA256'] and all(H(D/n)==v['sha256'] and (D/n).stat().st_size==v['bytes'] for n,v in j['files'].items()),'all exact sealed source members including physical numerical proof')
 pol=D/'src/PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json';r=J(pol);need(r['actualAllActualSourceNewUnintendedContactSampleCount']==0 and r['actualFinalContinuousSourceProofSHA256']==j['actualCompleteNativeDerivedContinuousSourceProofSHA256']=='11bf714ff31e3f1cbc4cbfdd873281e95eb262c933fd2f446f41692d995e72d8','complete original native-derived continuous source proof')
 guard=mod(D/'src/bounded_local_physical_root_entry.py');guard.check();need(guard.STOCK==STOCK and guard.PINS==j['executionClosureSHA256'],'exact unchanged native child closure and existing host guard')
 e=WQ/'EXACT-ACTUAL-ROOT-EVALUATION-WITNESSES.json';need(H(e)=='1592f078ba36aa7cd417c6cd13aefc83bd19a23a83071626d164dd5f7ef74aa0' and H(ANCESTOR/'SOURCE-CHECKPOINT-C2-11.json')=='eb36249aa1ae410cdaa123a1eb81658fa158e664f4fb3aa600d4fe524dda1cf2','exact prior physical source and witness with no changed geometry');w=J(e)
 need(w['actualNativeOriginalC2102StockSHA256']==PARENT and w['actualRootPolicySHA256']==H(pol) and w['actualNativeSourceContactThresholdM']==1e-9 and w['actualNativeSourceCoordinateToleranceM']==4e-6 and not w['nativeStarted'],'exact independently reconstructed old/new physical root evaluation scope')
 need(set(w['actualSourceDateWitnesses'])=={'106.0','126.0','129.5','138.0','148.0','282.0','470.0','651.0'} and all(H(WQ/v['file'])==v['sha256'] and (WQ/v['file']).stat().st_size==v['bytes'] for v in w['actualSourceDateWitnesses'].values()),'all exact bounded actual-native-derived physical motion sample fixtures')
 # Same existing pure SDNA helper proven with actual Copper previous stock.
 helper=D.parent/'revision-c2-6-juvenile-node-coverage/native-juvenile-stock-v4/prepare_local_seasonal.py';need(H(helper)=='ed8b5fb15f0cb00480f2d75134509d463969ae4ff37d53907ebb9e5b7c0a6cdb','exact existing local neutral stock codec')
 c=mod(helper);need(c.z.__version__=='0.25.0' and c.STOCK==STOCK,'same exact existing codec')
 return j,r,c,w
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke exact codec Python -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','materialize'));p.add_argument('--permit',choices=(TOKEN,));p.add_argument('--source-sha256');p.add_argument('--author-sha256');p.add_argument('--private-guard-sha256');a=p.parse_args()
 j,r,c,w=parameters()
 if a.operation=='preflight':
  need(all(v is None for k,v in vars(a).items() if k!='operation'),'pure source preflight')
  print(json.dumps({'exactSourcePinsMatched':True,'source':SOURCE,'priorActualIndependentStock':PARENT,'localPhysicalSampleDates':list(w['actualSourceDateWitnesses']),'nativeStarted':False}));return
 need(a.permit==TOKEN and all(valid(v) for v in (a.source_sha256,a.author_sha256,a.private_guard_sha256)),'actual native author and explicit sole root local-only materialization permit')
 o=D/'deliver'/(STEM+'.blend');ar=D/'deliver'/(STEM+'.author.json');lg=D/'deliver'/(STEM+'.author.log')
 old,auth,log=c.read(o),c.read(ar,2*c.MIB),c.read(lg,8*c.MIB)
 need(c.sha(old)==a.source_sha256 and c.sha(auth)==a.author_sha256 and c.sha(log)==a.private_guard_sha256,'exact actual original author/receipt')
 A=json.loads(auth);first,last=json.loads(log.splitlines()[0]),json.loads(log.splitlines()[-1]);m=A['model'];z=m['actualCurrentThreePhysicalRootApertureContinuity']
 need(A['species']=='copper-beech' and A['blenderVersion']=='4.3.2' and A['nativeSceneSHA256']==a.source_sha256 and A['nativeSceneBytes']==len(old) and A['hostIndependentAssetFiles']==0 and A['framesAuthored']==672 and A['authoredClockFPS']==24 and A['executedBeautyFrames']==0,'actual current exact source')
 need(m['woodVertices']==221272 and m['woodKeyFrames']==r['actualOriginalDates'] and z['actualOriginalRootSourceVertexScope']==708 and z['actualAllOutsideOriginalRootSourceVerticesExact']==220564 and z['actualAllOriginalNativeWoodSourceShapeKeysReadbackExact'] and z['actualOriginalSourceDatesAndTopologyPreserved'] and z['actualOriginalAllOtherSourceGraphAndObjectFieldsExact'] and z['actualExactCurrentParentIndependentNativeStockSHA256']==PARENT and z['actualFullSourcePhysicalRootContinuousRestWindProofSHA256']==r['actualFinalContinuousSourceProofSHA256'] and valid(z['actualCurrentExpectedPhysicalRootNativeInventorySHA256']),'actual current exact source only three physical root aperture patches')
 need({str(v['actualOriginalSourceFrame']):v['actualNewNativeShapeKeySHA256'] for v in z['actualOldNewSourceShapePoseReadback']}==r['actualNewFullSourceGeometrySHA256ByDate'] and {str(v['actualOriginalSourceFrame']):v['actualOriginalSourceShapeKeySHA256'] for v in z['actualOldNewSourceShapePoseReadback']}==r['actualOriginalNativeWoodSourceSHA256ByDate'] and all(v['actualOutsideOriginalLocalRootCoordinatesByteExact']==220564 for v in z['actualOldNewSourceShapePoseReadback']),'actual original native shape key full geometry hash readback')
 need(first['kind']=='author' and first['pinManifestSHA256']==j['executionClosureSHA256'] and first['binarySHA256']==STOCK and first['asAndProcessRssUpperBoundBytes']==5*c.GIB//2 and first['fileCapBytes']==c.FILE_LIMIT and first['wallBudgetSec']==260 and len(set(first['CPUs']))==2 and first['network']=='mandatory child unprivileged seccomp; no fallback' and last['exit']==0 and last['outputExists'] and 0<last['wallSeconds']<=265 and 0<A['runtimeSeconds']<=last['wallSeconds']+1 and 0<A['processRssPeakKiB']<=5*c.GIB//2//1024 and not any(k in auth for k in c.PATHS),'original exact author guard')
 rd=D/'sanitized-v1';cd=D/'compressed-portable-v1';out=D/'proof-native-physical-root-v11-1';bind=Q/'NATIVE-PHYSICAL-ROOT-PINS.json'
 need(all(not k.exists() and not k.is_symlink() for k in (rd,cd,out,bind)),'fresh additive local materialization only')
 _,_,rawsize=c.seek_rows(old);avail=next(int(x.split()[1])*1024 for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'))
 need(avail>=5*c.GIB and shutil.disk_usage(D).free>600*c.MIB+rawsize+c.FILE_LIMIT,'original local resource guard')
 raw,_=c.unpack(old)
 if any(k in raw for k in c.PATHS):clean,changes,count=c.strip(raw,'copper-beech',D.name)
 else:c.inventory(raw);clean,changes,count=raw,[],0
 compact,seek=c.pack(clean)
 rd.mkdir();cd.mkdir();out.mkdir();rawp=rd/(STEM+'.portable.blend');cp=cd/(STEM+'.portable.blend');mr=rd/(STEM+'.metadata-only.json');pr=cd/(STEM+'.compression-only.json')
 c.write_new(rawp,clean);c.write_new(cp,compact);dec,rs=c.unpack(c.read(cp),len(clean));need(dec==clean and rs==seek and c.read(rawp,c.RAW_LIMIT)==clean,'complete byte exact neutral native geometry lossless')
 meta={'sourceManifestSHA256':SOURCE,'sealedOriginalSHA256':a.source_sha256,'originalDecodedSHA256':c.sha(raw),'candidateUncompressedNativeSHA256':c.sha(clean),'candidateBytes':len(clean),'changes':changes,'changedByteCount':count,'bytesOutsideFieldUnchanged':True,'sameStockBLENDERSDNAAndBlockInventory':True,'knownLocalPathNeedlesAbsent':True,'actualAuthorReceiptSHA256':a.author_sha256,'originalPreserved':True,'nativeReopenPerformed':False}
 c.write_new(mr,c.blob(meta));pack={'format':'stock Blender one ZSTD frame with stock seek table','codec':'zstandard 0.25.0 level12 checksum/content size','metadataOnlyReceiptSHA256':H(mr),'originalNativeSHA256':a.source_sha256,'neutralRawSHA256':c.sha(clean),'neutralRawBytes':len(clean),'compressedSHA256':c.sha(compact),'compressedBytes':len(compact),'fullDecodedBytesEqualNeutralRaw':True,'seekRows':seek,'nativeReopenPerformed':False,'localOnlyNoPartsOrUpload':True};c.write_new(pr,c.blob(pack))
 pins={'edition':D.name,'sourceSHA256':SOURCE,'sourceGuardSHA256':j['nativeGuardSHA256'],'executionClosureSHA256':j['executionClosureSHA256'],'actualPriorNativeParentStockSHA256':PARENT,'rootProofSHA256':r['actualFinalContinuousSourceProofSHA256'],'actualRootPolicySHA256':H(D/'src/PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json'),'sourceNativeEvalWitnessesSHA256':H(WQ/'EXACT-ACTUAL-ROOT-EVALUATION-WITNESSES.json'),'sourceNativeEvalSATScriptSHA256':H(ANCESTOR/'proof/root_collar_fairing.py'),'expectedCurrentNativeInventorySHA256':z['actualCurrentExpectedPhysicalRootNativeInventorySHA256'],'originalNativeSHA256':a.source_sha256,'actualAuthorReceiptSHA256':a.author_sha256,'actualPrivateGuardLogSHA256':a.private_guard_sha256,'stockBlenderSHA256':STOCK,'metadataOnlyReceiptSHA256':H(mr),'compressionOnlyReceiptSHA256':H(pr),'neutralRawSHA256':c.sha(clean),'compactSHA256':c.sha(compact),'compactBytes':len(compact),'localOnlyNoOpaqueTransfer':True,'actualNativeReopenPerformed':False,'localHelperSHA256':H(Path(__file__).resolve()),'nativeProbeSHA256':H(Q/'probe_physical_root_stock.py'),'wrapperSHA256':H(Q/'run_physical_root_stock.py')}
 need(H(o)==a.source_sha256 and H(ar)==a.author_sha256 and H(lg)==a.private_guard_sha256,'exact original master and receipts unmodified');c.write_new(bind,c.blob(pins))
 pub={'publicationBase':J(D/'C2-11-1-PUBLICATION.json')['publicationBase'],'sourceManifestSHA256':SOURCE,'privateOriginalNativeSHA256':a.source_sha256,'localCompactSHA256':c.sha(compact),'binaryAndPrivateLogExcluded':True,'files':{k.relative_to(D).as_posix():{'bytes':k.stat().st_size,'sha256':H(k)} for k in (ar,mr,pr,bind)}};c.write_new(Q/'LOCAL-PHYSICAL-ROOT-READABLE-PUBLICATION.json',c.blob(pub))
 print(json.dumps({'bindingSHA256':H(bind),'compactSHA256':c.sha(compact),'compactBytes':len(compact),'neutralRawSHA256':c.sha(clean),'readablePublicationSHA256':H(Q/'LOCAL-PHYSICAL-ROOT-READABLE-PUBLICATION.json'),'noNativeLaunchOrUpload':True},sort_keys=True))
if __name__=='__main__':main()
