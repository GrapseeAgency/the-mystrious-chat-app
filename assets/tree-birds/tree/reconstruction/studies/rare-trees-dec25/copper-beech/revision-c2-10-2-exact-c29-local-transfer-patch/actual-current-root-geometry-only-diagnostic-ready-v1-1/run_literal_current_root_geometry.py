#!/usr/bin/env python3
"""Only root-authorized distinct source crop; same existing native guard.
No native execution on preflight. If OIDN fails, preserve exact failure
and hold; never replace quality, source or crop with another render."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,sys
Q=Path(__file__).resolve().parent;D=Q.parent
STEM='Copper-Beech-Cambial-Rootplate-C2-10-2-Exact-C29-Local-Transfer-Patch'
TOKEN='ROOT_GRANTED_COPPER_C2102_CURRENT_ROOT_LITERAL_GEOMETRY_ONLY'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
def H(p):
 assert p.is_file() and not p.is_symlink()
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def mod(p):
 s=importlib.util.spec_from_file_location('exact_'+p.stem,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def check(pin):
 source=Q/'ROOT-GEOMETRY-ONLY-DIAGNOSTIC-EXECUTION-PINS.json';assert H(source)==pin;z=J(source)
 assert H(Q/'ROOT-GEOMETRY-ONLY-DIAGNOSTIC-POLICY.json')==z['policySHA256'] and H(Q/'probe_literal_current_root_geometry.py')==z['probeSHA256'] and H(Path(__file__).resolve())==z['wrapperSHA256']
 p=J(Q/'ROOT-GEOMETRY-ONLY-DIAGNOSTIC-POLICY.json');assert p['actualOriginalOpticalArtNotClaimed'] and p['actualGeometryOnlyCPU8SamplesNoDenoising'] and p['actualOOMRetryProhibited'] and not p['nativeStarted']
 f=D/'compressed-portable-v1'/(STEM+'.portable.blend');s=D/'proof-native-local-transfer-patch-v10'/(STEM+'.compact.inspect.json');assert H(f)==p['actualCurrentC2102NativeCompactSHA256'] and H(s)==p['actualCurrentIndependentNativeStockSHA256'] and H(D/'SOURCE-CHECKPOINT-C2-10-2.json')==p['actualCurrentNativeSourceManifestSHA256']
 w=mod(D/'src/bounded_local_patch_entry.py');w.check();assert H(D/'src/bounded_local_patch_entry.py')==z['originalNativeGuardSHA256']
 out=D/'proof-native-current-root-literal-geometry-v1-1';assert not out.exists() and not out.is_symlink()
 return p,f,w,out
def main():
 assert sys.flags.isolated and not sys.flags.optimize
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','one-diagnostic'));p.add_argument('--source-pins-sha256',required=True);p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args();v,f,w,out=check(a.source_pins_sha256)
 if a.operation=='preflight':
  assert a.blender is None and a.permit is None
  print(json.dumps({'actualCurrentNativeStockAndSourceBound':True,'actualSourceCropDimensions':v['actualCropNativePixelDimensions'],'nativeStarted':False}));return 0
 assert a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and H(a.blender)==STOCK
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: native lane occupied')
  v,f,w,out=check(a.source_pins_sha256);assert H(a.blender)==STOCK;out.mkdir();w.OUTPUT=out
  stem=STEM+'.f0282.literal-root-geometry';img=out/(stem+'.png');report=out/(stem+'.json');log=out/(stem+'.log')
  argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(f),'-P',str(Q/'probe_literal_current_root_geometry.py'),'--','--out',str(img),'--report',str(report),'--execution','BOUNDED_C2102_CURRENT_ROOT_LITERAL_GEOMETRY_ONLY']
  rc=w.run(argv,150,log,'diagnostic-native-literal-root-geometry-no-denoise',report)
  if rc==0:
   j=J(report);assert j['actualTransientDiagnosticSceneNoSourceSaved'] and j['actualNotFullNativeTreeOrOriginalArtRender'] and j['actualNativeCropPixels']==v['actualCropNativePixelDimensions'] and H(img)==j['actualSafePNGSHA256'] and H(f)==v['actualCurrentC2102NativeCompactSHA256']
  return rc
if __name__=='__main__':sys.exit(main())
