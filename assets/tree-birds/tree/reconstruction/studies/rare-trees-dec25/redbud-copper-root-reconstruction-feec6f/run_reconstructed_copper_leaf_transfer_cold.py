#!/usr/bin/env python3
"""One bounded root-only actual Copper detached leaf source composition.
Native graph matches all true existing petiole pivots, donors and 22 exact
new physical per-row fields, old graphs retained disabled, no redraw.
"""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'copper-beech'
PATCH='89a9cbd58c209e77e923140409635c56c8ea8e71d32fe34f409df5a8cfd5dc42'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
PROOF='cf4090072e5dbd50532954c7c8f343147b595188b96529996ad26f694eb0385b'
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_COPPER_DETACHED_LEAF_TRANSFER_ONLY'
PINS={
 'revision-c2-10-2-exact-c29-local-transfer-patch/src/exact_detached_native_graph.py':'932ccfa3a2997148ec3cceb638b2b45976f295163753888185b43a90042a5885',
 'revision-c2-10-2-exact-c29-local-transfer-patch/src/parent_scene_source_inventory.py':'4fb6183c7fe59e0df0b807e2cb5a118b403a9003cc41dd0a3c1d81f4a5aa3650',
 'revision-c2-10-2-exact-c29-local-transfer-patch/src/detached_petiole_transfer.py':'263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a',
 'revision-c2-10-2-exact-c29-local-transfer-patch/src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json':'fb7aebb8572c75c4141ab8b999b81ff33d01643865e987ba05d3457feebb4483'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise SystemExit('HELD: '+m)
def exact(p,h):need(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'exact required source pin: '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('--master',type=Path,required=True);p.add_argument('--author',type=Path,required=True);p.add_argument('--stock',type=Path,required=True);p.add_argument('--master-sha',required=True);p.add_argument('--author-sha',required=True);p.add_argument('--stock-sha',required=True);p.add_argument('--blender',type=Path,required=True);p.add_argument('--fixture',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args()
 need(a.out.is_absolute() and a.out.is_dir() and a.out.resolve().is_relative_to(S) and not a.out.is_symlink(),'fresh Copper local output')
 for q in (a.master,a.author,a.stock,a.fixture):need(q.resolve().is_relative_to(S),'actual source outside Copper')
 gpath=S/'revision-c2-9-persistent-spray-wood-node-leaves/src/bounded_native_entry.py';exact(gpath,'d58bfba1c3b3cef70a6ca5017a72aabf36cee7c4df639f9d96e1d1c7d2239fab')
 spec=importlib.util.spec_from_file_location('original_bounded_source',gpath);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
 patch=HERE/'patch_reconstructed_copper_leaf_transfer.py'
 fixture_sha=H(a.fixture);exact(HERE/'cold_receipt_validation.py','7f90d2784ea0c5f463ab97a1c9571ed9a6882d9627727704e4fa202967d53715')
 sys.path.insert(0,str(HERE));from cold_receipt_validation import leaf
 def pins():
  g.pin_all();exact(patch,PATCH);exact(a.blender,BINARY);exact(a.master,a.master_sha);exact(a.author,a.author_sha);exact(a.stock,a.stock_sha);exact(a.fixture,fixture_sha);exact(HERE/'cold_receipt_validation.py','7f90d2784ea0c5f463ab97a1c9571ed9a6882d9627727704e4fa202967d53715')
  for path,h in PINS.items():exact(S/path,h)
  proof=leaf('copper-leaf',a.fixture);stock=json.loads(a.stock.read_text());author=json.loads(a.author.read_text())
  need(proof['actualAllSourceFieldHashesMatched'] and proof['actualAllOriginalDetachedRepresentativeRows']==11988,'actual all source field replay')
  if stock['stage']=='root-refined':need(proof['actualFreshNativeSHA256']==a.master_sha and proof['actualFreshNativeStockSHA256']==a.stock_sha,'actual root source lineage')
  else:need(stock['stage']=='four-sector' and author['actualFreshFourSectorNativeSource']['actualFreshCurrentRootParentSHA256']==proof['actualFreshNativeSHA256'] and author['actualFreshFourSectorNativeSource']['actualFreshCurrentRootStockSHA256']==proof['actualFreshNativeStockSHA256'] and author['actualFreshFourSectorNativeSource']['actualAllOtherEditableSourceFieldsExact'],'actual composed fresh four-sector source lineage')
  for v in proof['actualAllFieldFixtures'].values():
   q=a.fixture.parent/v['actualFixtureSourcePath'];need(q.resolve().parent==a.fixture.parent/'field-fixtures' and q.stat().st_size==v['actualFixtureSourceBytes'],'numeric table path/size');exact(q,v['actualFixtureSourceSHA256'])
 pins();stem='Copper-Beech-Fresh-Reconstructed-Root-And-Detached-Transfer';native=a.out/(stem+'.blend');report=a.out/(stem+'.author.json');log=a.out/(stem+'.author.log')
 need(all(not q.exists() and not q.is_symlink() for q in (native,report,log)),'fresh output')
 g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane already occupied')
  pins()
  cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(patch),'--','--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--fixture',str(a.fixture),'--fixture-sha',fixture_sha,'--out',str(native),'--report',str(report)]
  rc=g.run(cmd,165,log,'fresh-reconstructed-copper-detached-transfer',report);return rc if rc or native.is_file() else 77
if __name__=='__main__':sys.exit(main())
