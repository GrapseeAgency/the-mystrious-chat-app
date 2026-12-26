#!/usr/bin/env python3
"""One bounded, root-coordinated fresh native root derivative. No action on import."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
PATCH='4555de8973d70ae30a605a98418e72b515de07e85fbdca5fb24b1deaa28ac70f'
REPLAY='2308f70e605b1eb669a003e54e501155b0773588d7e0b6fc67261d1e65910cfd'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_NATIVE_ROOT_PATCH_ONLY'
BASE={'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity','0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e','REDBUD-EXACT-ROOT-REPLAY-V2.json','f4b567672bd170e4c93edbc2cb2a68fb16d97d3139ae778c1ba70a1d89d06b23'),
      'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves','d58bfba1c3b3cef70a6ca5017a72aabf36cee7c4df639f9d96e1d1c7d2239fab','COPPER-EXACT-ROOT-REPLAY.json','ef59ba4d0a7a6c9d10b8069dc8f8882237cbc4c914148f227fdfe7342427f927')}
PINS={
 'copper-beech/revision-c2-11-1-physical-root-aperture-receipt-key-fix/src/parent_scene_source_inventory.py':'4fb6183c7fe59e0df0b807e2cb5a118b403a9003cc41dd0a3c1d81f4a5aa3650',
 'copper-beech/revision-c2-11-1-physical-root-aperture-receipt-key-fix/src/PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json':'65e23145a80e0b91d4b8e0e8d22742eeb458547c1505f6c27d4942ff8ed2dbbf',
 'copper-beech/revision-c2-11-1-physical-root-aperture-receipt-key-fix/src/ROOT-LOCAL-EXACT-PHYSICAL-COORDINATES.csv':'5e72b48cf2941c0cd64cb18f37b205393d3cbf097c6d8d9450fda6b74ba4b749',
 'rising-sun-redbud/revision-c3-10-1-aperture-root-crest/src/ROOT03-EXPOSED-CREST-POLICY.json':'c3ee32fe930ec1a58ebaaf418dcc3bfaeff1be41041ac293e4049f39e06604d5',
 'rising-sun-redbud/revision-c3-10-1-aperture-root-crest/src/root_crest_author.py':'754ba6ee93d15288fa2fc0a7d9e72fc404d6c93c9a4d6c41186c5a79c96d478c',
 'rising-sun-redbud/revision-c3-10-1-aperture-root-crest/src/root_plate_crest_candidate_v2.py':'02b0d49650fe348b9b8f6b6d6244bb7f47ce290cc46ba87034b47e9c8c95cecc',
 'rising-sun-redbud/revision-c3-10-1-aperture-root-crest/src/leaf_mass_contact.py':'ed3a17e77c81ed09ba1a09b39c64e1cf2197d7e03cc78ac8594af36ef39f770a'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise SystemExit('HELD: '+m)
def exact(p,h):
 need(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'wrong or absent source pin: '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('species',choices=BASE);p.add_argument('--master',type=Path,required=True);p.add_argument('--author',type=Path,required=True);p.add_argument('--stock',type=Path,required=True);p.add_argument('--master-sha',required=True);p.add_argument('--author-sha',required=True);p.add_argument('--stock-sha',required=True);p.add_argument('--blender',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args()
 need(a.out.is_absolute() and a.out.is_dir() and a.out.resolve().is_relative_to(ROOT/a.species) and not a.out.is_symlink(),'fresh species-local output directory required')
 for source in (a.master,a.author,a.stock):need(source.resolve().is_relative_to(ROOT/a.species),'actual source unexpected location')
 gpath=ROOT/a.species/BASE[a.species][0]/'src/bounded_native_entry.py';exact(gpath,BASE[a.species][1])
 s=importlib.util.spec_from_file_location('original_bounded_source',gpath);g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
 patch=HERE/'patch_reconstructed_native_root.py';r=HERE/BASE[a.species][2];rh=BASE[a.species][3]
 def all_pins():
  g.pin_all();exact(patch,PATCH);exact(HERE/'replay_surviving_root_source_v2.py',REPLAY);exact(a.blender,BINARY);exact(r,rh)
  exact(a.master,a.master_sha);exact(a.author,a.author_sha);exact(a.stock,a.stock_sha)
  for path,h in PINS.items():exact(ROOT/path,h)
 all_pins()
 stem=('Rising-Sun-Redbud' if a.species=='rising-sun-redbud' else 'Copper-Beech')+'-Fresh-Reconstructed-Physical-Root'
 native=a.out/(stem+'.blend');receipt=a.out/(stem+'.author.json');log=a.out/(stem+'.author.log')
 need(all(not q.exists() and not q.is_symlink() for q in (native,receipt,log)),'fresh additive output only')
 g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane already occupied')
  all_pins()
  cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(patch),'--','--species',a.species,'--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--replay-receipt',str(r),'--replay-sha',rh,'--out',str(native),'--report',str(receipt)]
  rc=g.run(cmd,165,log,'fresh-reconstructed-native-root-author',receipt)
  return rc if rc or native.is_file() else 77
if __name__=='__main__':sys.exit(main())
