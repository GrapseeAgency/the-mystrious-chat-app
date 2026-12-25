#!/usr/bin/env python3
"""Read-only exact binding preflight OR one new root-authorized stock C2.2.1 proof."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];N='Copper-Beech-Cambial-Rootplate-C2-2-1-Exact-Fast-Author'
GUARD='39a37ee50c4e6315633fac0ee2e50404f945efc9120099dca685d78938034ec0';CLOSURE='ed778fec39a80056797820294bd7a8eda37ffea47702d0f6a5887723fed07510';SOURCE='3c20d340fc9a62b29328328fdc7a1df3def5b2b184d285a7e188902d4c529a6d'
TOKEN='ROOT_GRANTED_COPPER_C221_NEUTRAL_INSPECT_OR_ONE_BEAUTY';STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
guard=R/'src/bounded_native_entry.py';probe=R/'portable-preparation-v1/probe_c221_neutral_compact.py';binding=R/'portable-preparation-v1/NATIVE-REOPEN-PINS.json'
scene=R/'compressed-portable-v1'/(N+'.portable.blend');meta=R/'sanitized-v1'/(N+'.metadata-only.json');pack=R/'compressed-portable-v1'/(N+'.compression-only.json');split=R/'compressed-portable-v1'/(N+'.split-receipt.json')
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'regular exact pinned file')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def check(pin):
 need(R.name=='revision-c2-2-1-exact-fast-author' and R.parent.name=='copper-beech','exact edition')
 need(len(pin)==64 and sha(binding)==pin,'explicit exact actual reopen binding pins')
 b=json.loads(binding.read_text())
 need(b['sourceManifestSHA256']==SOURCE and b['sourceGuardSHA256']==GUARD and b['executionClosureSHA256']==CLOSURE and b['stockBlenderSHA256']==STOCK,'exact source and guard binding')
 need(sha(guard)==GUARD and sha(R/'EXECUTION-PINS.json')==CLOSURE and sha(R/'SOURCE-CHECKPOINT-C2-2-1.json')==SOURCE and sha(probe)==b['probeSHA256'] and sha(Path(__file__).resolve())==b['wrapperSHA256'],'exact source/probe/wrapper files')
 need(sha(scene)==b['compactSHA256'] and scene.stat().st_size==b['compactBytes'] and sha(meta)==b['metadataOnlyReceiptSHA256'] and sha(pack)==b['compressionOnlyReceiptSHA256'] and sha(split)==b['splitReceiptSHA256'],'exact actual stock portable source chain')
 mm=json.loads(meta.read_text());pp=json.loads(pack.read_text());ss=json.loads(split.read_text())
 need(mm['sealedOriginalSHA256']==b['originalNativeSHA256'] and mm['candidateUncompressedNativeSHA256']==b['neutralRawSHA256'] and mm['bytesOutsideFieldUnchanged'] and pp['compressedSHA256']==b['compactSHA256'] and pp['fullDecodedBytesEqualNeutralRaw'] and ss['canonicalCompactSHA256']==b['compactSHA256'] and ss['fullPackedByteReassemblyEqualsExactExistingCompact'] and ss['fullNativeDecodedByteEqualityToExistingNeutralRaw'],'metadata/pack/part chain')
 spec=importlib.util.spec_from_file_location('exact_c221_guard',guard);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);w.pin_all();return b,w
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','inspect','beauty'));p.add_argument('--pins-sha256',required=True);p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));p.add_argument('--frame',type=int);p.add_argument('--shot',choices=('root','fork','whole','juvenile-root'));a=p.parse_args();b,w=check(a.pins_sha256)
 if a.operation=='preflight':
  need(all(v is None for v in (a.blender,a.permit,a.frame,a.shot)),'read-only exact source binding only')
  print(json.dumps({'bindingSHA256':a.pins_sha256,'sourcePinsMatched':True,'compactSHA256':b['compactSHA256'],'nativeStarted':False},sort_keys=True));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and sha(a.blender)==STOCK and w.STOCK==STOCK,'approved exact stock native permit')
 out=R/'proof-native-c221';w.OUTPUT=out;need(out.is_dir() and not out.is_symlink(),'fresh proof output path')
 if a.operation=='inspect':
  need(a.frame is None and a.shot is None,'inspect no render');stem=N+'.compact.inspect';budget=165;img=None
 else:
  need((a.shot in ('root','fork') and a.frame==282) or (a.shot=='juvenile-root' and a.frame in (18,132)) or (a.shot=='whole' and a.frame in (1,18,132,282,365,470,583,651)),'one reviewed source-optical shot only')
  stem=N+f'.compact.f{a.frame:04}.{a.shot}';budget=150;img=out/(stem+'.png')
 receipt=out/(stem+'.json');log=out/(stem+'.log')
 for q in (receipt,log,*([img] if img else [])):need(not q.exists() and not q.is_symlink(),'fresh native output / no retry')
 argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),'-P',str(probe),'--',a.operation,'--pins-sha256',a.pins_sha256,'--report',str(receipt),'--execution','BOUNDED_COPPER_C221_NEUTRAL_PROBE']
 if img:argv+=['--frame',str(a.frame),'--shot',a.shot,'--out',str(img)]
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  b,w=check(a.pins_sha256);w.OUTPUT=out;w.pin_all();need(sha(a.blender)==STOCK,'exact stock binary changed inside lock')
  rc=w.run(argv,budget,log,'beauty-c221-neutral' if img else 'inspect-c221-neutral',receipt)
  if rc==0:
   j=json.loads(receipt.read_text());need(j['sourceSHA256']==b['compactSHA256'] and sha(scene)==b['compactSHA256'] and j['sourceUnchanged'] and j['nativeLoaded'],'exact actual native proof source mismatch')
   if img:need(j['actualRendered'] and j['pngSHA256']==sha(img) and j['renderedFrame']==a.frame and j['shot']==a.shot,'native proof image mismatch')
   else:need(not j['actualRendered'] and len(j['actualEvaluatedWood'])==9,'actual native inspect proof roster')
  return rc
if __name__=='__main__':sys.exit(main())
