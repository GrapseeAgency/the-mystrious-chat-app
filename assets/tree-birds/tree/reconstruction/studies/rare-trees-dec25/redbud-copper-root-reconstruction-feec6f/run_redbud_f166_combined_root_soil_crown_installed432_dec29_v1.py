#!/usr/bin/python3
"""Distinct additive source-habitat from independently stocked Redbud f166.
Source-only plan; separate root permits for author and independent stock.
No changed native limits, no render or production acceptance."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
HERE=Path(__file__).resolve().parent
GUARD=HERE/'run_installed_432_cold_factory_and_base_stock_dec28_v1.py'
SCRIPT=HERE/'native_redbud_f166_combined_root_soil_crown_dec29_v1.py'
MANIFEST=HERE/'REDBUD-F166-COMBINED-ROOT-SOIL-CROWN-NATIVE-SOURCE-PINS-DEC29-V1.json'
GN='084e19fd0af12524c9dcc172ee0cdb5fd6e64118ac502e45590f79049ee593bb'
SN='367f218cc9c494f3d183f78586a2567f905e69a9798d7ee29e41c07122e60f64'
MH='d7c0b16d843932043228097e166310bbfc9d2458322114c7defbabcd2079f9ed'
PINS={
'parent':'15034abfc1f66fe442c32d713e090f62c7d7489bdb5e8e68bc77b30a1cdb2ffe',
'parent_seal':'8763a8d565db79a5ad2ba2119099d05d5e3514953f1f9ebd6a60db5428aef28c',
'parent_report':'62fd430b03bdf3fc91c81c6d55c1bfb1acf7182d0cac8abed45de3ed2a4a4603',
'bundle':'eb559887cf083f82b5b9131b0ef7202791711df398cfc73e6e2138fb5913fe32',
'source_receipt':'a9ae078ec7fd0d31c71f2a0d114b4cf44210ff5335f4c71f3c7f32747c4867a8',
'override':'8cbae86ae52dccf0eb53308ab1bad877eb6bfbfb25eae1d83c678e4d0d5ded05',
'override_receipt':'d96e5adeaab5bdb6c699e1316d387ed112579d3909befc2618473064d6f71fad',
'composition':'c4cb23a5eaf025ae7b8b87665857f012285935472b2bf52a431323a6970aa65d',
'habitat':'e0734f6880129ebef306482d12cacff5386a0d1ae28dad6518e3a65f78079ce3',
'habitat_receipt':'aef5525e7ff41aaafd1c2bf4b642c8ef5dd2f43dbeb5c63068292db0a4530efc',
'allocation':'850fc645a11d0ea3e9b1c76d6400619479ce54081774953809a53039734b1f7a',
'root':'50addf012f147d3ccf0434b84b6ccebefac7f1634e3625e99e2667602fdea470',
'strict0':'a5abb836919ea8506d4bf82ca05bf28bf3413c5333286a0f1e4add22560c4239',
'strict1':'b73adf7685ee3279d99c92f0f7c5c61480180ef0d55b538f69f657eb4458522f',
'soil':'521c5a4bff4eadd043a8b3c164eeecfbc410a1f65a2160fa459c363523d8a9c7',
'root_soil_allocation':'1f220594119a93e651b5eed71510965f83b1ff3ab659d9c937749ef15ca40393',
'crown':'632d90e8ad0c72afe4531247740f960f396a72601ce7a078185d24649a58ea32',
'roster':'3f50c6b504086bb90ba89a5d5cd032e121dc250c589834af9a37a028fcd5c1a2',
'pose':'b3dc045f88a8b13e018ddfa2d7a9e6fb44f546726b700569d89777c8db97ccb8',
'jn2':'feacf55ad98cbd9ba41b653524a1ac7c142f1c4a17551d146bbd113127cfada7'}
PERMITS={o:'ROOT_COORDINATED_REDBUD_F166_COMBINED_ROOT_SOIL_CROWN_'+o.upper()+'_ONLY' for o in ('author','stock')}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise SystemExit('HELD: '+m)
def pins():
 need(H(SCRIPT)==SN and H(GUARD)==GN and MANIFEST.is_file() and not MANIFEST.is_symlink() and H(MANIFEST)==MH,'exact distinct habitat source/guard/manifest')
 q=json.loads(MANIFEST.read_text());need(len(q)==31,'exact source dependency count')
 for r in q:
  p=HERE/r['path'];need(p.parent==HERE and not p.is_symlink() and p.is_file() and H(p)==r['sha256'] and p.stat().st_size==r['bytes'],'exact source dependency '+r['path'])
def check(g,a):
 pins();g.exact(g.RUNTIME,g.RUNTIME_SHA);need(g.RUNTIME.stat().st_size==g.RUNTIME_BYTES,'exact installed runtime')
 for k,h in PINS.items():g.exact(getattr(a,k),h)
 q=json.loads(a.parent_seal.read_text());r=json.loads(a.parent_report.read_text())
 need(q['actualIndependentReopen'] and r['actualIndependentReopen'] and q['nativeSceneSHA256']==r['nativeSceneSHA256']==PINS['parent'] and q['nativeReportSHA256']==PINS['parent_report'] and q['installedRuntimeSHA256']==g.RUNTIME_SHA and q['nativeSourceScriptSHA256']=='d41739305a0b67620c67e490acf9af816cdb81880196500576fbb3169549be4d' and q['sourceManifestSHA256']=='e607615839af12b73abb0bb06e59d1acff6a5299c62068557279d2bd4932b558' and not q['wholeMaster'],'actual independent prior habitat native stock custody')
 need(all(q['pins'][k]==PINS[k] for k in ('bundle','source_receipt','override','override_receipt','composition','habitat','habitat_receipt','allocation')) and r['actualOriginalSourcePreserved']['actualOriginalActorCount']==711 and r['actualHabitatVertices']==36400,'exact prior original stock and native source')
 x=json.loads(a.strict0.read_text());y=json.loads(a.strict1.read_text());z=json.loads(a.soil.read_text());need(not x['held'] and not y['held'] and x['actualNewWoodXYZSHA256']==y['actualNewWoodXYZSHA256']==z['actualCorrectedRootBundleGeometrySHA256'] and z['actualAllClodInternalAndTerrainCapContactsZero'],'actual root and soil source physical custody')
 return g.source_pins('rising-sun-redbud')
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('plan','author','stock'));p.add_argument('--permit')
 for k in PINS:p.add_argument('--'+k.replace('_','-'),required=True,type=Path)
 p.add_argument('--out',required=True,type=Path);a=p.parse_args();pins()
 s=importlib.util.spec_from_file_location('exact_432_guard',GUARD);g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
 D,S,legacy,_,pin=check(g,a)
 need(a.out.is_absolute() and not a.out.is_symlink() and a.out.parent.is_dir() and a.out.resolve()!=a.parent.parent.resolve(),'distinct bounded native output')
 stem='Redbud-F166-Combined-Root-Soil-Crown-Dec29-V1';blend=a.out/(stem+'.blend');ar=a.out/(stem+'.author.json');al=a.out/(stem+'.author.log');aseal=a.out/(stem+'.author-seal.json');sr=a.out/(stem+'.stock.json');sl=a.out/(stem+'.stock.log');sseal=a.out/(stem+'.stock-seal.json')
 if a.operation=='plan':
  need(a.permit is None,'source-only plan never accepts native permit');print(json.dumps({'kind':'Exact Redbud physical root and soil source-only plan','pins':PINS,'sourceManifestSHA256':MH,'runtimeSHA256':g.RUNTIME_SHA,'actualNativeStarted':False,'actualRootOnlyPermits':PERMITS,'authorBudgetSeconds':260,'stockBudgetSeconds':165,'wholeMaster':False,'artAccepted':False},sort_keys=True));return 0
 need(a.permit==PERMITS[a.operation],'single root coordinated operation required')
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  check(g,a)
  if a.operation=='author':
   a.out.mkdir(exist_ok=True);g.no_existing((blend,ar,al,aseal));inp=a.parent;budget=260;log=al;report=ar;seal=aseal
  else:
   need(aseal.is_file() and not aseal.is_symlink(),'exact actual habitat author seal');q=json.loads(aseal.read_text());need(q['actualNativeAuthor'] and q['pins']==PINS and q['sourceManifestSHA256']==MH and q['nativeSourceScriptSHA256']==SN and q['installedRuntimeSHA256']==g.RUNTIME_SHA and not q['wholeMaster'],'same route exact author proof')
   g.exact(blend,q['nativeSceneSHA256']);g.exact(ar,q['nativeReportSHA256']);g.exact(al,q['guardLogSHA256']);g.no_existing((sr,sl,sseal));inp=blend;budget=165;log=sl;report=sr;seal=sseal
  tail=['--exec',str(g.RUNTIME),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(inp),'-P',str(SCRIPT),'--','--operation',a.operation]
  for k in PINS:tail+=['--'+k.replace('_','-'),str(getattr(a,k))]
  tail+=['--blend',str(blend),'--report',str(report)]
  rc,proof=g.run_exact_child(S,legacy,a.out,tail,budget,log,'Redbud actual f166 physical root soil habitat '+a.operation,pin)
  if rc:return rc
  check(g,a);need(blend.is_file() and report.is_file() and not blend.is_symlink() and not report.is_symlink(),'actual habitat output')
  r=json.loads(report.read_text());need(r['nativeSceneSHA256']==H(blend) and r['nativeSceneBytes']==blend.stat().st_size and r['actualStockedParentSHA256']==PINS['parent'] and r['actualStockedParentSealSHA256']==PINS['parent_seal'] and r['actualStockedParentReportSHA256']==PINS['parent_report'] and r['actualRootSoilAllocationSHA256']==PINS['root_soil_allocation'] and r['actualChangedRootVertices']==552 and r['actualNewRootGeometrySHA256']=='1cfccb091d81701a460e5b21e24ccda8bc78aba155186cdab3f6a02e82010b17' and r['actualNewSoil']['vertices']==2700 and r['actualNewSoil']['faces']==3600 and r['actualNewSoil']['actualGeometryAndTintExact'] and r['actualOriginalGrassPreserved']['actualGeometryAndMaterialExact'] and r['actualNewCrownAllocationSHA256']==PINS['crown'] and r['actualCultivarEvidenceSHA256']==PINS['jn2'] and r['actualNewCrown']['actualNewActorCount']==5 and r['actualNewCrown']['actualOriginalSourceWorldGeometryMaxErrorM']<4e-6 and r['actualExistingOldPigmentPreserved'] and r['actualAdultAdaxialIslandOpticsHeld'] and not r['actualFruitAbundanceObservationClaim'] and r['actualNativeWorldSourceGeometryExact'] and r['actualSourceFrame']==166 and r['blenderVersion'].startswith('4.3.2') and not r['wholeMaster'] and r['executedBeautyFrames']==0 and not r['artAccepted'],'actual physical root and soil plus original source custody readback')
  original=r['actualOriginalSourcePreserved'];need(original['actualOriginalActorCount']==711 and original['actualOriginalMeshCount']==233 and original['actualOriginalMaxWorldVertexErrorM']<4e-6 and original['wood']['actualSourceGeometryExact'] and original['terrain']['actualSourceGeometryExact'] and original['actualOriginalMaterialAttributesExact'],'actual original wood/terrain/source actor and original bark material exact')
  need(r['actualNativeAuthor']==(a.operation=='author') and r['actualIndependentReopen']==(a.operation=='stock'),'actual operation')
  if a.operation=='stock':
   g.exact(blend,q['nativeSceneSHA256']);arq=json.loads(ar.read_text());need(r['actualOriginalSceneInventorySHA256']==arq['actualOriginalSceneInventorySHA256'] and r['actualOriginalSourcePreserved']==arq['actualOriginalSourcePreserved'] and r['actualOriginalGrassPreserved']==arq['actualOriginalGrassPreserved'] and r['actualNewSoil']==arq['actualNewSoil'] and r['actualNewCrown']==arq['actualNewCrown'],'independent reopened native source custody')
  g.write_new(seal,{'kind':'Distinct actual fixed Redbud f166 physical root soil native '+a.operation,'actualNativeAuthor':r['actualNativeAuthor'],'actualIndependentReopen':r['actualIndependentReopen'],'nativeSceneSHA256':H(blend),'nativeReportSHA256':H(report),'nativeSourceScriptSHA256':SN,'sourceManifestSHA256':MH,'pins':PINS,'installedRuntimeSHA256':g.RUNTIME_SHA,'guardLogSHA256':H(log),'offlineChildProof':proof,'wholeMaster':False,'rendered':False,'artAccepted':False})
  print('REDBUD_F166_PHYSICAL_ROOT_SOIL_NATIVE_SEAL',a.operation,H(seal),flush=True)
 return 0
if __name__=='__main__':sys.exit(main())
