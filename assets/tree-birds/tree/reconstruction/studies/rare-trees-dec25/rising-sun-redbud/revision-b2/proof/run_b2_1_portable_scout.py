#!/usr/bin/env python3
"""One actual matched Redbud B2 f347 scout on the final compact neutral scene."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];guard=root/'src'/'bounded_native_entry.py'
probe=root/'proof'/'probe_b2_portable_scout.py'
GUARD='f06df8a76a1349ebd08426a8487ef4258906a99d6d0a299a722af594e5be2fe4'
PROBE='30badf6fd9f6b0b1a22543e5e9f4467b2960933b73dffb4924cc09bfe04bad89'
SOURCE='7132dabc0f5e40b236cb499560645da1344c6cc54b4aef3d21c3283613faf855'
COMPRESSED='5e9427f31676ac796670911e879bd733b7edb346e38193d005ec377da19fc708'
CLEAN='ffcaf1b3c751abfad11319846a88fdf06665dad305ce97777debe9b890f15ac3'
PARTS='a079e8864d321fe68a9014227774d10d5fe8fc21fa7f3334c4886635cca02da0'
TOKEN='ROOT_GRANTED_REDBUD_B2_PORTABLE_F347_SCOUT'
STEM='Rising-Sun-Redbud-Crown-Continuity-B2'
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'exact regular file required')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
scene=root/'compressed-portable-v1'/(STEM+'.portable.blend')
meta=root/'compressed-portable-v1'/(STEM+'.parts-receipt.json')
def check():
 need(root.name=='revision-b2' and root.parent.name=='rising-sun-redbud','exact B2 species directory')
 need(sha(guard)==GUARD and sha(probe)==PROBE,'guard/scout source pin changed')
 need(sha(root/'SOURCE-CHECKPOINT-B2.json')==SOURCE,'sealed source release mismatch')
 need(sha(scene)==COMPRESSED and scene.stat().st_size==9916324 and sha(meta)==PARTS,'portable source/proof digest mismatch')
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
 st=STEM+'.portable.f0347.whole'
 img=out/(st+'.png');rec=out/(st+'.json');log=out/(st+'.log')
 for f in (img,rec,log):need(not f.exists() and not f.is_symlink(),'fresh matched scout only')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: native lane occupied')
  check();w.pin_all();need(sha(a.blender)==w.STOCK,'stock binary changed after lane acquisition')
  rc=w.run(['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),
      '-P',str(probe),'--','beauty','--species','rising-sun-redbud','--sha256',COMPRESSED,'--report',str(rec),
      '--out',str(img),'--shot','whole','--frame','347','--execution','BOUNDED_REDBUD_B2_PORTABLE_F347_SCOUT'],150,log,'beauty-b2-portable',rec)
  if rc==0:
   need(sha(scene)==COMPRESSED and img.is_file(),'scout changed source or omitted image')
   r=json.loads(rec.read_text());need(r['sourceSHA256']==COMPRESSED and r['pngSHA256']==sha(img) and r['renderedFrame']==347,'scout receipt mismatch')
  return rc
if __name__=='__main__':sys.exit(main())
