#!/usr/bin/env python3
"""One actual matched Copper B1 f470 scout on the final compact neutral scene."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];guard=root/'src'/'bounded_native_entry.py'
probe=root/'proof'/'probe_b1_portable_scout.py'
GUARD='e8d1b1c4e32cbabd78c529cdd15dc37cf019d832c5df05b9846cfdeb947d6544'
PROBE='6ba1a88ddca4c5778ea2bc309ca1a8bbc736f21effaad9974d518ec810a4563e'
SOURCE='a311a4a48b659f97802b28cfbf50ad3c59e29c9c1e1b08d6fca1ee1943d305dd'
COMPRESSED='7188131ad7503571d51ff12a2d5b072a781e318b5178e92363dd7a60190b1a2e'
CLEAN='ce71024726cc0c0aec8ef50b2352ad4c4bb1bdc9c2dc3f1877bef6c447add47a'
PARTS='29a66e5ff2e3d5042f20c4d0d6683135c0ca06de7d4b0176c2dc4f6a44b24ec3'
TOKEN='ROOT_GRANTED_COPPER_B1_PORTABLE_F470_SCOUT'
STEM='Copper-Beech-Crown-Continuity-B1'
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'exact regular file required')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
scene=root/'compressed-portable-v1'/(STEM+'.portable.blend')
meta=root/'compressed-portable-v1'/(STEM+'.parts-receipt.json')
def check():
 need(root.name=='revision-b1' and root.parent.name=='copper-beech','exact B1 species directory')
 need(sha(guard)==GUARD and sha(probe)==PROBE,'guard/scout source pin changed')
 need(sha(root/'SOURCE-CHECKPOINT-B1.json')==SOURCE,'sealed source release mismatch')
 need(sha(scene)==COMPRESSED and scene.stat().st_size==15174756 and sha(meta)==PARTS,'portable source/proof digest mismatch')
 r=json.loads(meta.read_text());need(r['compressedSHA256']==COMPRESSED and r['cleanRawSHA256']==CLEAN
    and r['everythingOutsideFileBrowserPathFieldByteIdentical'] is True and r['completePartReassemblyAndDecodedBytesExact'] is True,'decoded portable equivalence mismatch')
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('--blender',type=Path,required=True);p.add_argument('--permit',choices=[TOKEN],required=True);a=p.parse_args()
 check()
 sp=importlib.util.spec_from_file_location('exact_b1_guard',guard)
 w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w);w.pin_all()
 need(a.blender.is_absolute() and a.blender.name=='blender' and sha(a.blender)==w.STOCK,'pinned stock binary required')
 out=root/'scout-b1';w.OUTPUT=out;need(out.is_dir() and not out.is_symlink(),'exact isolated proof folder')
 st=STEM+'.portable.f0470.whole'
 img=out/(st+'.png');rec=out/(st+'.json');log=out/(st+'.log')
 for f in (img,rec,log):need(not f.exists() and not f.is_symlink(),'fresh matched scout only')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: native lane occupied')
  check();w.pin_all();need(sha(a.blender)==w.STOCK,'stock binary changed after lane acquisition')
  rc=w.run(['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),
      '-P',str(probe),'--','beauty','--species','copper-beech','--sha256',COMPRESSED,'--report',str(rec),
      '--out',str(img),'--shot','whole','--frame','470','--execution','BOUNDED_COPPER_B1_PORTABLE_F470_SCOUT'],150,log,'beauty-b1-portable',rec)
  if rc==0:
   need(sha(scene)==COMPRESSED and img.is_file(),'scout changed source or omitted image')
   r=json.loads(rec.read_text());need(r['sourceSHA256']==COMPRESSED and r['pngSHA256']==sha(img) and r['renderedFrame']==470,'scout receipt mismatch')
  return rc
if __name__=='__main__':sys.exit(main())
