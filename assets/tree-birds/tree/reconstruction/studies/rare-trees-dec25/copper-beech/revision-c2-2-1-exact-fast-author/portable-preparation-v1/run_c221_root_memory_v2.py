#!/usr/bin/env python3
"""One future explicitly approved same-frame render-memory reduction; no retry."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];Q=Path(__file__).resolve().parent;N='Copper-Beech-Cambial-Rootplate-C2-2-1-Exact-Fast-Author'
BIND='e7b283e07c42e0c663775438965683b20df988ae1a563689e12e475d37c1d67e';INSPECT='085101bfa262a6df6325749a86ce92c6c89392e36d38683317705c56e52fdbe1';FAILURE='98328e3e4433f570f3f8728150e6a55665a9986cc7a47b256f78ae91397469c4'
PROBE='305b70c4d310cb2a7ec1c0a35baa30d2849b21d94bc0e4c3596c6a114b79c9fe';STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';TOKEN='ROOT_GRANTED_COPPER_C221_ROOT_MEMORY_V2_ONE_BEAUTY'
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'regular exact file')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def check():
 old=Q/'run_c221_neutral_compact.py';probe=Q/'probe_c221_root_memory_v2.py';out=R/'proof-native-c221'
 need(sha(old)=='94b0b1291bcd0aafe300fd478bc775755cff0c7b2cea16c978b9010f7191b3af' and sha(probe)==PROBE and sha(out/(N+'.compact.inspect.json'))==INSPECT and sha(Q/'C221-ROOT-OIDN-FAILURE-MEMORY-EVIDENCE.json')==FAILURE,'actual independent stock inspect and previous failed scope must be exact')
 need(sha(out/(N+'.compact.f0282.root.log'))=='d5d51e02d4442b33053f29b066db24140aa528cf4c4de9ce12e9e04a322976c2','sealed actual prior failure log mismatch')
 spec=importlib.util.spec_from_file_location('prior_exact_guard',old);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);b,w=m.check(BIND)
 return b,w,probe
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','one-root'));p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args();b,w,probe=check()
 if a.operation=='preflight':
  need(a.blender is None and a.permit is None,'read-only source preflight only')
  print(json.dumps({'sourcePinsMatched':True,'actualPriorF282IndependentInspectSHA256':INSPECT,'actualFailedRootEvidenceSHA256':FAILURE,'compactSHA256':b['compactSHA256'],'nativeStarted':False},sort_keys=True));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and sha(a.blender)==STOCK,'separately approved exact one-root stock permit')
 out=R/'proof-native-c221';stem=N+'.compact.f0282.root.memory-v2';receipt=out/(stem+'.json');log=out/(stem+'.log');img=out/(stem+'.png')
 need(out.is_dir() and not out.is_symlink() and all(not q.exists() and not q.is_symlink() for q in (receipt,log,img)),'fresh distinct one-shot scope; no overwrite or repeat')
 scene=R/'compressed-portable-v1'/(N+'.portable.blend')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  b,w,probe=check();w.OUTPUT=out;w.pin_all();need(sha(a.blender)==STOCK,'native binary changed')
  argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),'-P',str(probe),'--','--report',str(receipt),'--out',str(img),'--execution','BOUNDED_COPPER_C221_ROOT_MEMORY_V2']
  rc=w.run(argv,150,log,'beauty-c221-root-memory-v2',receipt)
  if rc==0:
   j=json.loads(receipt.read_text());need(j['actualRendered'] and j['sourceUnchanged'] and j['sourceSHA256']==b['compactSHA256'] and sha(scene)==b['compactSHA256'] and j['actualPriorSeparateNativeF282InspectSHA256']==INSPECT and j['actualPreviousFailedRootEvidenceSHA256']==FAILURE and j['pngSHA256']==sha(img) and j['renderedFrame']==282 and j['sameOriginalRenderSettingsNoTileOrQualityChange'],'actual distinct matched root receipt mismatch')
  return rc
if __name__=='__main__':sys.exit(main())
