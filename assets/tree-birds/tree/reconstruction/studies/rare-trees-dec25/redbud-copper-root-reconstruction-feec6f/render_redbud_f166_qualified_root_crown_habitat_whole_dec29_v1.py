"""One matched whole draft of actual independent-stocked f166 qualified Redbud active crown and rooted habitat specimen. Original native camera/daylight/materials,
actual 711 leaf actors and original raw wood, existing terrain.
No OIDN, no saved scene changes, no whole lifecycle/master claim.
"""
import argparse,hashlib,json,sys,struct
from pathlib import Path
import bpy
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
MASTER='15034abfc1f66fe442c32d713e090f62c7d7489bdb5e8e68bc77b30a1cdb2ffe'
STOCK='8763a8d565db79a5ad2ba2119099d05d5e3514953f1f9ebd6a60db5428aef28c'
CAM='Actual f166 whole active Redbud portrait'
def main():
 p=argparse.ArgumentParser();p.add_argument('--master',type=Path,required=True);p.add_argument('--stock-seal',type=Path,required=True);p.add_argument('--png',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath).resolve()==a.master.resolve(),'exact reopened installed runtime specimen')
 need(H(a.master)==MASTER and H(a.stock_seal)==STOCK,'exact actual stock native')
 q=json.loads(a.stock_seal.read_text());need(q['actualIndependentReopen'] and not q['wholeMaster'] and not q['artAccepted'] and q['nativeSceneSHA256']==MASTER,'actual separate native scope')
 need(not a.png.exists() and not a.report.exists(),'new output only')
 s=bpy.context.scene;need(s.frame_current==s.frame_start==s.frame_end==166 and s['source bundle sha256']=='eb559887cf083f82b5b9131b0ef7202791711df398cfc73e6e2138fb5913fe32' and s['override bundle sha256']=='8cbae86ae52dccf0eb53308ab1bad877eb6bfbfb25eae1d83c678e4d0d5ded05' and s['composition sha256']=='c4cb23a5eaf025ae7b8b87665857f012285935472b2bf52a431323a6970aa65d','exact actual source frame')
 need(len([o for o in s.objects if o.type=='MESH'])==714 and len([o for o in s.objects if o.type=='CAMERA'])==3 and not bpy.data.libraries,'original source scope')
 h=bpy.data.objects['Actual f166 source rooted near-field habitat'];need(len(h.data.vertices)==36400 and len(h.data.polygons)==15600 and s['actual habitat source sha256']=='e0734f6880129ebef306482d12cacff5386a0d1ae28dad6518e3a65f78079ce3' and s['actual habitat parent sha256']=='8915b8b151d6f552f403ab859f591f249b9a97bb92c0ef8ef6daab64d2ed60e8','actual independently proved original additive habitat')
 cam=bpy.data.objects[CAM];need(s.camera==cam and cam.type=='CAMERA' and abs(cam.data.lens-48)<1e-7 and list(cam.location)==[8.787931442260742,-13.358678817749023,6.131211757659912] and list(cam.rotation_euler)==[1.2789182662963867,-7.743048513475514e-08,0.5833730101585388],'original unchanged whole camera')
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
 report={'kind':'Actual reopened f166 Redbud qualified actual root crown habitat whole specimen draft, not whole lifecycle','masterSHA256':MASTER,'stockSealSHA256':STOCK,'frame':166,'originalCamera':cam.name,'cameraLocation':list(cam.location),'cameraEuler':list(cam.rotation_euler),'lensMM':cam.data.lens,'resolution':[640,900],'cyclesSamples':32,'twoCPUThreads':True,'denoising':False,'OIDNUsed':False,'actualNativeRendered':True,'actualPNGBytes':a.png.stat().st_size,'actualPNGSHA256':H(a.png),'nativeSourceSavedOrChanged':False,'actualHabitatVertices':36400,'actualHabitatPolygons':15600,'wholeMaster':False,'artAccepted':False}
 a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_F166_QUALIFIED_ROOT_CROWN_HABITAT_WHOLE_OPTIC',H(a.report),H(a.png),flush=True)
if __name__=='__main__':main()
