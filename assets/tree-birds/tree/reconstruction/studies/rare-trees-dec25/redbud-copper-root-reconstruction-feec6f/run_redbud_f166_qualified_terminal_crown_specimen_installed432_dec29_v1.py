#!/usr/bin/python3
"""Distinct bounded Redbud qualified f166 terminal crown composition specimen. No
historical file recovery or full lifecycle claim. Original offline
child, native lane, time, memory, CPU and output caps unchanged.
Author/reopen require separate root-coordinated single permits."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
HERE=Path(__file__).resolve().parent
GUARD=HERE/'run_installed_432_cold_factory_and_base_stock_dec28_v1.py'
SCRIPT=HERE/'native_redbud_f166_qualified_terminal_crown_specimen_dec29_v1.py'
MANIFEST=HERE/'REDBUD-F166-QUALIFIED-TERMINAL-CROWN-NATIVE-SOURCE-PINS-DEC29-V1.json'
GN='084e19fd0af12524c9dcc172ee0cdb5fd6e64118ac502e45590f79049ee593bb'
SN='4024e7093ac45421c97bab441dc070dbcc115094d124c688043c2132eab6a2ea'
MH='79f522f437ba37a9839cb8eb42ee7f85b97edc47a428115d81b40c93627cfdec'
BUNDLE='eb559887cf083f82b5b9131b0ef7202791711df398cfc73e6e2138fb5913fe32'
RECEIPT='a9ae078ec7fd0d31c71f2a0d114b4cf44210ff5335f4c71f3c7f32747c4867a8'
OVERRIDE='8cbae86ae52dccf0eb53308ab1bad877eb6bfbfb25eae1d83c678e4d0d5ded05'
OVERRIDE_RECEIPT='d96e5adeaab5bdb6c699e1316d387ed112579d3909befc2618473064d6f71fad'
COMPOSITION='c4cb23a5eaf025ae7b8b87665857f012285935472b2bf52a431323a6970aa65d'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise SystemExit('HELD: '+m)
def pins():
 need(MANIFEST.is_file() and not MANIFEST.is_symlink() and H(MANIFEST)==MH,'exact fresh specimen source manifest')
 q=json.loads(MANIFEST.read_text());need(len(q)==11,'exact source dependency count')
 for r in q:
  p=HERE/r['path'];need(p.parent==HERE and not p.is_symlink() and p.is_file() and H(p)==r['sha256'] and p.stat().st_size==r['bytes'],'exact source dependency '+r['path'])
def guard():
 need(H(GUARD)==GN and H(SCRIPT)==SN,'exact distinct guard/script');pins()
 s=importlib.util.spec_from_file_location('exact_432_guard',GUARD);g=importlib.util.module_from_spec(s);s.loader.exec_module(g);return g
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('plan','author','stock'));p.add_argument('--permit');p.add_argument('--bundle',required=True,type=Path);p.add_argument('--source-receipt',required=True,type=Path);p.add_argument('--override',required=True,type=Path);p.add_argument('--override-receipt',required=True,type=Path);p.add_argument('--composition',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
 g=guard();D,S,legacy,_,pin=g.source_pins('rising-sun-redbud');g.exact(g.RUNTIME,g.RUNTIME_SHA);need(g.RUNTIME.stat().st_size==g.RUNTIME_BYTES,'exact existing approved installed runtime');g.exact(a.bundle,BUNDLE);g.exact(a.source_receipt,RECEIPT);g.exact(a.override,OVERRIDE);g.exact(a.override_receipt,OVERRIDE_RECEIPT);g.exact(a.composition,COMPOSITION)
 need(a.out.is_absolute() and not a.out.is_symlink() and a.out.parent.is_dir(),'fresh exact bounded native output parent')
 stem='Redbud-F166-Qualified-Terminal-Crown-Specimen-Dec29-V1';blend=a.out/(stem+'.blend');ar=a.out/(stem+'.author.json');al=a.out/(stem+'.author.log');aseal=a.out/(stem+'.author-seal.json');sr=a.out/(stem+'.stock.json');sl=a.out/(stem+'.stock.log');sseal=a.out/(stem+'.stock-seal.json')
 if a.operation=='plan':
  need(a.permit is None,'source-only plan never accepts native permit')
  print(json.dumps({'kind':'Exact qualified f166 terminal specimen local source plan','sourceManifestSHA256':MH,'runtimeSHA256':g.RUNTIME_SHA,'sourceBundleSHA256':BUNDLE,'sourceReceiptSHA256':RECEIPT,'overrideBundleSHA256':OVERRIDE,'overrideReceiptSHA256':OVERRIDE_RECEIPT,'compositionSHA256':COMPOSITION,'actualNativeStarted':False,'actualRootOnlyAuthorPermit':'ROOT_COORDINATED_REDBUD_F166_QUALIFIED_TERMINAL_SPECIMEN_AUTHOR_ONLY','actualRootOnlyReopenPermit':'ROOT_COORDINATED_REDBUD_F166_QUALIFIED_TERMINAL_SPECIMEN_STOCK_ONLY','wholeMaster':False,'artAccepted':False},sort_keys=True));return 0
 need(a.permit=={'author':'ROOT_COORDINATED_REDBUD_F166_QUALIFIED_TERMINAL_SPECIMEN_AUTHOR_ONLY','stock':'ROOT_COORDINATED_REDBUD_F166_QUALIFIED_TERMINAL_SPECIMEN_STOCK_ONLY'}[a.operation],'single root-coordinated operation required')
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  pins();g.source_pins('rising-sun-redbud');g.exact(g.RUNTIME,g.RUNTIME_SHA);g.exact(a.bundle,BUNDLE);g.exact(a.source_receipt,RECEIPT);g.exact(a.override,OVERRIDE);g.exact(a.override_receipt,OVERRIDE_RECEIPT);g.exact(a.composition,COMPOSITION)
  if a.operation=='author':
   a.out.mkdir(exist_ok=True);g.no_existing((blend,ar,al,aseal))
   tail=['--exec',str(g.RUNTIME),'--background','--disable-autoexec','-t','2','--python-exit-code','19','--factory-startup','-P',str(SCRIPT),'--','--operation','author','--bundle',str(a.bundle),'--source-receipt',str(a.source_receipt),'--override',str(a.override),'--override-receipt',str(a.override_receipt),'--composition',str(a.composition),'--blend',str(blend),'--report',str(ar)]
   budget=260;log=al;report=ar;seal=aseal
  else:
   need(aseal.is_file() and not aseal.is_symlink(),'same exact specimen actual author seal')
   q=json.loads(aseal.read_text());need(q['actualNativeAuthor'] and q['sourceBundleSHA256']==BUNDLE and q['overrideBundleSHA256']==OVERRIDE and q['compositionSHA256']==COMPOSITION and q['installedRuntimeSHA256']==g.RUNTIME_SHA and q['nativeSourceScriptSHA256']==SN and q['sourceManifestSHA256']==MH and not q['wholeMaster'],'same-route actual author source proof')
   g.exact(blend,q['nativeSceneSHA256']);g.exact(ar,q['nativeReportSHA256']);g.exact(al,q['guardLogSHA256']);g.no_existing((sr,sl,sseal))
   tail=['--exec',str(g.RUNTIME),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(blend),'-P',str(SCRIPT),'--','--operation','stock','--bundle',str(a.bundle),'--source-receipt',str(a.source_receipt),'--override',str(a.override),'--override-receipt',str(a.override_receipt),'--composition',str(a.composition),'--blend',str(blend),'--report',str(sr)]
   budget=165;log=sl;report=sr;seal=sseal
  rc,proof=g.run_exact_child(S,legacy,a.out,tail,budget,log,'Redbud qualified f166 terminal specimen '+a.operation,pin)
  if rc:return rc
  pins();g.source_pins('rising-sun-redbud');g.exact(g.RUNTIME,g.RUNTIME_SHA);g.exact(a.bundle,BUNDLE);g.exact(a.source_receipt,RECEIPT);g.exact(a.override,OVERRIDE);g.exact(a.override_receipt,OVERRIDE_RECEIPT);g.exact(a.composition,COMPOSITION)
  need(blend.is_file() and report.is_file() and not blend.is_symlink() and not report.is_symlink(),'actual specimen outputs')
  r=json.loads(report.read_text());need(r['nativeSceneSHA256']==H(blend) and r['nativeSceneBytes']==blend.stat().st_size and r['sourceBundleSHA256']==BUNDLE and r['sourceReceiptSHA256']==RECEIPT and r['overrideBundleSHA256']==OVERRIDE and r['overrideReceiptSHA256']==OVERRIDE_RECEIPT and r['compositionSHA256']==COMPOSITION and r['blenderVersion'].startswith('4.3.2') and r['actualSourceFrame']==166 and r['actualActorCount']==711 and len(r['actualActorRows'])==711 and r['actualDistinctLeafMeshes']==233 and r['actualNativeShaderPhaseBridge']['actualNativePhaseBridgeReadback'] and r['actualMaxNativeWorldVertexErrorM']<4e-6 and r['wood']['actualSourceGeometryExact'] and r['terrain']['actualSourceGeometryExact'] and not r['wholeMaster'] and r['executedBeautyFrames']==0,'actual bounded source/native custody')
  need(r['actualNativeAuthor']==(a.operation=='author') and r['actualIndependentReopen']==(a.operation=='stock'),'actual operation type')
  if a.operation=='stock':g.exact(blend,q['nativeSceneSHA256'])
  g.write_new(seal,{'kind':'Distinct actual f166 qualified terminal Redbud crown source specimen '+a.operation,'actualNativeAuthor':r['actualNativeAuthor'],'actualIndependentReopen':r['actualIndependentReopen'],'nativeSceneSHA256':H(blend),'nativeReportSHA256':H(report),'nativeSourceScriptSHA256':SN,'sourceManifestSHA256':MH,'sourceBundleSHA256':BUNDLE,'overrideBundleSHA256':OVERRIDE,'compositionSHA256':COMPOSITION,'installedRuntimeSHA256':g.RUNTIME_SHA,'guardLogSHA256':H(log),'offlineChildProof':proof,'wholeMaster':False,'rendered':False,'artAccepted':False})
  print('REDBUD_F166_QUALIFIED_TERMINAL_SPECIMEN_SEAL',a.operation,H(seal),flush=True)
 return 0
if __name__=='__main__':sys.exit(main())
