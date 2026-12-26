#!/usr/bin/env python3
"""One separate parent-authorized side of exact matched root macro."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
Q=Path(__file__).resolve().parent;D=Q.parent
SCOPE='ab7266e221f1924b0d91052dda9248f357aa79a0a7777b4c8380444e5e4aff04';PROBE='6fcb9d4802991bf3e395673fa7b0aec1f4544202f027952bc03fffa145895bab'
TOKENS={'before':'ROOT_GRANTED_REDBUD_C39_MATCHED_ROOT_F282_RGB8_V2_BEFORE_ONLY','after':'ROOT_GRANTED_REDBUD_C39_MATCHED_ROOT_F282_RGB8_V2_AFTER_ONLY'}
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular file')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def check(phase):
 sc=Q/'SCOPE.json';probe=Q/'probe_matched_root_f282.py';need(H(sc)==SCOPE and H(probe)==PROBE,'exact matched root source scope')
 s=J(sc);need(H(Q/'ACTUAL-FAILED-MATCHED-ROOT-READBACK-CAUSE.json')==s['actualPreviousFailedNativeReadbackCauseSHA256'] and H(Q/'ACTUAL-NATIVE-OLD-MATCHED-OUTPUT-FIELDS.json')==J(Q/'ACTUAL-FAILED-MATCHED-ROOT-READBACK-CAUSE.json')['actualSourceNativeStoredOutputBeforeAfterReceiptSHA256'],'preserved actual prior checker failure and old native image settings');oldlog=D/'proof-native-matched-root-f282-pair-v1/before/Rising-Sun-Redbud-Cambial-Rootplate-C3-8-Deformed-Host-Continuity.compact.f0282.matched-root-before.log';need(H(oldlog)=='52b92d19be1c0d78a6b8a07020c07e7baab6986f2fea46e000a251075d722b53' and not oldlog.with_suffix('.png').exists() and not oldlog.with_suffix('.json').exists(),'exact actual prior failed native readback and no published image');need(s['beforeAfterSource']['before']['actualExactRootCameraSourceWitness']==s['beforeAfterSource']['after']['actualExactRootCameraSourceWitness'],'identical original root camera source')
 q=s['beforeAfterSource'][phase];R=D.parent/q['edition'];V=R/q['sourceBindingFolder'];ep=V/q['sourceExpectedBasename'];bp=V/q['sourceBindingBasename'];e=J(ep);b=J(bp)
 need(H(ep)==q['sourceExpectedSHA256'] and H(bp)==q['actualBindingSHA256'] and b['compactSHA256']==q['actualCompactSHA256'],'exact native source binding for side')
 m=R/q['sourceManifestName'];j=J(m);g=R/'src/bounded_native_entry.py'
 need(H(m)==q['sourceManifestSHA256'] and H(g)==j['nativeGuardSHA256'] and H(R/'EXECUTION-PINS.json')==j['executionClosureSHA256'] and all(H(R/n)==x['sha256'] and (R/n).stat().st_size==x['bytes'] for n,x in j['files'].items()),'exact original source and guard')
 n=q['actualNativeFileStem'];ip=R/q['actualOldOrNewSuccessfulStockFolder']/(n+'.compact.inspect.json');i=J(ip);need(H(ip)==q['actualNativeStockSHA256'] and ip.stat().st_size==q['actualStockBytes'] and i['sourceSHA256']==q['actualCompactSHA256'] and i['sourceUnchanged'] and not i['nativeRendered'] and q['actualNativeRootStockWitness'] in i['actualSelectedNativeContactFrames'],'actual successful source native prior stock phase')
 scene=R/'compressed-portable-v1'/(n+'.portable.blend');raw=R/'sanitized-v1'/(n+'.portable.blend');orig=R/'deliver'/(n+'.blend');au=R/'deliver'/(n+'.author.json');gl=R/'deliver'/(n+'.author.log');mr=R/'sanitized-v1'/(n+'.metadata-only.json');pr=R/'compressed-portable-v1'/(n+'.compression-only.json')
 need(H(scene)==b['compactSHA256'] and H(raw)==b['neutralRawSHA256'] and H(orig)==b['originalNativeSHA256'] and H(au)==b['actualAuthorReceiptSHA256'] and H(gl)==b['actualPrivateGuardLogSHA256'] and H(mr)==b['metadataOnlyReceiptSHA256'] and H(pr)==b['compressionOnlyReceiptSHA256'],'exact original prior/current source native assets preserved')
 spec=importlib.util.spec_from_file_location('exact_matched_root_source_guard',g);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);w.pin_all();need(w.STOCK==STOCK and w.PINS==j['executionClosureSHA256'],'same original resource and isolation guard')
 base=D/'proof-native-matched-root-f282-pair-v2-rgb8-check';out=base/phase
 need(not base.is_symlink() and (not base.exists() or base.is_dir()) and not out.is_symlink() and (not out.exists() or out.is_dir() and not any(out.iterdir())),'fresh separate exact root macro side only')
 return s,q,scene,w,out,probe
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','beauty'));p.add_argument('--phase',choices=('before','after'),required=True);p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=tuple(TOKENS.values()));a=p.parse_args()
 s,q,scene,w,out,probe=check(a.phase)
 if a.operation=='preflight':
  need(a.blender is None and a.permit is None,'pure matched native scope preflight')
  print(json.dumps({'phase':a.phase,'actualSourceSHA256':q['actualCompactSHA256'],'actualNativeStockSHA256':q['actualNativeStockSHA256'],'frame':282,'nativeStarted':False}));return 0
 need(a.permit==TOKENS[a.phase] and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and H(a.blender)==STOCK,'explicit root one separate native side and actual pinned binary')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: original sole native lane occupied')
  s,q,scene,w,out,probe=check(a.phase);need(H(a.blender)==STOCK,'exact actual binary inside lane')
  if not out.exists():out.mkdir(parents=True)
  stem=q['actualNativeFileStem']+'.compact.f0282.matched-root-'+a.phase;report=out/(stem+'.json');img=out/(stem+'.png');log=out/(stem+'.log')
  argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),'-P',str(probe),'--','--phase',a.phase,'--report',str(report),'--output',str(img),'--execution','BOUNDED_REDBUD_C39_MATCHED_ROOT_F282_RGB8_V2_SIDE']
  w.OUTPUT=out;rc=w.run(argv,150,log,'beauty-redbud-native-root-f282-matched-'+a.phase,report)
  if rc==0:
   j=J(report);need(j['sourceSHA256']==q['actualCompactSHA256'] and H(scene)==q['actualCompactSHA256'] and j['actualPriorIndependentStockSHA256']==q['actualNativeStockSHA256'] and j['sourceUnchanged'] and j['actualRendered'] and j['renderedFrame']==282 and j['phase']==a.phase and j['pngSHA256']==H(img) and j['pngCriticalOnlyRGB8'] and j['actualNativePNG_IHDR']==[360,640,8,2,0,0,0] and j['noNewCameraNoSourceSaveNoGeometryHiding'],'actual matched native root macro source and pixels')
   other='after' if a.phase=='before' else 'before';oq=s['beforeAfterSource'][other];op=out.parent/other/(oq['actualNativeFileStem']+'.compact.f0282.matched-root-'+other+'.json')
   if op.is_file():
    old=J(op);need(old['sourceSHA256']==oq['actualCompactSHA256'] and old['actualRendered'] and old['actualCameraWitness']==j['actualCameraWitness'] and old['actualMatchedOpticalQuality']==j['actualMatchedOpticalQuality'],'actual before/after camera matrix, DOF, lens and rendering settings exactly equal')
  return rc
if __name__=='__main__':sys.exit(main())
