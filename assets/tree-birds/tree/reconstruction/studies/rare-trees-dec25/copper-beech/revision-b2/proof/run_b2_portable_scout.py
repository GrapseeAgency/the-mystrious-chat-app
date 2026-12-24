#!/usr/bin/env python3
"""One actual matched Copper B2 f470 scout on the final compact neutral scene."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];guard=root/'src'/'bounded_native_entry.py'
probe=root/'proof'/'probe_b2_portable_scout.py'
GUARD='d2a65831434c354ac143d7b9304fd66874989e0b1ca6a8b3d2254dbe628af907'
PROBE='af3ad72619e1e571709ae0ab3e1b0c7c56fd3c308ce9435b9221f6f82d4519bc'
SOURCE='008f90e2309c410bb08e2a7244faff68a85d8ec71566946f3f42c03246fce734'
COMPRESSED='088c94255c441d4d52ece252ae30002aad4af42e3f09fe3beefe7e365925f893'
CLEAN='d995ba59d9bd5a25776a71100bdf1be6298869d2af927ef127b4c323dbef40fa'
PARTS='c832d661ff46626e0f805593b0ea136ffa46b6dae1f1fef5ba49f67088e042e1'
TOKEN='ROOT_GRANTED_COPPER_B2_PORTABLE_F470_SCOUT'
STEM='Copper-Beech-Crown-Continuity-B2'
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'exact regular file required')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
scene=root/'compressed-portable-v1'/(STEM+'.portable.blend')
meta=root/'compressed-portable-v1'/(STEM+'.parts-receipt.json')
def check():
 need(root.name=='revision-b2' and root.parent.name=='copper-beech','exact B2 species directory')
 need(sha(guard)==GUARD and sha(probe)==PROBE,'guard/scout source pin changed')
 need(sha(root/'SOURCE-CHECKPOINT-B2.json')==SOURCE,'sealed source release mismatch')
 need(sha(scene)==COMPRESSED and scene.stat().st_size==18057089 and sha(meta)==PARTS,'portable source/proof digest mismatch')
 r=json.loads(meta.read_text());need(r['compressedSHA256']==COMPRESSED and r['cleanRawSHA256']==CLEAN
    and r['everythingOutsideFileBrowserPathFieldByteIdentical'] is True and r['completePartReassemblyAndDecodedBytesExact'] is True,'decoded portable equivalence mismatch')
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('--blender',type=Path,required=True);p.add_argument('--permit',choices=[TOKEN],required=True);a=p.parse_args()
 check()
 sp=importlib.util.spec_from_file_location('exact_b1_guard',guard)
 w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w);w.pin_all()
 need(a.blender.is_absolute() and a.blender.name=='blender' and sha(a.blender)==w.STOCK,'pinned stock binary required')
 out=root/'scout-b2';w.OUTPUT=out;need(out.is_dir() and not out.is_symlink(),'exact isolated proof folder')
 st=STEM+'.portable.f0470.whole'
 img=out/(st+'.png');rec=out/(st+'.json');log=out/(st+'.log')
 for f in (img,rec,log):need(not f.exists() and not f.is_symlink(),'fresh matched scout only')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: native lane occupied')
  check();w.pin_all();need(sha(a.blender)==w.STOCK,'stock binary changed after lane acquisition')
  rc=w.run(['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),
      '-P',str(probe),'--','beauty','--species','copper-beech','--sha256',COMPRESSED,'--report',str(rec),
      '--out',str(img),'--shot','whole','--frame','470','--execution','BOUNDED_COPPER_B2_PORTABLE_F470_SCOUT'],150,log,'beauty-b2-portable',rec)
  if rc==0:
   need(sha(scene)==COMPRESSED and img.is_file(),'scout changed source or omitted image')
   r=json.loads(rec.read_text());need(r['sourceSHA256']==COMPRESSED and r['pngSHA256']==sha(img) and r['renderedFrame']==470,'scout receipt mismatch')
  return rc
if __name__=='__main__':sys.exit(main())
