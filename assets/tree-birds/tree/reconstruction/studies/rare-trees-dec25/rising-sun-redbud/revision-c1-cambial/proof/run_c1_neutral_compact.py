#!/usr/bin/env python3
"""Source preflight OR one root-granted genuine native C1 inspection/shot."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];N='Rising-Sun-Redbud-Cambial-Continuity-C1'
GUARD='daaa0270d9837fd416dd307be4ab055b6045d02466cda984082f9bd4cb8d4de1';CLOSURE='d5c9445a2af1e2ad325793a75fea0ba052daa227683f6239949731f981e5a437'
PROBE='10ad0557da7d8bea5ba12a16351a8a287a5bc1b8daab3b9fa61eb444eff5aacc';SOURCE='e7ff0485096240f97cb6ebb43f7086828335ab4447d87d9378554a99eb5fbbd5'
COMPACT='5210907fd7784192a04bab2b36f44ae6bca265a1876a5784519144ac9424f457';CLEAN='62f4cbc8f00805ea89b76c47abe2eb32f28bd8771044c4fc8838695ef7d1a4d1';META='c5e3e3665c812624fdd359e2fc6c888112d1e90265557b4a064e7251efeb6eb2';PACK='b7b24eaabaadbb28b39abfc3a5d74d71dff60994448dd58a42aac5a888081e9d';ORIG='0b5ea84244cbde7dfb7d3df9411b4625e4d8e93fe06ad9a39261ea1b243632e4'
TOKEN='ROOT_GRANTED_REDBUD_C1_NEUTRAL_INSPECT_OR_ONE_BEAUTY';STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
guard=R/'src/bounded_native_entry.py';probe=R/'proof/probe_c1_neutral_compact.py';scene=R/'compressed-portable-v1'/(N+'.portable.blend');meta=R/'sanitized-v1'/(N+'.metadata-only.json');pack=R/'compressed-portable-v1'/(N+'.compression-only.json')
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'regular pinned file')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check():
 need(R.name=='revision-c1-cambial' and R.parent.name=='rising-sun-redbud','exact C1 species')
 need(sha(guard)==GUARD and sha(probe)==PROBE and sha(R/'EXECUTION-PINS.json')==CLOSURE and sha(R/'SOURCE-CHECKPOINT-C1.json')==SOURCE,'pinned guard and source closure')
 need(sha(scene)==COMPACT and scene.stat().st_size==27670580 and sha(meta)==META and sha(pack)==PACK,'exact neutral compact inputs')
 m=json.loads(meta.read_text());r=json.loads(pack.read_text())
 need(m['candidateUncompressedNativeSHA256']==CLEAN and m['bytesOutsideFieldUnchanged'] is True and m['changedByteCount']==100 and m['sealedOriginalSHA256']==ORIG and r['compressedSHA256']==COMPACT and r['neutralRawSHA256']==CLEAN and r['metadataOnlyReceiptSHA256']==META and r['fullDecodedBytesEqualNeutralRaw'] is True,'exact compact/neutral identity')
 spec=importlib.util.spec_from_file_location('exact_c1_guard',guard);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);w.pin_all();return w

def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','inspect','beauty'));p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));p.add_argument('--frame',type=int);p.add_argument('--shot',choices=('root','fork','whole'));a=p.parse_args();w=check()
 if a.operation=='preflight':
  need(all(x is None for x in (a.blender,a.permit,a.frame,a.shot)),'read-only preflight only');print(json.dumps({'sourcePinsMatched':True,'compressedSHA256':COMPACT,'decodedNeutralRawSHA256':CLEAN,'nativeStarted':False},sort_keys=True));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and sha(a.blender)==STOCK and w.STOCK==STOCK,'exact stock native permit')
 out=R/'proof-native-c1';w.OUTPUT=out;need(out.is_dir() and not out.is_symlink(),'fresh exact native proof directory')
 if a.operation=='inspect':
  need(a.frame is None and a.shot is None,'inspect cannot render');stem=N+'.compact.inspect';budget=165;img=None
 else:
  need((a.shot in ('root','fork') and a.frame==282) or (a.shot=='whole' and a.frame in (1,18,132,282,347,470,651)),'one exact bounded close/whole optical proof')
  stem=N+f'.compact.f{a.frame:04}.{a.shot}';budget=150;img=out/(stem+'.png')
 receipt=out/(stem+'.json');log=out/(stem+'.log')
 for q in (receipt,log,*([img] if img else [])):need(not q.exists() and not q.is_symlink(),'no overwrite or retry in existing proof slot')
 argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),'-P',str(probe),'--',a.operation,'--sha256',COMPACT,'--report',str(receipt),'--execution','BOUNDED_REDBUD_C1_NEUTRAL_PROBE']
 if img:argv+=['--frame',str(a.frame),'--shot',a.shot,'--out',str(img)]
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  check();w.pin_all();need(sha(a.blender)==STOCK,'native binary changed inside lane')
  rc=w.run(argv,budget,log,'beauty-c1-neutral' if img else 'inspect-c1-neutral',receipt)
  if rc==0:
   j=json.loads(receipt.read_text());need(sha(scene)==COMPACT and j['sourceSHA256']==COMPACT and j['sourceUnchanged'] and j['nativeLoaded'],'reopen proof/source mismatch')
   if img:need(j['actualRendered'] and j['pngSHA256']==sha(img) and j['renderedFrame']==a.frame and j['shot']==a.shot,'native proof PNG receipt mismatch')
   else:need(not j['actualRendered'] and len(j['actualEvaluatedWood'])==9,'inspect actual whole age proof')
  return rc
if __name__=='__main__':sys.exit(main())
