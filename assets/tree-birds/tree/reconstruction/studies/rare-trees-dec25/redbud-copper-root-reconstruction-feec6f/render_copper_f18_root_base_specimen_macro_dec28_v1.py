"""Render one actual reopened source-qualified native Copper f18 macro
from one of its original two stored cameras. No OIDN or source save.
No invented foliage, grass, mature tree, or master reconstruction."""
import argparse,hashlib,json,sys,struct
from pathlib import Path
import bpy
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,s):
 if not c:raise RuntimeError(s)
CAMERAS={'root00-root01':'Root00-root01 actual basal junction macro','root01-root02':'Opposite root01-root02 separation macro'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--view',choices=CAMERAS,required=True);p.add_argument('--master',type=Path,required=True);p.add_argument('--stock-seal',type=Path,required=True);p.add_argument('--png',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath).resolve()==a.master.resolve(),'exact reopened installed runtime native specimen')
 need(H(a.master)=='6066584193c7ef0ceeb16bf64fcb1b6618f40a4b07ed5ad5b5ac1165792dcdac' and H(a.stock_seal)=='b2394d8f57fac1b7dff7fedf4141c48aa89b8661c7274f246072833d36e342ec','exact actual stock native')
 seal=json.loads(a.stock_seal.read_text());need(seal['actualIndependentReopen'] and not seal['wholeMaster'] and seal['nativeSceneSHA256']==H(a.master),'actual distinct specimen stock seal')
 need(not a.png.exists() and not a.report.exists(),'new render outputs only');s=bpy.context.scene
 need(s.frame_current==18 and s.frame_start==18 and s.frame_end==18 and s['source bundle sha256']=='06bc16d7b594ce3dcd46b0fe5c251f4f9bda23f121edc2e9d6a062e9fefd7e02','fixed exact source-frame specimen')
 need(len([o for o in s.objects if o.type=='MESH'])==2 and len([o for o in s.objects if o.type=='CAMERA'])==2,'original specimen mesh/camera roster')
 cam=bpy.data.objects[CAMERAS[a.view]];need(cam.type=='CAMERA' and abs(cam.data.lens-78)<1e-7,'actual stored macro camera')
 s.camera=cam
 need(s.render.engine=='CYCLES' and s.cycles.device=='CPU' and s.cycles.samples==32,'actual stored original study optical setup')
 need((s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(640,800,100),'actual stored original draft resolution')
 # No OIDN computation: explicit disable scene and every ViewLayer
 # denoising. No imported denoiser, no compositing substitute.
 s.cycles.use_denoising=False
 for v in s.view_layers:
  if hasattr(v.cycles,'use_denoising'):v.cycles.use_denoising=False
 need(not s.cycles.use_denoising and all(not getattr(v.cycles,'use_denoising',False) for v in s.view_layers),'no denoising permitted')
 s.render.threads_mode='FIXED';s.render.threads=2;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.filepath=str(a.png)
 s.render.use_file_extension=False
 # One native original camera render, no saves to opened .blend.
 bpy.ops.render.render(write_still=True)
 need(a.png.is_file() and a.png.stat().st_size>100,'actual rendered PNG absent')
 with a.png.open('rb') as f:h=f.read(24)
 need(h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',h[16:24])==(640,800),'actual rendered PNG dimensions')
 need(H(a.master)==seal['nativeSceneSHA256'],'original native source changed')
 report={'kind':'Actual reopened Copper f18 root-base native macro draft, not whole master','masterSHA256':H(a.master),'stockSealSHA256':H(a.stock_seal),'frame':18,'originalCamera':cam.name,'cameraLocation':list(cam.location),'cameraEuler':list(cam.rotation_euler),'lensMM':cam.data.lens,'resolution':[640,800],'cyclesSamples':32,'twoCPUThreads':True,'denoising':False,'OIDNUsed':False,'actualNativeRendered':True,'actualPNGBytes':a.png.stat().st_size,'actualPNGSHA256':H(a.png),'nativeSourceSavedOrChanged':False,'wholeMaster':False,'artAccepted':False}
 a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('COPPER_F18_BASE_OPTIC',H(a.report),H(a.png),flush=True)
if __name__=='__main__':main()
