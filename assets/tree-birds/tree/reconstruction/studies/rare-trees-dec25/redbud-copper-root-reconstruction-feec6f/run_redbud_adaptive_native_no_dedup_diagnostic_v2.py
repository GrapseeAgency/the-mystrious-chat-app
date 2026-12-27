#!/usr/bin/env python3
"""Root-coordinated one read-only actual native keyframe diagnostic.
No native save, render, source mutation or retry of failed author."""
import argparse,fcntl,hashlib,importlib.util,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
TOKEN='ROOT_GRANTED_REDBUD_ACTUAL_ADAPTIVE_NO_DEDUP_DIAGNOSTIC_V2_ONLY'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
PROBE='833e87e955d3aad594e41ebdea978c26133aa6efecd4f9847ca398db93fe236b'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise SystemExit('HELD: '+m)
def exact(p,h):need(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'exact actual source '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser()
 for n in ('master','author','stock','adaptive','prior-diagnostic','blender','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha','prior-diagnostic-sha'):p.add_argument('--'+n,required=True)
 p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args()
 need(a.out.is_absolute() and a.out.is_dir() and a.out.resolve().is_relative_to(S) and not a.out.is_symlink(),'fresh species diagnostic output')
 for q in (a.master,a.author,a.stock,a.adaptive,a.prior_diagnostic):need(q.resolve().is_relative_to(S),'exact source species path')
 gp=S/'revision-c3-9-true-root-collar-continuity/src/bounded_native_entry.py';exact(gp,'0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e')
 sp=importlib.util.spec_from_file_location('original_bounded_source',gp);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g);probe=HERE/'probe_redbud_adaptive_native_no_dedup_diagnostic_v2.py'
 def pins():
  g.pin_all();exact(a.blender,BINARY);exact(probe,PROBE);exact(a.master,a.master_sha);exact(a.author,a.author_sha);exact(a.stock,a.stock_sha);exact(a.prior_diagnostic,a.prior_diagnostic_sha)
  exact(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src/parent_scene_source_inventory.py','f6eacf7376d53a4f5ad75788098d00aa57c1f36f6c1ce244ae698fc11debc804')
  exact(a.adaptive/'NEW-PRIMARY-ADAPTIVE-MATERIAL-SOURCE.json','7c4a35481777b245fd5aa61c7b1f89e01ddb1adf80a1bcbb4067f08a4207888b')
  exact(a.adaptive/'NEW-JUVENILE-ADAPTIVE-MATERIAL-KEYS.csv','7965072f5654e82b9e41e0ad1f2a7cde74b98d2baa0012ce9c182a70bbc2b7da')
 pins();log=a.out/'actual-no-dedup-diagnostic-v2.log';r=a.out/'actual-no-dedup-diagnostic-v2.json';need(not log.exists() and not r.exists(),'fresh outputs only');g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  pins();cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(probe),'--','--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--adaptive',str(a.adaptive),'--prior-diagnostic',str(a.prior_diagnostic),'--prior-diagnostic-sha',a.prior_diagnostic_sha,'--report',str(r)]
  return g.run(cmd,165,log,'actual-adaptive-native-no-dedup-diagnostic-v2-only',r)
if __name__=='__main__':sys.exit(main())
