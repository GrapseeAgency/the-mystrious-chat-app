#!/usr/bin/python3
"""Distinct root-only author/independent stock from exact previous combined
Redbud f166 native, same runtime and unchanged native caps. No render.
Source-only plan pins all ordinary source and actual independent parent.
No new native activity unless explicit root operation permit."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
HERE=Path(__file__).resolve().parent
GUARD=HERE/'run_installed_432_cold_factory_and_base_stock_dec28_v1.py'
SCRIPT=HERE/'native_redbud_f166_additional26_rooted_crown_dec29_v1.py'
MANIFEST=HERE/'REDBUD-F166-ADDITIONAL26-ROOTED-CROWN-NATIVE-SOURCE-PINS-DEC29-V1.json'
GN='084e19fd0af12524c9dcc172ee0cdb5fd6e64118ac502e45590f79049ee593bb'
SN='4ed73280656b136556851525a5b5153a532ac0d37163f6636eb34adc4e800146'
MH='18edafbe447d96dc0211e971a058ca6d00c8024fa16f3f18b898295af46f05f4'
PINS={'parent': 'ca256be26369711f88763fce50fa92142be591390c06ef8641787c2b69f9b4aa', 'parent_seal': '84dcc2c845d56bd21fb3f860b810906a2028cc9c517c478e8e891396b1dcf026', 'parent_report': 'f6224b98a1beeaf8a610bf8cc5b88e9b44da670491fa8a42b25df354996202e2', 'bundle': 'eb559887cf083f82b5b9131b0ef7202791711df398cfc73e6e2138fb5913fe32', 'source_receipt': 'a9ae078ec7fd0d31c71f2a0d114b4cf44210ff5335f4c71f3c7f32747c4867a8', 'override': '8cbae86ae52dccf0eb53308ab1bad877eb6bfbfb25eae1d83c678e4d0d5ded05', 'override_receipt': 'd96e5adeaab5bdb6c699e1316d387ed112579d3909befc2618473064d6f71fad', 'composition': 'c4cb23a5eaf025ae7b8b87665857f012285935472b2bf52a431323a6970aa65d', 'habitat': 'e0734f6880129ebef306482d12cacff5386a0d1ae28dad6518e3a65f78079ce3', 'habitat_receipt': 'aef5525e7ff41aaafd1c2bf4b642c8ef5dd2f43dbeb5c63068292db0a4530efc', 'allocation': '850fc645a11d0ea3e9b1c76d6400619479ce54081774953809a53039734b1f7a', 'root': '50addf012f147d3ccf0434b84b6ccebefac7f1634e3625e99e2667602fdea470', 'strict0': 'a5abb836919ea8506d4bf82ca05bf28bf3413c5333286a0f1e4add22560c4239', 'strict1': 'b73adf7685ee3279d99c92f0f7c5c61480180ef0d55b538f69f657eb4458522f', 'soil': '521c5a4bff4eadd043a8b3c164eeecfbc410a1f65a2160fa459c363523d8a9c7', 'root_soil_allocation': '1f220594119a93e651b5eed71510965f83b1ff3ab659d9c937749ef15ca40393', 'crown': '632d90e8ad0c72afe4531247740f960f396a72601ce7a078185d24649a58ea32', 'roster': '3f50c6b504086bb90ba89a5d5cd032e121dc250c589834af9a37a028fcd5c1a2', 'pose': 'b3dc045f88a8b13e018ddfa2d7a9e6fb44f546726b700569d89777c8db97ccb8', 'jn2': 'feacf55ad98cbd9ba41b653524a1ac7c142f1c4a17551d146bbd113127cfada7', 'candidate': '259d3aabf272efe36ef15faa1c399257f07cbc8953d26694e3b0f6d7ecaec655', 'additional': '6aca4610641a1e9c34a8da2e63bbd5964e5ea4c2e12e9c74bcb537bc40a1a3c6'}
PERMITS={o:'ROOT_COORDINATED_REDBUD_F166_ADDITIONAL26_ROOTED_CROWN_'+o.upper()+'_ONLY' for o in ('author','stock')}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise SystemExit('HELD: '+m)
def pins():
 need(H(SCRIPT)==SN and H(GUARD)==GN and MANIFEST.is_file() and not MANIFEST.is_symlink() and H(MANIFEST)==MH,'exact additional root source/guard/manifest')
 q=json.loads(MANIFEST.read_text());need(len(q)==64,'exact ordinary prior and additional source dependency count')
 for r in q:
  p=HERE/r['path'];need(p.parent==HERE and not p.is_symlink() and p.is_file() and H(p)==r['sha256'] and p.stat().st_size==r['bytes'],'exact source dependency '+r['path'])
def paths(a):
 w=a.workspace.resolve(strict=True);need(w.is_dir() and not a.workspace.is_symlink(),'exact known cloud workspace')
 d=w/'redbud-f166-combined-root-soil-crown-native-study-v1';n='Redbud-F166-Combined-Root-Soil-Crown-Dec29-V1'
 vals={'parent':d/(n+'.blend'),'parent_seal':d/(n+'.stock-seal.json'),'parent_report':d/(n+'.stock.json'),
 'bundle':w/'redbud-f166-actual-terminal-cap-material-integrated-v1.npz','source_receipt':HERE/'REDBUD-F166-ACTUAL-TERMINAL-CAP-MATERIAL-INTEGRATED-V1-DEC29.json',
 'override':w/'redbud-f166-actual-terminal-leaf98-source-override-v1.npz','override_receipt':HERE/'REDBUD-F166-ACTUAL-TERMINAL-LEAF98-SOURCE-OVERRIDE-V1-DEC29.json',
 'composition':HERE/'REDBUD-F166-ACTUAL-QUALIFIED-TERMINAL-CROWN-COMPOSITION-V1-DEC29.json','habitat':w/'redbud-f166-actual-root-crown-habitat-v1.npz','habitat_receipt':HERE/'REDBUD-F166-ACTUAL-ROOT-CROWN-HABITAT-V1-DEC29.json','allocation':HERE/'REDBUD-F166-ACTUAL-HABITAT-NATIVE-SOURCE-ALLOCATION-V1-DEC29.json',
 'root':HERE/'REDBUD-ACTUAL-F166-ROOT-CREST-DEVELOPMENTAL-RECESSION-V1-DEC29.json','strict0':HERE/'REDBUD-ACTUAL-F166-ROOT-CREST-RECESSION-STRICT-V1-FAN0-DEC29.json','strict1':HERE/'REDBUD-ACTUAL-F166-ROOT-CREST-RECESSION-STRICT-V1-FAN1-DEC29.json','soil':HERE/'REDBUD-ACTUAL-F166-ROOTED-SOIL-AGGREGATE-HABITAT-V2-DEC29.json','root_soil_allocation':HERE/'REDBUD-F166-PHYSICAL-ROOT-SOIL-NATIVE-ALLOCATION-V1-DEC29.json','crown':HERE/'REDBUD-F166-ACTUAL-NEW-ROOTED-CROWN-ALLOCATION-V2-DEC29.json','roster':w/'redbud-f166-late-juvenile-physical-roster-v1.json','pose':w/'redbud-f166-new-leaf-world-pose-preflight-v1.npz','jn2':HERE/'REDBUD-ACTUAL-JN2-ADAXIAL-ISLAND-SOURCE-V1-DEC29.json',
 'candidate':HERE/'REDBUD-F166-ACTUAL-NEW-LEAF-CAP-EXTENSION-SOURCE-V1-DEC29.json','additional':HERE/'REDBUD-F166-ACTUAL-ADDITIONAL-ROOTED-CROWN-CAP-ALLOCATION-V1-DEC29.json'}
 for k,v in vals.items():setattr(a,k,v)
 a.out=w/'redbud-f166-additional26-rooted-crown-native-study-v1'
def check(g,a):
 pins();g.exact(g.RUNTIME,g.RUNTIME_SHA);need(g.RUNTIME.stat().st_size==g.RUNTIME_BYTES,'exact installed runtime')
 for k,h in PINS.items():g.exact(getattr(a,k),h)
 q=json.loads(a.parent_seal.read_text());r=json.loads(a.parent_report.read_text())
 need(q['actualIndependentReopen'] and r['actualIndependentReopen'] and q['nativeSceneSHA256']==r['nativeSceneSHA256']==PINS['parent'] and q['nativeReportSHA256']==PINS['parent_report'] and q['installedRuntimeSHA256']==g.RUNTIME_SHA and q['nativeSourceScriptSHA256']=='367f218cc9c494f3d183f78586a2567f905e69a9798d7ee29e41c07122e60f64' and q['sourceManifestSHA256']=='d7c0b16d843932043228097e166310bbfc9d2458322114c7defbabcd2079f9ed' and not q['wholeMaster'],'actual exact independently stocked combined source custody')
 need(all(q['pins'][k]==PINS[k] for k in PINS if k not in ('parent','parent_seal','parent_report','candidate','additional')) and r['actualOriginalSourcePreserved']['actualOriginalActorCount']==711 and r['actualNewCrown']['actualNewActorCount']==5 and r['actualChangedRootVertices']==552,'exact actual original/source native parent custody')
 a0=json.loads(a.additional.read_text());need(a0['actualCombinedSourceActorCount']==742 and a0['actualAdditionalNewActorCount']==26 and len(a0['actualNewRows'])==26 and not a0['nativeStarted'] and not a0['artAccepted'],'actual source exact new actor count and scope')
 return g.source_pins('rising-sun-redbud')
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('plan','author','stock'));p.add_argument('--permit');p.add_argument('--workspace',required=True,type=Path);a=p.parse_args();paths(a);pins()
 s=importlib.util.spec_from_file_location('exact_432_guard',GUARD);g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
 D,S,legacy,_,pin=check(g,a)
 need(a.out.is_absolute() and not a.out.is_symlink() and a.out.parent.is_dir() and a.out.resolve()!=a.parent.parent.resolve(),'distinct bounded native output')
 stem='Redbud-F166-Additional26-Rooted-Crown-Dec29-V1';blend=a.out/(stem+'.blend');ar=a.out/(stem+'.author.json');al=a.out/(stem+'.author.log');aseal=a.out/(stem+'.author-seal.json');sr=a.out/(stem+'.stock.json');sl=a.out/(stem+'.stock.log');sseal=a.out/(stem+'.stock-seal.json')
 if a.operation=='plan':
  need(a.permit is None,'source-only plan never accepts native permit');print(json.dumps({'kind':'Exact Redbud additional26 physical rooted crown source-only plan','pins':PINS,'sourceManifestSHA256':MH,'runtimeSHA256':g.RUNTIME_SHA,'actualNativeStarted':False,'actualRootOnlyPermits':PERMITS,'authorBudgetSeconds':260,'stockBudgetSeconds':165,'wholeMaster':False,'artAccepted':False},sort_keys=True));return 0
 need(a.permit==PERMITS[a.operation],'single root coordinated operation required')
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  check(g,a)
  if a.operation=='author':
   a.out.mkdir(exist_ok=True);g.no_existing((blend,ar,al,aseal));inp=a.parent;budget=260;log=al;report=ar;seal=aseal
  else:
   need(aseal.is_file() and not aseal.is_symlink(),'exact actual additional26 author seal');q=json.loads(aseal.read_text());need(q['actualNativeAuthor'] and q['pins']==PINS and q['sourceManifestSHA256']==MH and q['nativeSourceScriptSHA256']==SN and q['installedRuntimeSHA256']==g.RUNTIME_SHA and not q['wholeMaster'],'same route exact author proof')
   g.exact(blend,q['nativeSceneSHA256']);g.exact(ar,q['nativeReportSHA256']);g.exact(al,q['guardLogSHA256']);g.no_existing((sr,sl,sseal));inp=blend;budget=165;log=sl;report=sr;seal=sseal
  tail=['--exec',str(g.RUNTIME),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(inp),'-P',str(SCRIPT),'--','--operation',a.operation]
  for k in PINS:tail+=['--'+k.replace('_','-'),str(getattr(a,k))]
  tail+=['--blend',str(blend),'--report',str(report)]
  rc,proof=g.run_exact_child(S,legacy,a.out,tail,budget,log,'Redbud actual f166 additional26 rooted crown '+a.operation,pin)
  if rc:return rc
  check(g,a);need(blend.is_file() and report.is_file() and not blend.is_symlink() and not report.is_symlink(),'actual new native output')
  r=json.loads(report.read_text());prior=json.loads(a.parent_report.read_text());need(r['nativeSceneSHA256']==H(blend) and r['nativeSceneBytes']==blend.stat().st_size and r['actualStockedParentSHA256']==PINS['parent'] and r['actualStockedParentSealSHA256']==PINS['parent_seal'] and r['actualStockedParentReportSHA256']==PINS['parent_report'] and r['actualNewAdditionalAllocationSHA256']==PINS['additional'] and r['actualTotalSourceActorCount']==742 and r['actualOriginalActorCount']==711 and r['actualPriorNewActorCount']==5 and r['actualAdditionalActorCount']==26 and r['actualNewCrownSource']['actualAdditionalPhysicallyRootedActorCount']==26 and r['actualNewCrownSource']['actualWorldMaxErrorM']<4e-6 and r['actualOriginalMaterialsUnchanged'] and r['actualSourceFrame']==166 and r['blenderVersion'].startswith('4.3.2') and not r['wholeMaster'] and r['executedBeautyFrames']==0 and not r['artAccepted'],'actual source geometry additional26 custody')
  old=r['actualPriorSourcePreservation'];need(old['original']==prior['actualOriginalSourcePreserved'] and old['grass']==prior['actualOriginalGrassPreserved'] and old['soil']==prior['actualNewSoil'] and old['five']==prior['actualNewCrown'],'all exact previously stocked original source/grass/soil/old five preserved')
  need(r['actualNativeAuthor']==(a.operation=='author') and r['actualIndependentReopen']==(a.operation=='stock'),'actual operation')
  if a.operation=='stock':
   g.exact(blend,q['nativeSceneSHA256']);arq=json.loads(ar.read_text());need(all(r[k]==arq[k] for k in ('actualPriorEntireInventorySHA256','actualPriorEntireObjectCount','actualPriorSourcePreservation','actualNewCrownSource')),'independent reopened old/new source custody')
  g.write_new(seal,{'kind':'Distinct actual fixed Redbud f166 additional26 native '+a.operation,'actualNativeAuthor':r['actualNativeAuthor'],'actualIndependentReopen':r['actualIndependentReopen'],'nativeSceneSHA256':H(blend),'nativeReportSHA256':H(report),'nativeSourceScriptSHA256':SN,'sourceManifestSHA256':MH,'pins':PINS,'installedRuntimeSHA256':g.RUNTIME_SHA,'guardLogSHA256':H(log),'offlineChildProof':proof,'wholeMaster':False,'rendered':False,'artAccepted':False})
  print('REDBUD_F166_ADDITIONAL26_NATIVE_SEAL',a.operation,H(seal),flush=True)
 return 0
if __name__=='__main__':sys.exit(main())
