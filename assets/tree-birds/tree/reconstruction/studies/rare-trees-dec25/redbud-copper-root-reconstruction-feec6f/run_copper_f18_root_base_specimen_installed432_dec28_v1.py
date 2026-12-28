#!/usr/bin/python3
"""Separate f18 native base study author/reopen, not original master.
Exactly original offline child and existing installed4.3.2 guard limits.
No runs unless root-coordinated operation permit; no render or auto-retry."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
HERE=Path(__file__).resolve().parent
GUARD=HERE/'run_installed_432_cold_factory_and_base_stock_dec28_v1.py'
SCRIPT=HERE/'native_copper_f18_root_base_specimen_dec28_v1.py'
GN='084e19fd0af12524c9dcc172ee0cdb5fd6e64118ac502e45590f79049ee593bb'
SN='eb4d1c8fafcdbec51703f67f69e79312671c0030667b6babf6ea6956ef4f14e6'
BUNDLE='06bc16d7b594ce3dcd46b0fe5c251f4f9bda23f121edc2e9d6a062e9fefd7e02'
RECEIPT='b5b432d75ef5c399bd2664fab71cffb787508358ad642ef5cf9111fcf68b7419'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,s):
 if not c:raise SystemExit('HELD: '+s)
def load_guard():
 need(H(GUARD)==GN and H(SCRIPT)==SN,'exact distinct source pins')
 sp=importlib.util.spec_from_file_location('pinned_installed_guard',GUARD);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('author','stock'));p.add_argument('--permit',required=True);p.add_argument('--bundle',required=True,type=Path);p.add_argument('--source-receipt',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
 need(a.permit=={'author':'ROOT_COORDINATED_COPPER_F18_BASE_STUDY_AUTHOR_ONLY','stock':'ROOT_COORDINATED_COPPER_F18_BASE_STUDY_STOCK_ONLY'}[a.operation],'single root-coordinated operation required')
 g=load_guard();D,S,legacy,_,pin=g.source_pins('copper-beech')
 g.exact(g.RUNTIME,g.RUNTIME_SHA);need(g.RUNTIME.stat().st_size==g.RUNTIME_BYTES,'original pinned installed runtime')
 g.exact(a.bundle,BUNDLE);g.exact(a.source_receipt,RECEIPT)
 need(a.out.is_absolute() and not a.out.is_symlink() and a.out.parent.is_dir(),'fresh study output directory')
 stem='Copper-F18-Root-Central-Base-Study-V6-Dec28';blend=a.out/(stem+'.blend');ar=a.out/(stem+'.author.json');al=a.out/(stem+'.author.log');aseal=a.out/(stem+'.author-seal.json');sr=a.out/(stem+'.stock.json');sl=a.out/(stem+'.stock.log');sseal=a.out/(stem+'.stock-seal.json')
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
  rc,proof=g.run_exact_child(S,legacy,a.out,tail,budget,log,'Copper f18 root base study '+a.operation,pin)
  if rc:return rc
  g.source_pins('copper-beech');g.exact(a.bundle,BUNDLE);g.exact(a.source_receipt,RECEIPT);g.exact(SCRIPT,SN)
  need(blend.is_file() and outreport.is_file() and not blend.is_symlink() and not outreport.is_symlink(),'actual study outputs missing')
  r=json.loads(outreport.read_text())
  need(r['nativeSceneSHA256']==H(blend) and r['nativeSceneBytes']==blend.stat().st_size and r['sourceBundleSHA256']==BUNDLE and r['sourceReceiptSHA256']==RECEIPT and r['blenderVersion'].startswith('4.3.2') and r['actualSourceFrame']==18 and not r['wholeMaster'] and r['executedBeautyFrames']==0 and r['wood']['actualSourceGeometryExact'] and r['terrain']['actualSourceGeometryExact'],'actual distinct study custody mismatch')
  need(r['actualNativeAuthor']==(a.operation=='author') and r['actualIndependentReopen']==(a.operation=='stock'),'actual study operation mismatch')
  if a.operation=='stock':g.exact(blend,q['nativeSceneSHA256'])
  g.write_new(seal,{'kind':'Distinct Copper f18 root base study '+a.operation,'actualNativeAuthor':r['actualNativeAuthor'],'actualIndependentReopen':r['actualIndependentReopen'],'nativeSceneSHA256':H(blend),'nativeReportSHA256':H(outreport),'nativeSourceScriptSHA256':SN,'sourceBundleSHA256':BUNDLE,'installedRuntimeSHA256':g.RUNTIME_SHA,'guardLogSHA256':H(log),'offlineChildProof':proof,'wholeMaster':False,'rendered':False,'artAccepted':False})
  print('COPPER_BASE_STUDY_SEAL',a.operation,H(seal),flush=True)
 return 0
if __name__=='__main__':sys.exit(main())
