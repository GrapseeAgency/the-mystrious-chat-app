#!/usr/bin/env python3
"""Exact future stock proof binding; one explicit native grant at a time."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];Q=Path(__file__).resolve().parent
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';TOKEN='ROOT_GRANTED_EXACT_NEW_LEADER_NEUTRAL_INSPECT_OR_ONE_BEAUTY'
EXPECT={'revision-c3-2-living-shoot-tip':'ef2b22e293b2b7d72f3ef16c549a424d203bdb1ef2f8e80dd8dc9760b5c00dad','revision-c2-3-1-synced-leader':'7a808c39e38ccdad77942076a9dc729685dc8b613df7fb496f545ea01c605018'}
PROBE=Q/'probe_leader_stock.py';BIND=Q/'NATIVE-REOPEN-PINS.json';GUARD=R/'src/bounded_native_entry.py';EXP=Q/'EXPECTED-STOCK-LEADER-READBACK.json'
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'exact regular file')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def check(pin):
 need(R.name in EXPECT and sha(EXP)==EXPECT[R.name] and sha(BIND)==pin,'exact source expected+actual binding')
 e=json.loads(EXP.read_text());b=json.loads(BIND.read_text());n=e['nativeFileStem'];scene=R/'compressed-portable-v1'/(n+'.portable.blend');meta=R/'sanitized-v1'/(n+'.metadata-only.json');pack=R/'compressed-portable-v1'/(n+'.compression-only.json')
 need(e['sourceManifestSHA256']==b['sourceManifestSHA256'] and e['guardSHA256']==b['sourceGuardSHA256'] and e['executionClosureSHA256']==b['executionClosureSHA256'] and b['stockBlenderSHA256']==STOCK and b['expectedStockProofSHA256']==EXPECT[R.name] and b['localOnlyNoOpaqueTransfer'],'exact native source and local-only binding')
 need(sha(R/e['sourceManifestName'])==e['sourceManifestSHA256'] and sha(GUARD)==e['guardSHA256'] and sha(R/'EXECUTION-PINS.json')==e['executionClosureSHA256'] and sha(PROBE)==b['probeSHA256'] and sha(Path(__file__).resolve())==b['wrapperSHA256'] and sha(Q/'prepare_local_leader.py')==b['helperSHA256'],'exact source executable closure')
 need(sha(meta)==b['metadataOnlyReceiptSHA256'] and sha(pack)==b['compressionOnlyReceiptSHA256'] and sha(scene)==b['compactSHA256'] and scene.stat().st_size==b['compactBytes'],'exact local native portable chain')
 mm=json.loads(meta.read_text());pp=json.loads(pack.read_text());need(mm['sealedOriginalSHA256']==b['originalNativeSHA256'] and mm['candidateUncompressedNativeSHA256']==b['neutralRawSHA256'] and mm['bytesOutsideFieldUnchanged'] and pp['compressedSHA256']==b['compactSHA256'] and pp['fullDecodedBytesEqualNeutralRaw'] and pp['localOnlyNoPartsOrUpload'],'actual exact metadata/codec safety evidence')
 spec=importlib.util.spec_from_file_location('exact_guard',GUARD);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);w.pin_all();return e,b,scene,w
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','inspect','beauty'));p.add_argument('--pins-sha256',required=True);p.add_argument('--inspect-sha256');p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));p.add_argument('--frame',type=int);p.add_argument('--shot',choices=('whole','young-apex'));a=p.parse_args()
 e,b,scene,w=check(a.pins_sha256);n=e['nativeFileStem'];out=R/'proof-native-leader'
 if a.operation=='preflight':
  need(all(v is None for k,v in vars(a).items() if k not in ('operation','pins_sha256')),'only read-only exact local preflight')
  print(json.dumps({'actualBindingSHA256':a.pins_sha256,'sourcePinsMatched':True,'nativeStarted':False,'compactSHA256':b['compactSHA256']},sort_keys=True));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and sha(a.blender)==STOCK and w.STOCK==STOCK,'separately coordinated same stock exact guard')
 need(out.is_dir() and not out.is_symlink(),'fresh exact isolated output')
 if a.operation=='inspect':
  need(a.inspect_sha256 is None and a.frame is None and a.shot is None,'independent native inspect never renders')
  stem=n+'.compact.inspect';budget=165;img=None
 else:
  need((a.shot=='whole' and a.frame in (17,51)) or (a.shot=='young-apex' and a.frame==18),'one exact evidence date and scope')
  ip=out/(n+'.compact.inspect.json');need(sha(ip)==a.inspect_sha256,'actual separate inspect proof exact');v=json.loads(ip.read_text())
  need(v['sourceSHA256']==b['compactSHA256'] and v['sourceUnchanged'] and v['allOriginalAndNewNativeStoredPoseFieldsExact'] and not v['actualRendered'] and a.frame in [q['frame'] for q in v['actualEvaluatedNativeFrames']],'actual stock readback contains exact requested date')
  stem=n+f'.compact.f{a.frame:04}.{a.shot}';budget=150;img=out/(stem+'.png')
 report=out/(stem+'.json');log=out/(stem+'.log')
 for q in (report,log,*([img] if img else [])):need(not q.exists() and not q.is_symlink(),'fresh exact proof path, no retry')
 argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),'-P',str(PROBE),'--',a.operation,'--pins-sha256',a.pins_sha256,'--report',str(report),'--execution','BOUNDED_EXACT_NEW_LEADER_STOCK_PROBE']
 if img:argv+=['--inspect-sha256',a.inspect_sha256,'--frame',str(a.frame),'--shot',a.shot,'--out',str(img)]
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: original sole native lane occupied')
  e,b,scene,w=check(a.pins_sha256);need(sha(a.blender)==STOCK,'stock changed inside original sole lock');w.OUTPUT=out
  rc=w.run(argv,budget,log,'beauty-leader-neutral' if img else 'inspect-leader-neutral',report)
  if rc==0:
   z=json.loads(report.read_text());need(z['sourceSHA256']==b['compactSHA256'] and z['nativeLoaded'] and z['sourceUnchanged'] and sha(scene)==b['compactSHA256'],'exact actual native proof source')
   if img:need(z['actualRendered'] and z['pngSHA256']==sha(img) and z['renderedFrame']==a.frame and z['shot']==a.shot,'exact actual output PNG and scope')
   else:need(not z['actualRendered'] and z['allOriginalAndNewNativeStoredPoseFieldsExact'] and len(z['actualEvaluatedNativeFrames'])==len(set(e['actualNativeInspectFrames'])|{146,147}),'actual all independent readback evidence')
  return rc
if __name__=='__main__':sys.exit(main())
