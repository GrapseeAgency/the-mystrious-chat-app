#!/usr/bin/env python3
"""Exact sole-root guarded independent native stock, no render/save."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,re,sys
Q=Path(__file__).resolve().parent;D=Q.parent
ANCESTOR=D.parent/'revision-c2-11-physical-root-aperture-local-continuity';WQ=ANCESTOR/'native-physical-root-stock-v11-ready'
TOKEN='ROOT_GRANTED_COPPER_C2111_EXACT_PHYSICAL_ROOT_STOCK_INSPECT_ONLY'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';STEM='Copper-Beech-Cambial-Rootplate-C2-11-1-Physical-Root-Aperture-Receipt-Key-Fix'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def mod(p):
 spec=importlib.util.spec_from_file_location('exact_'+p.stem,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def check(pin):
 need(re.fullmatch('[a-f0-9]{64}',pin) is not None,'explicit exact current native local binding SHA')
 helper=Q/'prepare_local_physical_root.py';prep=mod(helper);j,r,c,w=prep.parameters();bind=Q/'NATIVE-PHYSICAL-ROOT-PINS.json';need(H(bind)==pin,'exact actual local metadata source pin');b=J(bind)
 need(b['edition']==D.name and b['sourceSHA256']==prep.SOURCE and b['sourceGuardSHA256']==j['nativeGuardSHA256'] and b['executionClosureSHA256']==j['executionClosureSHA256'] and b['actualPriorNativeParentStockSHA256']==prep.PARENT and b['rootProofSHA256']==r['actualFinalContinuousSourceProofSHA256'] and b['sourceNativeEvalWitnessesSHA256']==H(WQ/'EXACT-ACTUAL-ROOT-EVALUATION-WITNESSES.json') and b['sourceNativeEvalSATScriptSHA256']==H(ANCESTOR/'proof/root_collar_fairing.py') and b['stockBlenderSHA256']==STOCK and b['localHelperSHA256']==H(helper) and b['nativeProbeSHA256']==H(Q/'probe_physical_root_stock.py') and b['wrapperSHA256']==H(Path(__file__).resolve()) and b['localOnlyNoOpaqueTransfer'] and not b['actualNativeReopenPerformed'],'exact source, provenance and independent checker pin')
 raw=D/'sanitized-v1'/(STEM+'.portable.blend');scene=D/'compressed-portable-v1'/(STEM+'.portable.blend');orig=D/'deliver'/(STEM+'.blend');author=D/'deliver'/(STEM+'.author.json');log=D/'deliver'/(STEM+'.author.log');mr=D/'sanitized-v1'/(STEM+'.metadata-only.json');pr=D/'compressed-portable-v1'/(STEM+'.compression-only.json')
 mp=J(mr);pp=J(pr);need(H(raw)==b['neutralRawSHA256'] and H(scene)==b['compactSHA256'] and scene.stat().st_size==b['compactBytes'] and H(orig)==b['originalNativeSHA256'] and H(author)==b['actualAuthorReceiptSHA256'] and H(log)==b['actualPrivateGuardLogSHA256'] and H(mr)==b['metadataOnlyReceiptSHA256'] and H(pr)==b['compressionOnlyReceiptSHA256'] and mp['bytesOutsideFieldUnchanged'] and mp['sameStockBLENDERSDNAAndBlockInventory'] and mp['knownLocalPathNeedlesAbsent'] and pp['fullDecodedBytesEqualNeutralRaw'] and pp['localOnlyNoPartsOrUpload'] and pp['compressedSHA256']==b['compactSHA256'],'exact neutral original master and compression/readback provenance')
 g=mod(D/'src/bounded_local_physical_root_entry.py');g.check();need(g.STOCK==STOCK and g.PINS==j['executionClosureSHA256'],'unchanged guard and exact source')
 out=D/'proof-native-physical-root-v11-1';need(out.is_dir() and not out.is_symlink() and not any(out.iterdir()),'fresh independent output only');return b,scene,g,out
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke exact codec Python -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','inspect'));p.add_argument('--pins-sha256',required=True);p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args();b,scene,g,out=check(a.pins_sha256)
 if a.operation=='preflight':
  need(a.blender is None and a.permit is None,'pure preflight only');print(json.dumps({'exactBindingSHA256':a.pins_sha256,'actualCompactSHA256':b['compactSHA256'],'nativeStarted':False}));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and H(a.blender)==STOCK,'explicit sole root lane exact stock binary')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: native lane occupied')
  b,scene,g,out=check(a.pins_sha256);need(H(a.blender)==STOCK,'exact stock binary inside lock');g.OUTPUT=out;report=out/(STEM+'.compact.inspect.json');log=out/(STEM+'.compact.inspect.log')
  tail=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),'-P',str(Q/'probe_physical_root_stock.py'),'--','--pins-sha256',a.pins_sha256,'--report',str(report),'--execution','BOUNDED_EXACT_C2111_PHYSICAL_ROOT_STOCK_INSPECT_ONLY']
  rc=g.run(tail,165,log,'inspect-native-exact-current-physical-root-contact-and-soil',report)
  if rc==0:
   j=J(report);need(j['sourceSHA256']==b['compactSHA256'] and j['actualBindingSHA256']==a.pins_sha256 and j['sourceUnchanged'] and j['nativeLoaded'] and not j['nativeRendered'] and j['actualCurrentCompleteSceneInventorySHA256']==b['expectedCurrentNativeInventorySHA256'] and j['actualAll23NewSourceWoodKeyHashesExact'] and len(j['actualNativePhysicalRootDateWitnesses'])==8 and all(v['actualNewUnintendedNativeContactCountComparedToOldSource']==0 for v in j['actualNativePhysicalRootDateWitnesses']) and H(scene)==b['compactSHA256'],'actual current independent full source and exact measured native geometry sample')
  return rc
if __name__=='__main__':sys.exit(main())
