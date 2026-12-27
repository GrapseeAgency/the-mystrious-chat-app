#!/usr/bin/env python3
"""One bounded root-only actual Redbud four-buttress native source author."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_FOUR_BUTTRESS_AUTHOR_ONLY'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
PINS={
 'patch_reconstructed_redbud_four_buttress.py':'028027bc5894fd263006a6064d7244ccc0c6848ca8371861b4cd20405cc54847',
 'redbud_integrated_four_buttress_source_v3.py':'85b11135bb43313d69b8b461e60e3922c2f6d5628bb19e11b1199749faea51c0',
 'REDBUD-FOUR-BUTTRESS-SOURCE-KEYS-V3.json':'3bb92720f04fe020f6bd3a5278f18aaa0f05671b5630290e4022eaca71fe4feb',
 'REDBUD-FOUR-BUTTRESS-SOURCE-V3.json':'f953fe352be45be531d6922503fd6ab644c90cd5be8ad106c91168482aaad449'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise SystemExit('HELD: '+m)
def exact(p,h):need(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'actual pinned source '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('--master',type=Path,required=True);p.add_argument('--author',type=Path,required=True);p.add_argument('--stock',type=Path,required=True);p.add_argument('--master-sha',required=True);p.add_argument('--author-sha',required=True);p.add_argument('--stock-sha',required=True);p.add_argument('--blender',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args()
 need(a.out.is_absolute() and a.out.is_dir() and a.out.resolve().is_relative_to(S) and not a.out.is_symlink(),'fresh species output')
 for q in (a.master,a.author,a.stock):need(q.resolve().is_relative_to(S),'actual source restricted to Redbud')
 gpath=S/'revision-c3-9-true-root-collar-continuity/src/bounded_native_entry.py';exact(gpath,'0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e')
 s=importlib.util.spec_from_file_location('original_bounded_source',gpath);g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
 def pins():
  g.pin_all();exact(a.blender,BINARY);exact(a.master,a.master_sha);exact(a.author,a.author_sha);exact(a.stock,a.stock_sha)
  for q,h in PINS.items():exact(HERE/q,h)
  exact(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src/parent_scene_source_inventory.py','f6eacf7376d53a4f5ad75788098d00aa57c1f36f6c1ce244ae698fc11debc804')
 pins();native=a.out/'Redbud-Fresh-Four-Buttress-Basal-Cambium.blend';report=a.out/'Redbud-Fresh-Four-Buttress-Basal-Cambium.author.json';log=a.out/'Redbud-Fresh-Four-Buttress-Basal-Cambium.author.log'
 need(all(not q.exists() and not q.is_symlink() for q in (native,report,log)),'fresh files only');g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane already occupied')
  pins()
  cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(HERE/'patch_reconstructed_redbud_four_buttress.py'),'--','--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--source-sha',PINS['REDBUD-FOUR-BUTTRESS-SOURCE-V3.json'],'--out',str(native),'--report',str(report)]
  rc=g.run(cmd,165,log,'fresh-redbud-four-buttress-source-author',report);return rc if rc or native.is_file() else 77
if __name__=='__main__':sys.exit(main())
