"""Render only one existing camera from actual independently reopened static
Ginkgo .236 initial young specimen. CPU, no denoiser/OIDN, no save of source scene.
Draft optical evidence only; not lifecycle or production acceptance."""
import argparse,hashlib,json,sys,struct
from pathlib import Path
import bpy
MASTER='4f0ea6fe7ebd0357cfb81cfca529b698630a3d6b410f14a815261c96f0656068'
AUTHOR='e701f5291c87ca3f59e00c09cd0ce5324b676d227b0ae2219dc5cd160f014a0e'
AG='487f9211873ab643e28222ac0377cdabfd5cffcdcd33273e1215d42e32588a5a'
REOPEN='1599a48651016aef9884cca7442318892e2dae340a92de9a477b896bb273bdc2'
RG='9696fb72fa97b7e390d3ba71ad7d8ea9a3523d85a6c1169ca03349b609d3aad5'
CAMS={'whole':'Whole juvenile','root':'Root collar macro','collar':'Young primary collar'}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def stock(w):
 a=w/'ginkgo-dec28-young236-native-author';r=w/'ginkgo-dec28-young236-native-reopen';m=a/'actual-autumn-gold-young236.blend';pins=[(m,MASTER),(a/'receipt.json',AUTHOR),(a/'guard.json',AG),(r/'receipt.json',REOPEN),(r/'guard.json',RG)]
 for p,h in pins:need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact independent author/reopen '+p.name)
 aa=json.loads((a/'receipt.json').read_bytes());rr=json.loads((r/'receipt.json').read_bytes());ag=json.loads((a/'guard.json').read_bytes());rg=json.loads((r/'guard.json').read_bytes())
 need(aa['master_sha256']==rr['master_sha256']==ag['master_sha256']==rg['master_sha256']==MASTER and ag['result']==rg['result']=='success' and aa['proof']==rr['proof'],'exact actual independent static native proof')
 need(aa['master_bytes']==m.stat().st_size==13612621 and rr['proof']['actual_native_source_leaf_count']==27 and rr['proof']['actual_native_root_grade_rays']==1622 and rr['proof']['actual_original_native_grass_blades']==1084 and rr['proof']['actual_native_grass_base_rays']==2168 and rr['actual_root_source_clearance_sha256']=='8f996edfd190ca4344583b3df9678bbf79a34baa83e2796210f3827f53a9e539' and rr['actual_qualified_all27_crown_sha256']=='39a688a6353b2ad2b45c09949ef6a283e4d36ac712bd8ab8bba7ed33febb0a72' and rr['actual_current_bark_field_manifest_sha256']=='63854b8faf9ce41390de53f6d30dbb008a463bd185d30ae0e46ed41e60d9d6d3','actual initial Ginkgo native scope counts')
 return m
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',required=True,type=Path);p.add_argument('--camera',required=True,choices=tuple(CAMS));p.add_argument('--out',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 m=stock(a.workspace);need(not a.out.exists() and not a.receipt.exists() and a.out.parent==a.receipt.parent,'fresh separate output')
 bpy.ops.wm.open_mainfile(filepath=str(m),load_ui=False,use_scripts=False);s=bpy.context.scene
 need(s['source_static_age']==.236 and s['source_static_season']==.5 and s.objects[CAMS[a.camera]].type=='CAMERA','actual authored inspection camera and date')
 s.camera=s.objects[CAMS[a.camera]]
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=False
 if hasattr(s.cycles,'use_preview_denoising'):s.cycles.use_preview_denoising=False
 for vl in s.view_layers:
  if hasattr(vl.cycles,'use_denoising'):vl.cycles.use_denoising=False
 s.render.resolution_x=360;s.render.resolution_y=540;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_persistent_data=False
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.filepath=str(a.out)
 s.render.film_transparent=False
 bpy.ops.render.render(write_still=True)
 need(a.out.is_file() and not a.out.is_symlink() and 1024<a.out.stat().st_size<80_000_000,'native PNG output')
 with a.out.open('rb')as f:b=f.read(24)
 need(b[:8]==b'\x89PNG\r\n\x1a\n' and tuple(struct.unpack('>2I',b[16:24]))==(360,540),'actual rendered PNG dimensions')
 stock(a.workspace)
 j={'schema':'anuxeve.ginkgo.dec28.independent-stock-matched-initial-native-static-draft-camera','master_sha256':MASTER,'actual_independent_stock_sha256':REOPEN,'actual_author_sha256':AUTHOR,'camera':a.camera,'actual_native_camera_name':s.camera.name,'camera_location_m':list(s.camera.location),'camera_rotation_euler':list(s.camera.rotation_euler),'camera_lens_mm':s.camera.data.lens,'age':.236,'season':.5,'render_engine':'CYCLES CPU','samples':16,'denoising':False,'dimensions':[360,540],'image_sha256':sha(a.out),'image_bytes':a.out.stat().st_size,'source_master_untouched':True,'scope':'Actual initial young Ginkgo independently stocked scene draft image; original authored whole/root/primary camera and lens retained; not yet post-initial projector or collar taper. No full lifecycle, native previous master recovery, photoreal acceptance, or app claim.'}
 with a.receipt.open('x')as f:json.dump(j,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':main()
