#!/usr/bin/env python3
"""Bounded root-coordinated actual reopened mature physical/contact scout or
same-camera crop. Source remains untouched, no native author.
"""
import argparse,fcntl,hashlib,importlib.util,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
PROBE='1b1c06a5395ac0aff4071eaa484817c9bbcccfd501c353e55f03e8591bd71ed3'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_PHYSICAL_ART_OPTIC_ONLY'
BASE={'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity','0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e'),
      'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves','d58bfba1c3b3cef70a6ca5017a72aabf36cee7c4df639f9d96e1d1c7d2239fab')}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise SystemExit('HELD: '+m)
def exact(p,h):
 need(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'wrong source '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('species',choices=BASE);p.add_argument('--view',choices=('root-original','fork-original','arm01-measured','arm02-measured','arm03-measured','bole-measured','portrait-original'),required=True);p.add_argument('--frame',type=int,required=True);p.add_argument('--match',type=Path);p.add_argument('--match-sha');p.add_argument('--master',type=Path,required=True);p.add_argument('--master-sha',required=True);p.add_argument('--stock',type=Path,required=True);p.add_argument('--stock-sha',required=True);p.add_argument('--blender',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args()
 need(a.out.is_absolute() and a.out.is_dir() and not a.out.is_symlink() and a.out.resolve().is_relative_to(ROOT/a.species),'fresh output')
 for q in (a.master,a.stock):need(q.resolve().is_relative_to(ROOT/a.species),'source outside species scope')
 gpath=ROOT/a.species/BASE[a.species][0]/'src/bounded_native_entry.py';exact(gpath,BASE[a.species][1]);s=importlib.util.spec_from_file_location('original_bounded_source',gpath);g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
 probe=HERE/'probe_reconstructed_physical_art_optic_v5.py'
 def pins():
  g.pin_all();exact(probe,PROBE);exact(a.blender,BINARY);exact(a.master,a.master_sha);exact(a.stock,a.stock_sha)
  inv={'rising-sun-redbud':('revision-c3-10-l-exact-c39-local-leaf-transfer','f6eacf7376d53a4f5ad75788098d00aa57c1f36f6c1ce244ae698fc11debc804'),'copper-beech':('revision-c2-11-1-physical-root-aperture-receipt-key-fix','4fb6183c7fe59e0df0b807e2cb5a118b403a9003cc41dd0a3c1d81f4a5aa3650')}[a.species];exact(ROOT/a.species/inv[0]/'src/parent_scene_source_inventory.py',inv[1])
  if a.view=='bole-measured' and a.species=='copper-beech':exact(HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-AXIS-V4-PROOF.json','f32960c58f706e43258476f6052db0f031eca7a6f594664c6bdcf841ff65cde3')
  if a.match:need(a.match.resolve().is_relative_to(ROOT/a.species) and a.match_sha,'actual same-species matched optic receipt');exact(a.match,a.match_sha)
  elif a.match_sha:raise SystemExit('HELD: unmatched baseline SHA')
 pins();r=a.out/'actual-physical-art-optic.json';png=a.out/'actual-physical-art-optic.png';log=a.out/'actual-physical-art-optic.log'
 need(not r.exists() and not png.exists() and not log.exists(),'fresh output')
 g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane already occupied')
  pins()
  cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(probe),'--','--species',a.species,'--master',str(a.master),'--master-sha',a.master_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--report',str(r),'--png',str(png),'--view',a.view,'--frame',str(a.frame)]
  if a.match:cmd+=['--match',str(a.match),'--match-sha',a.match_sha]
  rc=g.run(cmd,150,log,'actual-stocked-physical-art-optic',r)
  return rc if rc or png.is_file() else 77
if __name__=='__main__':sys.exit(main())
