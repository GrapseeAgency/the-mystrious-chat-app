#!/usr/bin/env python3
"""Bind actual locally verified C2.2.1 stock portable bytes, no native run."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];Q=Path(__file__).resolve().parent
N='Copper-Beech-Cambial-Rootplate-C2-2-1-Exact-Fast-Author'
SOURCE='3c20d340fc9a62b29328328fdc7a1df3def5b2b184d285a7e188902d4c529a6d';GUARD='39a37ee50c4e6315633fac0ee2e50404f945efc9120099dca685d78938034ec0';CLOSURE='ed778fec39a80056797820294bd7a8eda37ffea47702d0f6a5887723fed07510'
ORIGINAL='84beb6d01624487f5237752bbe6db1a79995f80aa659fd38dce532f9169b2b10';AUTHOR='2349ca18e032178119f288de26fa26b1ca1ef5beb3cb33e61eabc4eba73b573d';LOG='49e8114f108682422b7c98ff989617dd9ab552770730a9b973ff1f789a842fd5'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';SOURCE_PROOF='d2ef7b7e9529a8cc73a6cbb5d97264772719bdb5243df882432c4d9065fbcc24'
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'regular exact file')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def put(p,j):
 with p.open('x') as h:json.dump(j,h,sort_keys=True,indent=2);h.write('\n')
need(sha(R/'SOURCE-CHECKPOINT-C2-2-1.json')==SOURCE and sha(R/'src/bounded_native_entry.py')==GUARD and sha(R/'EXECUTION-PINS.json')==CLOSURE,'actual exact source closure')
orig=R/'deliver'/(N+'.blend');author=R/'deliver'/(N+'.author.json');log=R/'deliver'/(N+'.author.log')
need(sha(orig)==ORIGINAL and orig.stat().st_size==65002365 and sha(author)==AUTHOR and sha(log)==LOG,'actual original/author/guard bytes')
a=load(author);last=json.loads(log.read_text().splitlines()[-1]);need(last['exit']==0 and last['wallSeconds']==176.914 and last['outputExists'] is True and a['runtimeSeconds']==174.949 and a['processRssPeakKiB']==655824,'actual successful native author receipt')
meta=R/'sanitized-v1'/(N+'.metadata-only.json');raw=R/'sanitized-v1'/(N+'.portable.blend')
pack=R/'compressed-portable-v1'/(N+'.compression-only.json');compact=R/'compressed-portable-v1'/(N+'.portable.blend');split=R/'compressed-portable-v1'/(N+'.split-receipt.json')
manifest=R/'PORTABLE-SPLIT-PUBLICATION-v1.json';mm=load(meta);pp=load(pack);ss=load(split);jj=load(manifest)
need(mm['sealedOriginalSHA256']==ORIGINAL and mm['bytesOutsideFieldUnchanged'] is True and mm['sameStockBLENDERSDNAAndBlockInventory'] and mm['candidateUncompressedNativeSHA256']==sha(raw),'complete actual neutral raw')
need(pp['originalNativeSHA256']==ORIGINAL and pp['authorReceiptSHA256']==AUTHOR and pp['neutralRawSHA256']==sha(raw) and pp['metadataOnlyReceiptSHA256']==sha(meta) and pp['fullDecodedBytesEqualNeutralRaw'] is True and pp['compressedSHA256']==sha(compact),'actual compact decode/equality receipt')
need(ss['canonicalCompactSHA256']==sha(compact) and ss['neutralDecodedSHA256']==sha(raw) and ss['fullPackedByteReassemblyEqualsExactExistingCompact'] is True and ss['fullNativeDecodedByteEqualityToExistingNeutralRaw'] is True and jj['splitReceiptSHA256']==sha(split),'ordered exact part source identity')
for n,row in jj['files'].items():
 p=R/n;need(p.resolve().is_relative_to(R) and sha(p)==row['sha256'] and p.stat().st_size==row['bytes'],'existing portable member changed')
proof=R/'proof/C2-2-1-EXACT-FAST-SOURCE-CHECK.json';need(sha(proof)==SOURCE_PROOF,'actual prior compute exactness proof')
r=load(proof);need(r['all23WoodPoseFloat32BytesIdentical'] and r['allStoredFloat32PointPosesAndLandingFieldsIdentical'] and r['allExactUnroundedCameraWitnessArraysIdentical'],'source exactness proof mismatch')
bark=R.parent/'revision-c2-2-juvenile-bark'/'proof/LOCAL-BARK-AGE-SOURCE-CHECK.json';need(sha(bark)=='09433dfcafc4ce8acc7ff194dea174cedb392e3958e34c47efe9237b9abda7a9','prior exact juvenile bark evidence')
b=load(bark);need(r['exactParentBarkAttributes']==b['fieldRawFloat32SHA256'],'actual expected bark data mismatch')
opt=R.parent/'revision-c2-1-rootplate-phenology'/'portable-preparation-v1/JUVENILE-ROOT-SOURCE-OPTICS.json';need(sha(opt)=='77f72baa82503d9fbe836b15b80eceb45486754f793762ed2d62da17321cd4f7','exact earlier source juvenile root optics')
oo=load(opt);rp=a['model']['rootPlateCameraSourceWitness'];need(rp['eye']==oo['existingMatureCamera']['eye'] and rp['aim']==oo['existingMatureCamera']['aim'] and rp['lensMM']==39. and rp['cameraDistanceM']==oo['existingMatureCamera']['distanceM'],'actual saved native root source witness diverged')
helper=Q/'prepare_exact_portable.py';probe=Q/'probe_c221_neutral_compact.py';wrapper=Q/'run_c221_neutral_compact.py'
need(sha(helper)=='d05682cb62f4e21c6e7f5ee6432ad693500cc8cf85364950cad6ca56c089441e' and sha(probe)=='2670795be2f220c98e0574f4fe6eac167d7c8af95c36c00b3ff09bd5624150ee' and sha(wrapper)=='94b0b1291bcd0aafe300fd478bc775755cff0c7b2cea16c978b9010f7191b3af','reviewed helper/probe/wrapper changed')
bind={'schema':'Exact actual local-only Copper C2.2.1 native portable reopen pins','sourceManifestSHA256':SOURCE,'sourceGuardSHA256':GUARD,'executionClosureSHA256':CLOSURE,'stockBlenderSHA256':STOCK,'originalNativeSHA256':ORIGINAL,'originalNativeBytes':orig.stat().st_size,'actualAuthorReceiptSHA256':AUTHOR,'actualPrivateGuardLogSHA256':LOG,'actualGuardWallSeconds':176.914,'actualAuthorSeconds':174.949,'actualAuthorRSSPeakKiB':655824,'metadataOnlyReceiptSHA256':sha(meta),'neutralRawSHA256':sha(raw),'neutralRawBytes':raw.stat().st_size,'compressedSHA256':sha(compact),'compactSHA256':sha(compact),'compactBytes':compact.stat().st_size,'compressionOnlyReceiptSHA256':sha(pack),'splitReceiptSHA256':sha(split),'exactLocalPortableManifestSHA256':sha(manifest),'exactSourceProofSHA256':SOURCE_PROOF,'expectedBarkFieldsFloat32SHA256':b['fieldRawFloat32SHA256'],'matureRootSourceOptics':{k:rp[k] for k in ('eye','aim','lensMM','cameraDistanceM','rootPlateVisibleNDC')},'juvenileRootSourceOptics':{str(x['frame']):x['juvenileCloseOpticsCandidate'] for x in oo['frames'] if x['frame'] in (18,132)},'juvenileSourceOpticsSHA256':sha(opt),'helperSHA256':sha(helper),'probeSHA256':sha(probe),'wrapperSHA256':sha(wrapper),'originalNativePreserved':True,'opaqueBinaryTransfer':False,'actualNativeReopenPerformed':False,'actualOpticalProofPerformed':False,'scope':'Actual local author and lossless portable native bytes; independent stock native verification on the exact neutral compact still requires separate root slot. Source projection and expected bark attributes are not native optical proof.'}
p=Q/'NATIVE-REOPEN-PINS.json';put(p,bind)
out=R/'proof-native-c221';need(not out.exists(),'fresh native proof output dir only');out.mkdir()
print(json.dumps({'bindingSHA256':sha(p),'actualCompactSHA256':sha(compact),'actualNeutralSHA256':sha(raw),'actualCompactBytes':compact.stat().st_size,'actualNeutralBytes':raw.stat().st_size,'metaSHA256':sha(meta),'packSHA256':sha(pack),'splitSHA256':sha(split),'partCount':len(ss['parts']),'localOnly':True,'nativeReopenPerformed':False},sort_keys=True))
