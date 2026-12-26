#!/usr/bin/env python3
"""Parent-only native one independent stock slot, unchanged guard/caps.
Preflight never launches Blender. Fresh exact local compact materialization
is required and native probe never renders or saves a scene.
"""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,re,sys
Q=Path(__file__).resolve().parent;D=Q.parent
STEM='Copper-Beech-Cambial-Rootplate-C2-10-2-Exact-C29-Local-Transfer-Patch';TOKEN='ROOT_GRANTED_COPPER_C2102_EXACT_C29_LOCAL_TRANSFER_STOCK_INSPECT_ONLY';STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';SOURCE='9088ede9235e960a7db3213023223ea2ccdc4fcadc360c85cd712b4b60384618';TRANSFER='fb7aebb8572c75c4141ab8b999b81ff33d01643865e987ba05d3457feebb4483';ANNUAL='4edf538a988769b04c262354229cf0e379ea8ee3f96c7a7f131d8febe2f8a5a5'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def mod(p):
 s=importlib.util.spec_from_file_location('exact_'+p.stem,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def check(pin,revision_pin):
 rev=Q/'SOURCE-WRAPPER-V10-1-ANCESTRY-BINDING.json'
 need(re.fullmatch('[0-9a-f]{64}',revision_pin) is not None and H(rev)==revision_pin,'exact distinct readback wrapper source revision binding')
 z=J(rev)
 need(z['actualNewWrapperSHA256']==H(Path(__file__).resolve()) and z['actualPriorWrapperSHA256']==H(Q/'run_composable_patch_stock.py')=='3728baefa33a3006ac63b1a6a01a34497fe9c525d3d97451fbc56b0d3617324b' and z['actualExistingImmutableLocalBindingSHA256']==pin and z['actualUnchangedNativeProbeSHA256']==H(Q/'probe_composable_patch_stock.py') and z['actualUnchangedMetadataLocalHelperSHA256']==H(Q/'prepare_local_composable_patch.py') and z['actualExactTrustedOriginalAnnualSourceSHA256']==ANNUAL,'explicit additive source correction, original exact local compact and original author binding retained')
 need(isinstance(pin,str) and re.fullmatch('[0-9a-f]{64}',pin) is not None,'explicit actual local binding SHA')
 prep=mod(Q/'prepare_local_composable_patch.py');_,m,_=prep.params();need(m['edition']==D.name and H(D/'SOURCE-CHECKPOINT-C2-10-2.json')==SOURCE and H(D.parent/'revision-c2-9-persistent-spray-wood-node-leaves/src/PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json')==ANNUAL and H(D/'src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json')==TRANSFER,'sealed source current closure')
 b0=Q/'NATIVE-LOCAL-TRANSFER-PATCH-PINS.json';need(H(b0)==pin,'exact actual local portable metadata binding');b=J(b0)
 need(b['actualCompleteCurrentTransferFixturesSHA256']==H(D/'src/ACTUAL-C29-LOCAL-DETACHED-FIELD-FIXTURES.json'),'all native current transfer fields bound to complete source fixture');need(b['edition']==D.name and b['sourceManifestSHA256']==SOURCE and b['newPersistentAnnualExpectationSHA256']==ANNUAL and b['newActualDetachedTransferExpectationSHA256']==TRANSFER and b['sourceGuardSHA256']==m['nativeGuardSHA256'] and b['executionClosureSHA256']==m['executionClosureSHA256'] and b['stockBlenderSHA256']==STOCK and b['localHelperSHA256']==H(Q/'prepare_local_composable_patch.py') and b['nativeProbeSHA256']==H(Q/'probe_composable_patch_stock.py') and b['wrapperSHA256']==z['actualPriorWrapperSHA256']==H(Q/'run_composable_patch_stock.py') and b['localOnlyNoOpaqueTransfer'] and not b['actualNativeReopenPerformed'],'exact new actual source and stock probe binding')
 raw=D/'sanitized-v1'/(STEM+'.portable.blend');scene=D/'compressed-portable-v1'/(STEM+'.portable.blend');orig=D/'deliver'/(STEM+'.blend');ar=D/'deliver'/(STEM+'.author.json');log=D/'deliver'/(STEM+'.author.log');meta=D/'sanitized-v1'/(STEM+'.metadata-only.json');pack=D/'compressed-portable-v1'/(STEM+'.compression-only.json')
 need(H(raw)==b['neutralRawSHA256'] and H(scene)==b['compactSHA256'] and scene.stat().st_size==b['compactBytes'] and H(orig)==b['originalNativeSHA256'] and H(ar)==b['actualAuthorReceiptSHA256'] and H(log)==b['actualPrivateGuardLogSHA256'] and H(meta)==b['metadataOnlyReceiptSHA256'] and H(pack)==b['compressionOnlyReceiptSHA256'],'exact actual original, neutral derivative and complete decoded-equivalence receipts')
 q=J(meta);z=J(pack);need(q['bytesOutsideFieldUnchanged'] and q['sameStockBLENDERSDNAAndBlockInventory'] and q['knownLocalPathNeedlesAbsent'] and q['originalPreserved'] and q['candidateUncompressedNativeSHA256']==b['neutralRawSHA256'] and z['fullDecodedBytesEqualNeutralRaw'] and z['localOnlyNoPartsOrUpload'] and z['neutralRawSHA256']==b['neutralRawSHA256'] and z['compressedSHA256']==b['compactSHA256'],'strict source metadata only, no native geometry altered')
 parent=D.parent/'revision-c2-9-persistent-spray-wood-node-leaves/proof-native-persistent-spray-v7/Copper-Beech-Cambial-Rootplate-C2-9-Persistent-Spray-Wood-Node-Leaves.compact.inspect.json';need(H(parent)==b['actualParentAnnualStockSHA256']=='560229e51ff90b3cdf544a1d9501a94a82b1ea0844501233351c8dbec60dac7c' and J(parent)['actualAllNewAnnualSourceFieldsAndNativeGraphVerified'],'actual passed exact original annual native independent proof dependency')
 w=mod(D/'src/bounded_local_patch_entry.py');w.pin_all();need(w.STOCK==STOCK and w.PINS==m['executionClosureSHA256'],'same exact author/native child resource closure')
 out=D/'proof-native-local-transfer-patch-v10';need(out.is_dir() and not out.is_symlink() and not any(out.iterdir()),'fresh exact independent stock output only')
 return b,scene,w,out

def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke exact local codec Python -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','inspect'));p.add_argument('--pins-sha256',required=True);p.add_argument('--revision-sha256',required=True);p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args();b,file,w,out=check(a.pins_sha256,a.revision_sha256)
 if a.operation=='preflight':
  need(a.blender is None and a.permit is None,'non-native preflight only');print(json.dumps({'actualBindingSHA256':a.pins_sha256,'actualCompactSHA256':b['compactSHA256'],'exactSourceClosureVerified':True,'nativeStarted':False}));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and H(a.blender)==STOCK and a.blender.name=='blender','exact stock binary and sole root lane permit')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  b,file,w,out=check(a.pins_sha256,a.revision_sha256);need(H(a.blender)==STOCK,'exact binary held inside sole native lane')
  report=out/(STEM+'.compact.inspect.json');log=out/(STEM+'.compact.inspect.log');w.OUTPUT=out
  tail=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(file),'-P',str(Q/'probe_composable_patch_stock.py'),'--','--pins-sha256',a.pins_sha256,'--report',str(report),'--execution','BOUNDED_EXACT_C2102_EXACT_C29_LOCAL_TRANSFER_STOCK_INSPECT_ONLY']
  rc=w.run(tail,165,log,'inspect-native-actual-detached-petiole-and-mesh-rays',report)
  if rc==0:
   j=J(report);need(j['sourceSHA256']==b['compactSHA256'] and j['actualBindingSHA256']==a.pins_sha256 and j['nativeLoaded'] and j['sourceUnchanged'] and not j['nativeRendered'] and j['actualAllNewSourceTransferClockFieldsAndExactRealNativeDonorGraphs'] and j['actualAllFiveLegacyGraphsPreservedDisabledAndOnlyOneNewActive'] and j['actualLocalSourceInventoryBindingVerified'] and H(file)==b['compactSHA256'],'actual independently inspected native source, not optics')
   need(j['actualOriginalFullNativeTerrainStoredVerticesAndAllLoopTrianglesExact'] and sum(v['actualOriginalExistingRows'] for v in j['actualExistingDetachedRepresentativeSourceGroups'].values())==11988 and [v['actualOriginalDetachedGroup'] for v in j['actualSelectedNativeFractionalReleaseAndGroundedEvidence']]==['young detached leaf','falling leaf 2'] and all(v['actualNativeAfterOriginalAttachedLeafAbsent'] and v['actualNativeBeforeDetachedLeafAbsent'] and v['actualSourceSameOriginalEvaluatedDonorActualWholeBladeVertices']==78 and v['actualCompleteOriginalLandedNativeWorldVertexRays']==78 and -.00035<=v['actualRealNativeSoilMinimumLeafVertexClearanceM']<.0015 for v in j['actualSelectedNativeFractionalReleaseAndGroundedEvidence']),'actual original no duplicate leaf transfer and real native soil rays at both distinct measured source representatives')
  return rc
if __name__=='__main__':sys.exit(main())
