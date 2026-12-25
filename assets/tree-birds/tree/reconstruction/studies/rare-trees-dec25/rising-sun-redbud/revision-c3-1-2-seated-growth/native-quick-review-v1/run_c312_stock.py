#!/usr/bin/env python3
"""New exact C312 source-bound independent inspect or one separately granted shot."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];Q=Path(__file__).resolve().parent
N='Rising-Sun-Redbud-Cambial-Rootplate-C3-1-2-Seated-Growth'
SOURCE='221027dcecb1b61b9c55dfdb9f4d3aa94764434727017d7df6a525b37c83f20b';GUARD='047ca5e5e2ee965525f06e64a2f25468e576c16898b1d07013c62ef2a52433bd';CLOSURE='9827dd55af3b8e6d325def7115e82b7c5964e37cf666dbaa971e4aa746aef6f6'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';TOKEN='ROOT_GRANTED_REDBUD_C312_NEUTRAL_INSPECT_OR_ONE_BEAUTY'
PROBE=Q/'probe_c312_stock.py';BIND=Q/'NATIVE-REOPEN-PINS.json';GUARD_FILE=R/'src/bounded_native_entry.py'
SCENE=R/'compressed-portable-v1'/(N+'.portable.blend');META=R/'sanitized-v1'/(N+'.metadata-only.json');PACK=R/'compressed-portable-v1'/(N+'.compression-only.json')
FRAMES=(1,18,132,204,205,206,224,225,226,282)
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'regular exact file')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def check(pin):
 need(R.name=='revision-c3-1-2-seated-growth' and R.parent.name=='rising-sun-redbud' and sha(BIND)==pin,'exact fresh author-bound pin')
 b=json.loads(BIND.read_text());need(b['sourceManifestSHA256']==SOURCE and b['sourceGuardSHA256']==GUARD and b['executionClosureSHA256']==CLOSURE and b['stockBlenderSHA256']==STOCK and b['localOnlyNoOpaqueTransfer'],'source/guard/local-only exact binding')
 need(sha(R/'SOURCE-CHECKPOINT-C3-1-2.json')==SOURCE and sha(R/'EXECUTION-PINS.json')==CLOSURE and sha(GUARD_FILE)==GUARD and sha(PROBE)==b['probeSHA256'] and sha(Path(__file__).resolve())==b['wrapperSHA256'] and sha(Q/'prepare_local_c312.py')==b['helperSHA256'],'exact executable closure')
 need(sha(META)==b['metadataOnlyReceiptSHA256'] and sha(PACK)==b['compressionOnlyReceiptSHA256'] and sha(SCENE)==b['compactSHA256'] and SCENE.stat().st_size==b['compactBytes'],'exact local portable source')
 mm=json.loads(META.read_text());pp=json.loads(PACK.read_text());need(mm['sealedOriginalSHA256']==b['originalNativeSHA256'] and mm['candidateUncompressedNativeSHA256']==b['neutralRawSHA256'] and mm['bytesOutsideFieldUnchanged'] and pp['compressedSHA256']==b['compactSHA256'] and pp['fullDecodedBytesEqualNeutralRaw'] and pp['localOnlyNoPartsOrUpload'],'exact stock local byte proof')
 spec=importlib.util.spec_from_file_location('exact_guard',GUARD_FILE);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);w.pin_all();return b,w
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','inspect','beauty'));p.add_argument('--pins-sha256',required=True);p.add_argument('--inspect-sha256');p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));p.add_argument('--frame',type=int);p.add_argument('--shot',choices=('whole','root','fork','juvenile-root','tip','arm08','arm09'));a=p.parse_args();b,w=check(a.pins_sha256)
 if a.operation=='preflight':
  need(all(v is None for k,v in vars(a).items() if k not in ('operation','pins_sha256')),'read-only pin preflight')
  print(json.dumps({'bindingSHA256':a.pins_sha256,'compactSHA256':b['compactSHA256'],'sourcePinsMatched':True,'nativeStarted':False},sort_keys=True));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and sha(a.blender)==STOCK and w.STOCK==STOCK,'exact coordinated stock proof only')
 out=R/'proof-native-c312';need(out.is_dir() and not out.is_symlink(),'exact isolated proof path')
 if a.operation=='inspect':
  need(a.inspect_sha256 is None and a.frame is None and a.shot is None,'inspect never render');stem=N+'.compact.inspect';budget=165;img=None
 else:
  need((a.shot in ('root','fork') and a.frame==282) or (a.shot in ('juvenile-root','tip') and a.frame in (18,132)) or (a.shot=='whole' and a.frame in FRAMES) or (a.shot=='arm08' and a.frame in (204,205,206)) or (a.shot=='arm09' and a.frame in (224,225,226)),'one source-linked review only')
  i=out/(N+'.compact.inspect.json');need(sha(i)==a.inspect_sha256,'independent actual exact inspect required');j=json.loads(i.read_text());need(j['sourceSHA256']==b['compactSHA256'] and j['actualBindingReceiptSHA256']==a.pins_sha256 and j['all108CorrectedNativeBirthRowsExact'] and j['sourceUnchanged'] and not j['actualRendered'] and a.frame in [x['frame'] for x in j['actualEvaluatedWood']],'exact frame previously independently evaluated')
  stem=N+f'.compact.f{a.frame:04}.{a.shot}';budget=150;img=out/(stem+'.png')
 report=out/(stem+'.json');log=out/(stem+'.log')
 for q in (report,log,*([img] if img else [])):need(not q.exists() and not q.is_symlink(),'fresh native output; no retry or overwrite')
 argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(SCENE),'-P',str(PROBE),'--',a.operation,'--pins-sha256',a.pins_sha256,'--report',str(report),'--execution','BOUNDED_REDBUD_C312_NEUTRAL_PROBE']
 if img:argv+=['--inspect-sha256',a.inspect_sha256,'--frame',str(a.frame),'--shot',a.shot,'--out',str(img)]
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  b,w=check(a.pins_sha256);need(sha(a.blender)==STOCK,'stock binary changed inside sole lock');w.OUTPUT=out
  rc=w.run(argv,budget,log,'beauty-c312-neutral' if img else 'inspect-c312-neutral',report)
  if rc==0:
   j=json.loads(report.read_text());need(j['sourceSHA256']==b['compactSHA256'] and j['sourceUnchanged'] and j['nativeLoaded'] and sha(SCENE)==b['compactSHA256'],'exact actual proof source unchanged')
   if img:need(j['actualRendered'] and j['pngSHA256']==sha(img) and j['renderedFrame']==a.frame and j['shot']==a.shot,'exact actual single image')
   else:need(not j['actualRendered'] and len(j['actualEvaluatedWood'])==len(FRAMES) and j['all108CorrectedNativeBirthRowsExact'],'actual full independent source proof')
  return rc
if __name__=='__main__':sys.exit(main())
