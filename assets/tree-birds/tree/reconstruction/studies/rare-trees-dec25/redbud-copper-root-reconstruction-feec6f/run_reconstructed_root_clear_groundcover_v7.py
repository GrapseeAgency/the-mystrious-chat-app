#!/usr/bin/env python3
"""One root-coordinated, offline, bounded groundcover-only native author."""
import argparse,fcntl,hashlib,importlib.util,sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_ROOT_CLEAR_GROUNDCOVER_AUTHOR_ONLY'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
SPEC={'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity','0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e','revision-c3-10-l-exact-c39-local-leaf-transfer','f6eacf7376d53a4f5ad75788098d00aa57c1f36f6c1ce244ae698fc11debc804','Redbud'),'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves','d58bfba1c3b3cef70a6ca5017a72aabf36cee7c4df639f9d96e1d1c7d2239fab','revision-c2-11-1-physical-root-aperture-receipt-key-fix','4fb6183c7fe59e0df0b807e2cb5a118b403a9003cc41dd0a3c1d81f4a5aa3650','Copper-Beech')}
PINS={'build_root_clear_near_groundcover_source_v3.py':'6b6993326054388b6dc9fc4423fdc3addeaf994a4403d37c13174b64a76399b9','patch_reconstructed_root_clear_groundcover_v7.py':'281052ab6fc915a42ade49a7bb26dd8238d5894e6e5e533ad4d855b15dc26515'}
CACHE={'rising-sun-redbud':'bb60d7dcfd7e3d33dd7c016447f1652e7d4a63e5ef8f9f79e732ad5351e35fa1','copper-beech':'6c0b8ccee3b4ffe96a188b8b750772c911861cc2e8c5ee842a3a56e061623922'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise SystemExit('HELD: '+m)
def exact(p,h):need(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'exact input '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(SPEC),required=True)
 for n in ('master','author','stock','blender','cache','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha'):p.add_argument('--'+n,required=True)
 p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args();s=ROOT/a.species;base,sha,inv,ih,stem=SPEC[a.species]
 need(a.out.is_absolute() and a.out.is_dir() and a.out.resolve().is_relative_to(s) and not a.out.is_symlink(),'fresh species output')
 for q in (a.master,a.author,a.stock,a.cache):need(q.resolve().is_relative_to(s),'all input restricted to species')
 gpath=s/base/'src/bounded_native_entry.py';exact(gpath,sha);sp=importlib.util.spec_from_file_location('original_bounded_source',gpath);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
 def pins():
  g.pin_all();exact(a.blender,BINARY);exact(a.master,a.master_sha);exact(a.author,a.author_sha);exact(a.stock,a.stock_sha)
  for q,h in PINS.items():exact(HERE/q,h)
  if a.species=='rising-sun-redbud':exact(HERE/'REDBUD-PHYSICAL-BARK-V9-GROUNDCOVER-COMPATIBILITY-PROOF.json','7926c1dae29c0f69dd8fd801177673def85f69234083acd55817fb7a985c2607')
  elif a.species=='copper-beech':exact(HERE/'COPPER-FAGUS-PHYSICAL-V3-GROUNDCOVER-COMPATIBILITY-PROOF.json','99a192635aabba953b60af9a33e6d17e1bafa59f49e44c02ec82d375f0e1a731')
  if a.species=='rising-sun-redbud':exact(HERE/'REDBUD-PHYSICAL-BARK-V10-GROUNDCOVER-COMPATIBILITY-PROOF.json','49c91e4fe9bde995b542bbdf59b8da741ca2e5be997d63f098093ad8e899e9f2')
  elif a.species=='copper-beech':exact(HERE/'COPPER-FAGUS-PHYSICAL-V4-GROUNDCOVER-COMPATIBILITY-PROOF.json','ecd4ec2da31603d019834cd875b5246738c5d1b49365057f2f31356bb25a0a6c');exact(HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-GROUNDCOVER-V9-PROOF.json','17780ed50f7183e581e09de5154b44a16209452c7552c41b651508cb8b7f1a14')
  if a.species=='rising-sun-redbud':exact(HERE/'REDBUD-ROOT03-CREST-TAPER-V3-GROUNDCOVER-COMPATIBILITY-PROOF.json','67b15a6573b19ca62d9a7fd5494d5c64723a962dd11fde57317eb0dc256886de');exact(HERE/'REDBUD-ROOT03-NATURAL-CREST-BURIAL-GROUNDCOVER-V4-3-PROOF.json','390cf297b13d76f4b784a9a60dca5cfcb983473c7bf3a77db67b23812ea76f79')
  proof=a.cache/'ROOT-CLEAR-GROUNDCOVER-SOURCE.json';exact(proof,CACHE[a.species]);z=json.loads(proof.read_text())
  for f,r in z['cache_files'].items():exact(a.cache/f,r['sha256'])
  exact(s/inv/'src/parent_scene_source_inventory.py',ih)
  exact(ROOT/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/bark_axis_texture.py','d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9')
 pins();native=a.out/(stem+'-Fresh-Root-Clear-Groundcover.blend');receipt=a.out/(stem+'-Fresh-Root-Clear-Groundcover.author.json');log=a.out/(stem+'-Fresh-Root-Clear-Groundcover.author.log')
 need(all(not q.exists() and not q.is_symlink() for q in (native,receipt,log)),'fresh files only');g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  pins();cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(HERE/'patch_reconstructed_root_clear_groundcover_v7.py'),'--','--species',a.species,'--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--cache',str(a.cache),'--out',str(native),'--report',str(receipt)]
  rc=g.run(cmd,165,log,'fresh-root-clear-groundcover-author',receipt);return rc if rc or native.is_file() else 77
if __name__=='__main__':sys.exit(main())
