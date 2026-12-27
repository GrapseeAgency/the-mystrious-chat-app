#!/usr/bin/env python3
"""One root-coordinated, offline, bounded independent saved-scene stock reopen."""
import argparse,fcntl,hashlib,importlib.util,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_PHYSICAL_BARK_RELIEF_V10_1_EXACT_AXIS_STOCK_ONLY'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
SPEC={'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity','0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e','revision-c3-10-l-exact-c39-local-leaf-transfer','f6eacf7376d53a4f5ad75788098d00aa57c1f36f6c1ce244ae698fc11debc804','Redbud'),'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves','d58bfba1c3b3cef70a6ca5017a72aabf36cee7c4df639f9d96e1d1c7d2239fab','revision-c2-11-1-physical-root-aperture-receipt-key-fix','4fb6183c7fe59e0df0b807e2cb5a118b403a9003cc41dd0a3c1d81f4a5aa3650','Copper-Beech')}
PINS={'bark_local_species_finish.py':'2f209604f01dea07bf4916f4a7bef5d390d093431b124cb542be91d502b81a28','BARK-LOCAL-SPECIES-FINISH-SOURCE.json':'63d5c660805d03a6ca8aff8fc4160327516efdccf344fe5cd369ff4017a351b0','probe_reconstructed_redbud_physical_bark_relief_v10_1_exact_axis.py':'67e7cb95c2a422eb941da98567ea7b629c8023465fd08a5cc3b9df43ca55c73f'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise SystemExit('HELD: '+m)
def exact(p,h):need(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'exact input '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('--species',choices=('rising-sun-redbud',),required=True)
 for n in ('master','author','blender','diagnostic','comparison','axis-fixture','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','diagnostic-sha','comparison-sha','axis-fixture-sha'):p.add_argument('--'+n,required=True)
 p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args();s=ROOT/a.species;base,sha,inv,ih,stem=SPEC[a.species]
 need(a.out.is_absolute() and a.out.is_dir() and a.out.resolve().is_relative_to(s) and not a.out.is_symlink(),'fresh species output')
 for q in (a.master,a.author,a.diagnostic,a.comparison,a.axis_fixture):need(q.resolve().is_relative_to(s),'all input restricted to species')
 gpath=s/base/'src/bounded_native_entry.py';exact(gpath,sha);sp=importlib.util.spec_from_file_location('original_bounded_source',gpath);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
 def pins():
  g.pin_all();exact(a.blender,BINARY);exact(a.master,a.master_sha);exact(a.author,a.author_sha);exact(a.diagnostic,a.diagnostic_sha);exact(a.comparison,a.comparison_sha);exact(a.axis_fixture,a.axis_fixture_sha)
  for q,h in PINS.items():exact(HERE/q,h)
  exact(s/inv/'src/parent_scene_source_inventory.py',ih)
  exact(ROOT/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/bark_axis_texture.py','d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9')
 pins();receipt=a.out/(stem+'-Fresh-Physical-Bark-Relief.stock.json');log=a.out/(stem+'-Fresh-Physical-Bark-Relief.stock.log')
 need(all(not q.exists() and not q.is_symlink() for q in (receipt,log)),'fresh files only');g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  pins();cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(HERE/'probe_reconstructed_redbud_physical_bark_relief_v10_1_exact_axis.py'),'--','--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--diagnostic',str(a.diagnostic),'--diagnostic-sha',a.diagnostic_sha,'--comparison',str(a.comparison),'--comparison-sha',a.comparison_sha,'--axis-fixture',str(a.axis_fixture),'--axis-fixture-sha',a.axis_fixture_sha,'--report',str(receipt)]
  return g.run(cmd,100,log,'fresh-redbud-physical-bark-relief-v10-1-exact-axis-independent-stock',receipt)
if __name__=='__main__':sys.exit(main())
