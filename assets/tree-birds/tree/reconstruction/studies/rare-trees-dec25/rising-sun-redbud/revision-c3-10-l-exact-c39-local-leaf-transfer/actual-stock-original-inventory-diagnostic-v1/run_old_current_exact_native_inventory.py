#!/usr/bin/env python3
"""One distinct sole-root diagnostic; original native guard unchanged;
two exact original scene loads, no native source edits or render."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c3-9-true-root-collar-continuity'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';TOKEN='ROOT_GRANTED_REDBUD_C310L_EXACT_OLD_CURRENT_INVENTORY_DIAGNOSTIC_ONLY'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def check(pin):
 f=Q/'DIAGNOSTIC-INPUT-PINS.json';need(H(f)==pin,'exact reviewed source diagnostic pin');z=J(f)
 m=D/'src/bounded_local_leaf_patch_entry.py';need(H(m)==z['originalAuthorGuardSHA256'] and H(D/'SOURCE-CHECKPOINT-C3-10-L.json')==z['exactCurrentSourceManifestSHA256'] and H(D/'EXECUTION-PINS.json')==z['originalExecutionClosureSHA256'] and H(Q/'probe_old_current_exact_native_inventory.py')==z['diagnosticProbeSHA256'] and H(Path(__file__).resolve())==z['diagnosticWrapperSHA256'] and H(Q/'ACTUAL-RAW-INDEPENDENT-OLD-SOURCE-ARRAY-READBACK.json')==z['actualRawSourceComparisonSHA256'],'exact distinct original source and pure raw disclosure')
 parent=P/'compressed-portable-v1/Rising-Sun-Redbud-Cambial-Rootplate-C3-9-True-Root-Collar-Continuity.portable.blend';cur=D/'compressed-portable-v1/Rising-Sun-Redbud-Cambial-Rootplate-C3-10-L-Exact-C39-Local-Leaf-Transfer.portable.blend';ar=D/'deliver/Rising-Sun-Redbud-Cambial-Rootplate-C3-10-L-Exact-C39-Local-Leaf-Transfer.author.json';bad=D/'proof-native-local-leaf-transfer-v8/Rising-Sun-Redbud-Cambial-Rootplate-C3-10-L-Exact-C39-Local-Leaf-Transfer.compact.inspect.log';binding=D/'native-local-leaf-transfer-stock-v8-ready/NATIVE-ACTUAL-LEAF-FLIGHT-PINS.json'
 need(H(parent)==z['parentCompactSHA256'] and H(cur)==z['currentCompactSHA256'] and H(ar)==z['currentAuthorSHA256'] and H(bad)==z['failedNativeStockPrivateGuardSHA256'] and H(binding)==z['actualCurrentNeutralBindingSHA256'] and J(binding)['actualOriginalSourceInventorySHA256']==z['originalWholeInventoryExpectedSHA256'],'exact actual native immutable source and retained failed stock evidence')
 s=importlib.util.spec_from_file_location('exact_original_guard',m);g=importlib.util.module_from_spec(s);s.loader.exec_module(g);g.check();need(g.STOCK==STOCK and g.PINS==z['originalExecutionClosureSHA256'],'unchanged exact original bounded guard')
 out=D/'proof-native-original-inventory-diagnostic-v1';need(not out.exists() and not out.is_symlink(),'fresh only distinct diagnostic output');return g,parent,cur,out
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke exact /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','diagnostic'));p.add_argument('--pins-sha256',required=True);p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args();g,parent,cur,out=check(a.pins_sha256)
 if a.operation=='preflight':
  need(a.blender is None and a.permit is None,'pure read-only preflight');print(json.dumps({'exactNativeSourceAndFailurePinsVerified':True,'nativeStarted':False}));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and H(a.blender)==STOCK,'explicit distinct sole-root native diagnostic and exact stock binary')
 with open('/tmp/anuxeve-native.lock','a+') as l:
  try:fcntl.flock(l,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  g,parent,cur,out=check(a.pins_sha256);need(H(a.blender)==STOCK,'same exact Blender binary inside lane');out.mkdir();g.OUTPUT=out
  log=out/'exact-old-current-native-inventory.diagnostic.log';rep=out/'exact-old-current-native-inventory.diagnostic.json'
  args=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(parent),'-P',str(Q/'probe_old_current_exact_native_inventory.py'),'--','--pins-sha256',a.pins_sha256,'--report',str(rep),'--execution','BOUNDED_EXACT_REDBUD_C310L_OLD_CURRENT_NATIVE_INVENTORY_DIAGNOSTIC_ONLY']
  rc=g.run(args,165,log,'inspect-native-exact-old-current-source-only-diagnostic',rep)
  if rc==0:
   r=J(rep);need(r['actualBindingSHA256']==a.pins_sha256 and r['actualParentNativeCompactSHA256']==H(parent) and r['actualCurrentNativeCompactSHA256']==H(cur) and r['originalsUnchanged'] and r['actualStockAcceptanceNotGranted'] and not r['nativeSaved'] and not r['nativeRendered'],'actual independent difference report only; no stock acceptance')
  return rc
if __name__=='__main__':sys.exit(main())
