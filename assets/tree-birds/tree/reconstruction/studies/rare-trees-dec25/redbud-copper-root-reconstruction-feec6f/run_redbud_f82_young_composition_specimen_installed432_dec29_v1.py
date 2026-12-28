#!/usr/bin/python3
"""Distinct bounded Redbud raw f82 young composition specimen. No
historical file recovery or full lifecycle claim. Original offline
child, native lane, time, memory, CPU and output caps unchanged.
Author/reopen require separate root-coordinated single permits."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
HERE=Path(__file__).resolve().parent
GUARD=HERE/'run_installed_432_cold_factory_and_base_stock_dec28_v1.py'
SCRIPT=HERE/'native_redbud_f82_young_composition_specimen_dec29_v1.py'
MANIFEST=HERE/'REDBUD-F82-NATIVE-SPECIMEN-SOURCE-PINS-DEC29-V1.json'
GN='084e19fd0af12524c9dcc172ee0cdb5fd6e64118ac502e45590f79049ee593bb'
SN='cd6d4a001770ccb66c8ce6c74e905dd49d07efc7e7f919b904dfc6f88c96e556'
MH='e9d297bada7e9b6fc74ff4382d40f341a3bc5bdfe7811a2ca0ebbbcbb778fd34'
BUNDLE='75db38ab9f87cea53e12948ab8f8614519d8ff1b5b470e3fafe71393b5048c26'
RECEIPT='155312f4572c790fb8ebec7bf4f88b1e895b998f06c67d2faeee87ea5dd7e8d4'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise SystemExit('HELD: '+m)
def pins():
 need(MANIFEST.is_file() and not MANIFEST.is_symlink() and H(MANIFEST)==MH,'exact fresh specimen source manifest')
 q=json.loads(MANIFEST.read_text());need(len(q)==20,'exact source dependency count')
 for r in q:
  p=HERE/r['path'];need(p.parent==HERE and not p.is_symlink() and p.is_file() and H(p)==r['sha256'] and p.stat().st_size==r['bytes'],'exact source dependency '+r['path'])
def guard():
 need(H(GUARD)==GN and H(SCRIPT)==SN,'exact distinct guard/script');pins()
 s=importlib.util.spec_from_file_location('exact_432_guard',GUARD);g=importlib.util.module_from_spec(s);s.loader.exec_module(g);return g
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('plan','author','stock'));p.add_argument('--permit');p.add_argument('--bundle',required=True,type=Path);p.add_argument('--source-receipt',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
 g=guard();D,S,legacy,_,pin=g.source_pins('rising-sun-redbud');g.exact(g.RUNTIME,g.RUNTIME_SHA);need(g.RUNTIME.stat().st_size==g.RUNTIME_BYTES,'exact existing approved installed runtime');g.exact(a.bundle,BUNDLE);g.exact(a.source_receipt,RECEIPT)
 need(a.out.is_absolute() and not a.out.is_symlink() and a.out.parent.is_dir(),'fresh exact bounded native output parent')
 stem='Redbud-F82-Raw-Young-Composition-Specimen-Dec29-V1';blend=a.out/(stem+'.blend');ar=a.out/(stem+'.author.json');al=a.out/(stem+'.author.log');aseal=a.out/(stem+'.author-seal.json');sr=a.out/(stem+'.stock.json');sl=a.out/(stem+'.stock.log');sseal=a.out/(stem+'.stock-seal.json')
 if a.operation=='plan':
  need(a.permit is None,'source-only plan never accepts native permit')
  print(json.dumps({'kind':'Exact raw f82 specimen local source plan','sourceManifestSHA256':MH,'runtimeSHA256':g.RUNTIME_SHA,'sourceBundleSHA256':BUNDLE,'sourceReceiptSHA256':RECEIPT,'actualNativeStarted':False,'actualRootOnlyAuthorPermit':'ROOT_COORDINATED_REDBUD_F82_YOUNG_SPECIMEN_AUTHOR_ONLY','actualRootOnlyReopenPermit':'ROOT_COORDINATED_REDBUD_F82_YOUNG_SPECIMEN_STOCK_ONLY','wholeMaster':False,'artAccepted':False},sort_keys=True));return 0
 need(a.permit=={'author':'ROOT_COORDINATED_REDBUD_F82_YOUNG_SPECIMEN_AUTHOR_ONLY','stock':'ROOT_COORDINATED_REDBUD_F82_YOUNG_SPECIMEN_STOCK_ONLY'}[a.operation],'single root-coordinated operation required')
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  pins();g.source_pins('rising-sun-redbud');g.exact(g.RUNTIME,g.RUNTIME_SHA);g.exact(a.bundle,BUNDLE);g.exact(a.source_receipt,RECEIPT)
  if a.operation=='author':
   a.out.mkdir(exist_ok=True);g.no_existing((blend,ar,al,aseal))
   tail=['--exec',str(g.RUNTIME),'--background','--disable-autoexec','-t','2','--python-exit-code','19','--factory-startup','-P',str(SCRIPT),'--','--operation','author','--bundle',str(a.bundle),'--source-receipt',str(a.source_receipt),'--blend',str(blend),'--report',str(ar)]
   budget=260;log=al;report=ar;seal=aseal
  else:
   need(aseal.is_file() and not aseal.is_symlink(),'same exact specimen actual author seal')
   q=json.loads(aseal.read_text());need(q['actualNativeAuthor'] and q['sourceBundleSHA256']==BUNDLE and q['installedRuntimeSHA256']==g.RUNTIME_SHA and q['nativeSourceScriptSHA256']==SN and q['sourceManifestSHA256']==MH and not q['wholeMaster'],'same-route actual author source proof')
   g.exact(blend,q['nativeSceneSHA256']);g.exact(ar,q['nativeReportSHA256']);g.exact(al,q['guardLogSHA256']);g.no_existing((sr,sl,sseal))
   tail=['--exec',str(g.RUNTIME),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(blend),'-P',str(SCRIPT),'--','--operation','stock','--bundle',str(a.bundle),'--source-receipt',str(a.source_receipt),'--blend',str(blend),'--report',str(sr)]
   budget=165;log=sl;report=sr;seal=sseal
  rc,proof=g.run_exact_child(S,legacy,a.out,tail,budget,log,'Redbud raw f82 specimen '+a.operation,pin)
  if rc:return rc
  pins();g.source_pins('rising-sun-redbud');g.exact(g.RUNTIME,g.RUNTIME_SHA);g.exact(a.bundle,BUNDLE);g.exact(a.source_receipt,RECEIPT)
  need(blend.is_file() and report.is_file() and not blend.is_symlink() and not report.is_symlink(),'actual specimen outputs')
  r=json.loads(report.read_text());need(r['nativeSceneSHA256']==H(blend) and r['nativeSceneBytes']==blend.stat().st_size and r['sourceBundleSHA256']==BUNDLE and r['sourceReceiptSHA256']==RECEIPT and r['blenderVersion'].startswith('4.3.2') and r['actualSourceFrame']==82 and r['actualActorCount']==40 and len(r['actualActorRows'])==40 and r['actualMaxNativeWorldVertexErrorM']<4e-6 and r['wood']['actualSourceGeometryExact'] and r['terrain']['actualSourceGeometryExact'] and not r['wholeMaster'] and r['executedBeautyFrames']==0,'actual bounded source/native custody')
  need(r['actualNativeAuthor']==(a.operation=='author') and r['actualIndependentReopen']==(a.operation=='stock'),'actual operation type')
  if a.operation=='stock':g.exact(blend,q['nativeSceneSHA256'])
  g.write_new(seal,{'kind':'Distinct raw f82 Redbud young composition specimen '+a.operation,'actualNativeAuthor':r['actualNativeAuthor'],'actualIndependentReopen':r['actualIndependentReopen'],'nativeSceneSHA256':H(blend),'nativeReportSHA256':H(report),'nativeSourceScriptSHA256':SN,'sourceManifestSHA256':MH,'sourceBundleSHA256':BUNDLE,'installedRuntimeSHA256':g.RUNTIME_SHA,'guardLogSHA256':H(log),'offlineChildProof':proof,'wholeMaster':False,'rendered':False,'artAccepted':False})
  print('REDBUD_F82_YOUNG_SPECIMEN_SEAL',a.operation,H(seal),flush=True)
 return 0
if __name__=='__main__':sys.exit(main())
