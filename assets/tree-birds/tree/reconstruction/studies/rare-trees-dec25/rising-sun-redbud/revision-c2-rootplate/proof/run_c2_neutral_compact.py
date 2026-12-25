#!/usr/bin/env python3
"""Source preflight OR one root-granted genuine native C2 inspection/shot."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];N='Rising-Sun-Redbud-Cambial-Rootplate-C2'
GUARD='1c8e2704fe4922e429bb1616824fac0de22fc4a5b472fc5faf38a87c81ffca7b';CLOSURE='af98269911672c3d440996bd01c3cc11ad167e1489982efce8e268e8afcc6c21'
PROBE='f0933ad5388c16a6661cbd858f760a455969952a16db476efe4200986dccbfc5';SOURCE='a17bbb47da5ad327e7e3a9c2565af836e351f105bdde558a22f817abdfe7603b'
COMPACT='85c5493747c46a8d25e226f472c817892035e353c48eeb784b631b7b39f7ab21';CLEAN='1635d6f53bfe5959e70c788e096673175401cdc9ba437880874a4ce2127a5f3f';META='cef5bd3680aebcb86654f5e7474668ee3387ad17728cb0860f4d45c5589e4477';PACK='9a5f862e7abe8eb45e39226228044379f649e0aa4de087349a0e4a4e56ab7cc5';ORIG='79dd64aa6644eff305a08b245cf63ee6da8c473b6ced61319555dcce14ccb914'
TOKEN='ROOT_GRANTED_REDBUD_C2_NEUTRAL_INSPECT_OR_ONE_BEAUTY';STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
guard=R/'src/bounded_native_entry.py';probe=R/'proof/probe_c2_neutral_compact.py';scene=R/'compressed-portable-v1'/(N+'.portable.blend');meta=R/'sanitized-v1'/(N+'.metadata-only.json');pack=R/'compressed-portable-v1'/(N+'.compression-only.json')
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'regular pinned file')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check():
 need(R.name=='revision-c2-rootplate' and R.parent.name=='rising-sun-redbud','exact C2 species')
 need(sha(guard)==GUARD and sha(probe)==PROBE and sha(R/'EXECUTION-PINS.json')==CLOSURE and sha(R/'SOURCE-CHECKPOINT-C2.json')==SOURCE,'pinned guard and source closure')
 need(sha(scene)==COMPACT and scene.stat().st_size==29760102 and sha(meta)==META and sha(pack)==PACK,'exact neutral compact inputs')
 m=json.loads(meta.read_text());r=json.loads(pack.read_text())
 need(m['candidateUncompressedNativeSHA256']==CLEAN and m['bytesOutsideFieldUnchanged'] is True and m['changedByteCount']==102 and m['sealedOriginalSHA256']==ORIG and r['compressedSHA256']==COMPACT and r['neutralRawSHA256']==CLEAN and r['metadataOnlyReceiptSHA256']==META and r['fullDecodedBytesEqualNeutralRaw'] is True,'exact compact/neutral identity')
 spec=importlib.util.spec_from_file_location('exact_c2_guard',guard);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);w.pin_all();return w

def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','inspect','beauty'));p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));p.add_argument('--frame',type=int);p.add_argument('--shot',choices=('root','fork','whole'));a=p.parse_args();w=check()
 if a.operation=='preflight':
  need(all(x is None for x in (a.blender,a.permit,a.frame,a.shot)),'read-only preflight only');print(json.dumps({'sourcePinsMatched':True,'compressedSHA256':COMPACT,'decodedNeutralRawSHA256':CLEAN,'nativeStarted':False},sort_keys=True));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and sha(a.blender)==STOCK and w.STOCK==STOCK,'exact stock native permit')
 out=R/'proof-native-c2';w.OUTPUT=out;need(out.is_dir() and not out.is_symlink(),'fresh exact native proof directory')
 if a.operation=='inspect':
  need(a.frame is None and a.shot is None,'inspect cannot render');stem=N+'.compact.inspect';budget=165;img=None
 else:
  need((a.shot in ('root','fork') and a.frame==282) or (a.shot=='whole' and a.frame in (1,18,132,282,347,470,651)),'one exact bounded close/whole optical proof')
  stem=N+f'.compact.f{a.frame:04}.{a.shot}';budget=150;img=out/(stem+'.png')
 receipt=out/(stem+'.json');log=out/(stem+'.log')
 for q in (receipt,log,*([img] if img else [])):need(not q.exists() and not q.is_symlink(),'no overwrite or retry in existing proof slot')
 argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),'-P',str(probe),'--',a.operation,'--sha256',COMPACT,'--report',str(receipt),'--execution','BOUNDED_REDBUD_C2_NEUTRAL_PROBE']
 if img:argv+=['--frame',str(a.frame),'--shot',a.shot,'--out',str(img)]
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  check();w.pin_all();need(sha(a.blender)==STOCK,'native binary changed inside lane')
  rc=w.run(argv,budget,log,'beauty-c2-neutral' if img else 'inspect-c2-neutral',receipt)
  if rc==0:
   j=json.loads(receipt.read_text());need(sha(scene)==COMPACT and j['sourceSHA256']==COMPACT and j['sourceUnchanged'] and j['nativeLoaded'],'reopen proof/source mismatch')
   if img:need(j['actualRendered'] and j['pngSHA256']==sha(img) and j['renderedFrame']==a.frame and j['shot']==a.shot,'native proof PNG receipt mismatch')
   else:need(not j['actualRendered'] and len(j['actualEvaluatedWood'])==9,'inspect actual whole age proof')
  return rc
if __name__=='__main__':sys.exit(main())
