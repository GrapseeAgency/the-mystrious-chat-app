"""One matched whole draft of actual independent-stocked f82 raw Redbud
young composition specimen. Original native camera/daylight/materials,
actual forty leaf actors and original raw wood, existing terrain.
No OIDN, no saved scene changes, no whole lifecycle/master claim.
"""
import argparse,hashlib,json,sys,struct
from pathlib import Path
import bpy
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
MASTER='7cf964033f356212db9a09570fc56005e3d29a4467b28af92ec62666db29c9d7'
STOCK='dfd4093a7f522ffff4bc2195799c98dc4ec66046dfa5d2d3d3547af3953b7ba4'
CAM='Whole actual young specimen portrait'
def main():
 p=argparse.ArgumentParser();p.add_argument('--master',type=Path,required=True);p.add_argument('--stock-seal',type=Path,required=True);p.add_argument('--png',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath).resolve()==a.master.resolve(),'exact reopened installed runtime specimen')
 need(H(a.master)==MASTER and H(a.stock_seal)==STOCK,'exact actual stock native')
 q=json.loads(a.stock_seal.read_text());need(q['actualIndependentReopen'] and not q['wholeMaster'] and not q['rendered'] and q['nativeSceneSHA256']==MASTER,'actual separate native scope')
 need(not a.png.exists() and not a.report.exists(),'new output only')
 s=bpy.context.scene;need(s.frame_current==s.frame_start==s.frame_end==82 and s['source bundle sha256']=='75db38ab9f87cea53e12948ab8f8614519d8ff1b5b470e3fafe71393b5048c26','exact actual source frame')
 need(len([o for o in s.objects if o.type=='MESH'])==42 and len([o for o in s.objects if o.type=='CAMERA'])==4 and not bpy.data.libraries,'original source scope')
 cam=bpy.data.objects[CAM];need(s.camera==cam and cam.type=='CAMERA' and abs(cam.data.lens-48)<1e-7,'original unchanged whole camera')
 need(s.render.engine=='CYCLES' and s.cycles.device=='CPU' and s.cycles.samples==32 and (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(640,900,100),'original stored draft configuration')
 s.cycles.use_denoising=False
 for v in s.view_layers:
  if hasattr(v.cycles,'use_denoising'):v.cycles.use_denoising=False
 need(not s.cycles.use_denoising and all(not getattr(v.cycles,'use_denoising',False) for v in s.view_layers),'no denoising')
 s.render.threads_mode='FIXED';s.render.threads=2;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.use_file_extension=False;s.render.filepath=str(a.png)
 bpy.ops.render.render(write_still=True)
 need(a.png.is_file() and a.png.stat().st_size>100,'actual rendered PNG')
 with a.png.open('rb') as f:h=f.read(24)
 need(h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',h[16:24])==(640,900),'original draft dimensions')
 need(H(a.master)==MASTER,'native master bytes unchanged')
 report={'kind':'Actual reopened f82 Redbud raw young composition whole specimen draft, not whole lifecycle','masterSHA256':MASTER,'stockSealSHA256':STOCK,'frame':82,'originalCamera':cam.name,'cameraLocation':list(cam.location),'cameraEuler':list(cam.rotation_euler),'lensMM':cam.data.lens,'resolution':[640,900],'cyclesSamples':32,'twoCPUThreads':True,'denoising':False,'OIDNUsed':False,'actualNativeRendered':True,'actualPNGBytes':a.png.stat().st_size,'actualPNGSHA256':H(a.png),'nativeSourceSavedOrChanged':False,'wholeMaster':False,'artAccepted':False}
 a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_F82_YOUNG_WHOLE_OPTIC',H(a.report),H(a.png),flush=True)
if __name__=='__main__':main()
