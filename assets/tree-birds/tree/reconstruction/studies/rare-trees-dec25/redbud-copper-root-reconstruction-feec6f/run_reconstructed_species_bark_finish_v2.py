#!/usr/bin/env python3
"""One root-coordinated, offline, bounded material-only native author."""
import argparse,fcntl,hashlib,importlib.util,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_SPECIES_BARK_FINISH_AUTHOR_ONLY'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
SPEC={'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity','0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e','revision-c3-10-l-exact-c39-local-leaf-transfer','f6eacf7376d53a4f5ad75788098d00aa57c1f36f6c1ce244ae698fc11debc804','Redbud'),'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves','d58bfba1c3b3cef70a6ca5017a72aabf36cee7c4df639f9d96e1d1c7d2239fab','revision-c2-11-1-physical-root-aperture-receipt-key-fix','4fb6183c7fe59e0df0b807e2cb5a118b403a9003cc41dd0a3c1d81f4a5aa3650','Copper-Beech')}
PINS={'bark_local_species_finish.py':'2f209604f01dea07bf4916f4a7bef5d390d093431b124cb542be91d502b81a28','BARK-LOCAL-SPECIES-FINISH-SOURCE.json':'63d5c660805d03a6ca8aff8fc4160327516efdccf344fe5cd369ff4017a351b0','patch_reconstructed_species_bark_finish_v2.py':'c3e2215944768545251a8e7c89a86f54f2c0647e0f7b1e512e77cd09bca4ef8b'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise SystemExit('HELD: '+m)
def exact(p,h):need(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'exact input '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(SPEC),required=True)
 for n in ('master','author','stock','blender','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha'):p.add_argument('--'+n,required=True)
 p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args();s=ROOT/a.species;base,sha,inv,ih,stem=SPEC[a.species]
 need(a.out.is_absolute() and a.out.is_dir() and a.out.resolve().is_relative_to(s) and not a.out.is_symlink(),'fresh species output')
 for q in (a.master,a.author,a.stock):need(q.resolve().is_relative_to(s),'all input restricted to species')
 gpath=s/base/'src/bounded_native_entry.py';exact(gpath,sha);sp=importlib.util.spec_from_file_location('original_bounded_source',gpath);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
 def pins():
  g.pin_all();exact(a.blender,BINARY);exact(a.master,a.master_sha);exact(a.author,a.author_sha);exact(a.stock,a.stock_sha)
  for q,h in PINS.items():exact(HERE/q,h)
  if a.species=='rising-sun-redbud':exact(HERE/'REDBUD-LOCAL-BARK-AXIS-PROOF.json','c7721ec312d48402309fa6dd45f97d93bd2c6ac564ab5926707e4bde6c0002ca')
  else:exact(HERE/'COPPER-LOCAL-BARK-AXIS-PROOF.json','ba9b605e71af6bc286f6d80b6df70a5fdcc2cdffc8f5b2853f6489a8bee6310e')
  exact(s/inv/'src/parent_scene_source_inventory.py',ih)
  exact(ROOT/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/bark_axis_texture.py','d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9')
 pins();native=a.out/(stem+'-Fresh-Local-Bark-Finish.blend');receipt=a.out/(stem+'-Fresh-Local-Bark-Finish.author.json');log=a.out/(stem+'-Fresh-Local-Bark-Finish.author.log')
 need(all(not q.exists() and not q.is_symlink() for q in (native,receipt,log)),'fresh files only');g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  pins();cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(HERE/'patch_reconstructed_species_bark_finish_v2.py'),'--','--species',a.species,'--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--out',str(native),'--report',str(receipt)]
  rc=g.run(cmd,165,log,'fresh-species-local-bark-source-author',receipt);return rc if rc or native.is_file() else 77
if __name__=='__main__':sys.exit(main())
