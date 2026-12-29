#!/usr/bin/python3
"""Separate f18 native base study author/reopen, not original master.
Exactly original offline child and existing installed4.3.2 guard limits.
No runs unless root-coordinated operation permit; no render or auto-retry."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
HERE=Path(__file__).resolve().parent
GUARD=HERE/'run_installed_432_cold_factory_and_base_stock_dec28_v1.py'
SCRIPT=HERE/'native_copper_f166_actual_root_soil_crown_tip_compound_dec29_v2.py'
GN='084e19fd0af12524c9dcc172ee0cdb5fd6e64118ac502e45590f79049ee593bb'
SN='26a6d3377028a7aac08ea1afe62592cc2d8a3054d40ce52aa4f254322b0ac11e'
BUNDLE='777f8cdefe77e7d2d39a1d741cb30ec55a008261adfedbef771dce8075f06e86'
RECEIPT='f23dd2b228c8452b3dc9e63e76c1abbf61fea12c492d26bb986051035cfc49ea'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,s):
 if not c:raise SystemExit('HELD: '+s)
MANIFEST=HERE/'COPPER-F166-ACTUAL-ROOT-SOIL-CROWN-TIP-NATIVE-PINS-DEC29-V2.json'
MH='6a71b3bff3ce643928cc11a1744bc205ec9eba374e6ab06f41a2351161e0690a'
def exact_deps():
 need(H(MANIFEST)==MH,'exact native source dependency manifest')
 for x in json.loads(MANIFEST.read_text()):
  p=HERE/x['path'];need(p.parent==HERE and not p.is_symlink() and p.stat().st_size==x['bytes'] and H(p)==x['sha256'],'exact native dependency '+x['path'])
def load_guard():
 exact_deps()
 need(H(GUARD)==GN and H(SCRIPT)==SN,'exact distinct source pins')
 sp=importlib.util.spec_from_file_location('pinned_installed_guard',GUARD);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('plan','author','stock'));p.add_argument('--permit');p.add_argument('--bundle',required=True,type=Path);p.add_argument('--source-receipt',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
 PERMITS={'author':'ROOT_COORDINATED_COPPER_F166_ACTUAL_ROOT_SOIL_CROWN_TIPS_AUTHOR_ONLY','stock':'ROOT_COORDINATED_COPPER_F166_ACTUAL_ROOT_SOIL_CROWN_TIPS_STOCK_ONLY'}
 g=load_guard();D,S,legacy,_,pin=g.source_pins('copper-beech')
 g.exact(g.RUNTIME,g.RUNTIME_SHA);need(g.RUNTIME.stat().st_size==g.RUNTIME_BYTES,'original pinned installed runtime')
 g.exact(a.bundle,BUNDLE);g.exact(a.source_receipt,RECEIPT)
 need(a.out.is_absolute() and not a.out.is_symlink() and a.out.parent.is_dir(),'fresh study output directory')
 stem='Copper-F166-Actual-Root-Soil-Crown-Tips-Dec29-V2';blend=a.out/(stem+'.blend');ar=a.out/(stem+'.author.json');al=a.out/(stem+'.author.log');aseal=a.out/(stem+'.author-seal.json');sr=a.out/(stem+'.stock.json');sl=a.out/(stem+'.stock.log');sseal=a.out/(stem+'.stock-seal.json')
 if a.operation=='plan':
  need(a.permit is None,'plan only');print(json.dumps({'actualNativeStarted':False,'actualRootOnlyPermits':PERMITS,'sourceBundleSHA256':BUNDLE,'sourceReceiptSHA256':RECEIPT,'sourceManifestSHA256':MH,'authorBudgetSeconds':260,'stockBudgetSeconds':165,'wholeMaster':False,'artAccepted':False},sort_keys=True));return 0
 need(a.permit==PERMITS[a.operation],'single root-coordinated operation required')
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  g.source_pins('copper-beech');g.exact(g.RUNTIME,g.RUNTIME_SHA);g.exact(a.bundle,BUNDLE);g.exact(a.source_receipt,RECEIPT);g.exact(SCRIPT,SN)
  if a.operation=='author':
   a.out.mkdir(exist_ok=True);g.no_existing((blend,ar,al,aseal))
   tail=['--exec',str(g.RUNTIME),'--background','--disable-autoexec','-t','2','--python-exit-code','19','--factory-startup','-P',str(SCRIPT),'--','--operation','author','--bundle',str(a.bundle),'--source-receipt',str(a.source_receipt),'--blend',str(blend),'--report',str(ar)]
   budget=260;log=al;outreport=ar;seal=aseal
  else:
   need(aseal.is_file() and not aseal.is_symlink(),'same-route actual author seal required')
   q=json.loads(aseal.read_text());need(q['actualNativeAuthor'] and q['sourceBundleSHA256']==BUNDLE and q['installedRuntimeSHA256']==g.RUNTIME_SHA and q['nativeSourceScriptSHA256']==SN and not q['wholeMaster'],'same exact distinct author provenance')
   g.exact(blend,q['nativeSceneSHA256']);g.exact(ar,q['nativeReportSHA256']);g.exact(al,q['guardLogSHA256']);g.no_existing((sr,sl,sseal))
   tail=['--exec',str(g.RUNTIME),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(blend),'-P',str(SCRIPT),'--','--operation','stock','--bundle',str(a.bundle),'--source-receipt',str(a.source_receipt),'--blend',str(blend),'--report',str(sr)]
   budget=165;log=sl;outreport=sr;seal=sseal
  rc,proof=g.run_exact_child(S,legacy,a.out,tail,budget,log,'Copper f166 actual root soil crown '+a.operation,pin)
  if rc:return rc
  g.source_pins('copper-beech');g.exact(a.bundle,BUNDLE);g.exact(a.source_receipt,RECEIPT);g.exact(SCRIPT,SN)
  need(blend.is_file() and outreport.is_file() and not blend.is_symlink() and not outreport.is_symlink(),'actual study outputs missing')
  r=json.loads(outreport.read_text())
  need(r['nativeSceneSHA256']==H(blend) and r['nativeSceneBytes']==blend.stat().st_size and r['sourceBundleSHA256']==BUNDLE and r['sourceReceiptSHA256']==RECEIPT and r['blenderVersion'].startswith('4.3.2') and r['actualSourceFrame']==166 and r['actualOriginalActorCount']==623 and r['actualNewRootedActorCount']==91 and r['actualQualifiedTipCount']==5 and r['actualNewTipVertices']==65 and r['actualNewCapFaces']==90 and r['wood']['vertices']==31021 and r['wood']['faces']==30882 and r['actualActorWorldMaxErrorM']<4e-6 and r['soil']['actualSourceGeometryExact'] and r['soil']['vertices']==3960 and r['grass']['actualSourceGeometryExact'] and not r['wholeMaster'] and r['executedBeautyFrames']==0 and r['wood']['actualSourceGeometryExact'] and r['terrain']['actualSourceGeometryExact'],'actual distinct study custody mismatch')
  need(r['actualNativeAuthor']==(a.operation=='author') and r['actualIndependentReopen']==(a.operation=='stock'),'actual study operation mismatch')
  if a.operation=='stock':
   g.exact(blend,q['nativeSceneSHA256']);prior=json.loads(ar.read_text());need(all(r[k]==prior[k] for k in ('wood','terrain','grass','soil','actualActorWorldMaxErrorM','actualOriginalActorCount','actualNewRootedActorCount')),'independent actual source geometry custody')

  g.write_new(seal,{'kind':'Distinct Copper f166 actual root soil crown '+a.operation,'actualNativeAuthor':r['actualNativeAuthor'],'actualIndependentReopen':r['actualIndependentReopen'],'nativeSceneSHA256':H(blend),'nativeReportSHA256':H(outreport),'nativeSourceScriptSHA256':SN,'sourceBundleSHA256':BUNDLE,'installedRuntimeSHA256':g.RUNTIME_SHA,'guardLogSHA256':H(log),'offlineChildProof':proof,'wholeMaster':False,'rendered':False,'artAccepted':False})
  print('COPPER_BASE_STUDY_SEAL',a.operation,H(seal),flush=True)
 return 0
if __name__=='__main__':sys.exit(main())
