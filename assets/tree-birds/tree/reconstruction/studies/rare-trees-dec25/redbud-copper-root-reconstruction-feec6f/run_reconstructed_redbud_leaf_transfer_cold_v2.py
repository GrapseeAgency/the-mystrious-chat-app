#!/usr/bin/env python3
"""One bounded root-only native leaf mass/terrain transfer composition.
Actual source fields were independently reproduced from a newly rebuilt
native source. Historical original graph predicates/caps retained.
"""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
PATCH='691629b0d800b29a62b47cd6882803d418d7d2309dc8a8958d3976c1ee32b8a9'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
PROOF='48a9dc3915f1d7efe5fad6018985856ae68c64870d6eeb72fe15c059e2f267fa'
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_LEAF_TRANSFER_ONLY'
PINS={
 'revision-c3-10-1-aperture-root-crest/src/leaf_mass_contact.py':'ed3a17e77c81ed09ba1a09b39c64e1cf2197d7e03cc78ac8594af36ef39f770a',
 'revision-c3-10-l-exact-c39-local-leaf-transfer/src/exact_preserved_leaf_native_graph.py':'dfb257e85135d04fd71dab01185d0c19fac7e9e6e38f2bca0594d1699f8af5d3',
 'revision-c3-10-l-exact-c39-local-leaf-transfer/src/parent_scene_source_inventory.py':'f6eacf7376d53a4f5ad75788098d00aa57c1f36f6c1ce244ae698fc11debc804',
 'revision-c3-10-actual-leaf-flight-and-soil/src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json':'4c166646a1bf778df4f02f2f69bb4391949a5f2d9f597ea842302f893b3814b3'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise SystemExit('HELD: '+m)
def exact(p,h):
 need(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'exact required source pin: '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('--master',type=Path,required=True);p.add_argument('--author',type=Path,required=True);p.add_argument('--stock',type=Path,required=True);p.add_argument('--master-sha',required=True);p.add_argument('--author-sha',required=True);p.add_argument('--stock-sha',required=True);p.add_argument('--blender',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--fixture',type=Path,required=True);p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args()
 need(a.out.is_absolute() and a.out.is_dir() and a.out.resolve().is_relative_to(S) and not a.out.is_symlink(),'fresh Redbud output directory')
 for x in (a.master,a.author,a.stock,a.fixture):need(x.resolve().is_relative_to(S),'actual source outside species')
 gpath=S/'revision-c3-9-true-root-collar-continuity/src/bounded_native_entry.py';exact(gpath,'0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e')
 spec=importlib.util.spec_from_file_location('original_bounded_source',gpath);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
 patch=HERE/'patch_reconstructed_redbud_leaf_transfer_v2.py'
 fixture_sha=H(a.fixture);exact(HERE/'cold_receipt_validation.py','7f90d2784ea0c5f463ab97a1c9571ed9a6882d9627727704e4fa202967d53715')
 sys.path.insert(0,str(HERE));from cold_receipt_validation import leaf
 def pins():
  g.pin_all();exact(patch,PATCH);exact(a.blender,BINARY);exact(a.master,a.master_sha);exact(a.author,a.author_sha);exact(a.stock,a.stock_sha);exact(a.fixture,fixture_sha);exact(HERE/'cold_receipt_validation.py','7f90d2784ea0c5f463ab97a1c9571ed9a6882d9627727704e4fa202967d53715')
  for path,h in PINS.items():exact(S/path,h)
  rec=leaf('redbud-leaf',a.fixture,master=a.master,stock=a.stock);need(rec['actualFreshNativeSHA256']==a.master_sha and rec['actualCurrentNativeStockSHA256']==a.stock_sha and rec['all14870OriginalDirectLeafActorFieldsRecreated'],'actual pure leaf fixture custody')
  for v in rec['actualLocalNumericTables'].values():
   q=a.fixture.parent/v['actualFixtureSourcePath'];need(q.resolve().parent==a.fixture.parent/'field-fixtures' and q.stat().st_size==v['actualFixtureSourceBytes'],'numeric table path/size');exact(q,v['actualFixtureSourceSHA256'])
 pins()
 native=a.out/'Rising-Sun-Redbud-Fresh-Reconstructed-Root-And-Leaf-Transfer.blend';receipt=a.out/'Rising-Sun-Redbud-Fresh-Reconstructed-Root-And-Leaf-Transfer.author.json';log=a.out/'Rising-Sun-Redbud-Fresh-Reconstructed-Root-And-Leaf-Transfer.author.log'
 need(all(not x.exists() and not x.is_symlink() for x in (native,receipt,log)),'fresh output')
 g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane already occupied')
  pins()
  cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(patch),'--','--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--fixture',str(a.fixture),'--fixture-sha',fixture_sha,'--out',str(native),'--report',str(receipt)]
  rc=g.run(cmd,165,log,'fresh-reconstructed-redbud-leaf-transfer-v2-import-path-repair',receipt)
  return rc if rc or native.is_file() else 77
if __name__=='__main__':sys.exit(main())
