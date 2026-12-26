#!/usr/bin/env python3
"""One bounded root-only actual Copper four-sector native source author."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'copper-beech'
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_COPPER_FOUR_SECTOR_AUTHOR_ONLY'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
PINS={
 'patch_reconstructed_copper_four_sector.py':'387d1aaffe0aa6f2686230f9ab7b1822bf8cdb4c8b7772cacd3079dba341efff',
 'copper_four_sector_basal_source.py':'daecdf0896d023a9247a5bc24d2b424cc141a410df0f463b9444ff5b5dca6577',
 'replay_surviving_root_source_v2.py':'2308f70e605b1eb669a003e54e501155b0773588d7e0b6fc67261d1e65910cfd',
 'COPPER-FOUR-SECTOR-BASAL-SOURCE.json':'60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise SystemExit('HELD: '+m)
def exact(p,h):need(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'actual pinned source '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('--master',type=Path,required=True);p.add_argument('--author',type=Path,required=True);p.add_argument('--stock',type=Path,required=True);p.add_argument('--master-sha',required=True);p.add_argument('--author-sha',required=True);p.add_argument('--stock-sha',required=True);p.add_argument('--blender',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args()
 need(a.out.is_absolute() and a.out.is_dir() and a.out.resolve().is_relative_to(S) and not a.out.is_symlink(),'fresh species output')
 for q in (a.master,a.author,a.stock):need(q.resolve().is_relative_to(S),'actual source restricted to Copper')
 gpath=S/'revision-c2-9-persistent-spray-wood-node-leaves/src/bounded_native_entry.py';exact(gpath,'d58bfba1c3b3cef70a6ca5017a72aabf36cee7c4df639f9d96e1d1c7d2239fab')
 s=importlib.util.spec_from_file_location('original_bounded_source',gpath);g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
 def pins():
  g.pin_all();exact(a.blender,BINARY);exact(a.master,a.master_sha);exact(a.author,a.author_sha);exact(a.stock,a.stock_sha)
  for q,h in PINS.items():exact(HERE/q,h)
  exact(S/'revision-c2-11-1-physical-root-aperture-receipt-key-fix/src/parent_scene_source_inventory.py','4fb6183c7fe59e0df0b807e2cb5a118b403a9003cc41dd0a3c1d81f4a5aa3650')
 pins();native=a.out/'Copper-Beech-Fresh-Four-Sector-Basal-Cambium.blend';report=a.out/'Copper-Beech-Fresh-Four-Sector-Basal-Cambium.author.json';log=a.out/'Copper-Beech-Fresh-Four-Sector-Basal-Cambium.author.log'
 need(all(not q.exists() and not q.is_symlink() for q in (native,report,log)),'fresh files only');g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane already occupied')
  pins()
  cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(HERE/'patch_reconstructed_copper_four_sector.py'),'--','--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--out',str(native),'--report',str(report)]
  rc=g.run(cmd,165,log,'fresh-copper-four-sector-source-author',report);return rc if rc or native.is_file() else 77
if __name__=='__main__':sys.exit(main())
