#!/usr/bin/env python3
"""One actual matched Redbud B1 f347 scout on the final compact neutral scene."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];guard=root/'src'/'bounded_native_entry.py'
probe=root/'proof'/'probe_b1_portable_scout.py'
GUARD='e8d1b1c4e32cbabd78c529cdd15dc37cf019d832c5df05b9846cfdeb947d6544'
PROBE='0cfdeb00f7911fe014b5f8cc17dc04ba0cbdf070ec484735ec4875e991f0e385'
SOURCE='be3ec9b9435f6c3941c0689c02b34e1a9a887acfb88ee8a0d420fdeda27f3773'
COMPRESSED='78dfb413472d2e9dfabb76b9a226e0c4521643e7ea0db7fcbc55cc153d391bde'
CLEAN='938d290e5ae8742ab5e5ba85a45ab6ec394f34502a55b0ee3853c78131665f56'
PARTS='76c921a925226c8d0086ac05e11dbc24169d0dc4ba0bb949ab2397ef101ff984'
TOKEN='ROOT_GRANTED_REDBUD_B1_PORTABLE_F347_SCOUT'
STEM='Rising-Sun-Redbud-Crown-Continuity-B1'
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'exact regular file required')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
scene=root/'compressed-portable-v1'/(STEM+'.portable.blend')
meta=root/'compressed-portable-v1'/(STEM+'.parts-receipt.json')
def check():
 need(root.name=='revision-b1' and root.parent.name=='rising-sun-redbud','exact B1 species directory')
 need(sha(guard)==GUARD and sha(probe)==PROBE,'guard/scout source pin changed')
 need(sha(root/'SOURCE-CHECKPOINT-B1.json')==SOURCE,'sealed source release mismatch')
 need(sha(scene)==COMPRESSED and scene.stat().st_size==9679198 and sha(meta)==PARTS,'portable source/proof digest mismatch')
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
 st=STEM+'.portable.f0347.whole'
 img=out/(st+'.png');rec=out/(st+'.json');log=out/(st+'.log')
 for f in (img,rec,log):need(not f.exists() and not f.is_symlink(),'fresh matched scout only')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: native lane occupied')
  check();w.pin_all();need(sha(a.blender)==w.STOCK,'stock binary changed after lane acquisition')
  rc=w.run(['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),
      '-P',str(probe),'--','beauty','--species','rising-sun-redbud','--sha256',COMPRESSED,'--report',str(rec),
      '--out',str(img),'--shot','whole','--frame','347','--execution','BOUNDED_REDBUD_B1_PORTABLE_F347_SCOUT'],150,log,'beauty-b1-portable',rec)
  if rc==0:
   need(sha(scene)==COMPRESSED and img.is_file(),'scout changed source or omitted image')
   r=json.loads(rec.read_text());need(r['sourceSHA256']==COMPRESSED and r['pngSHA256']==sha(img) and r['renderedFrame']==347,'scout receipt mismatch')
  return rc
if __name__=='__main__':sys.exit(main())
