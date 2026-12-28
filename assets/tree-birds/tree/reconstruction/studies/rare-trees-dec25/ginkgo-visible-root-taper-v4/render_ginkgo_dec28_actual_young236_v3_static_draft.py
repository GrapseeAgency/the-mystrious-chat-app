"""Render only one existing camera from actual independently reopened static
Ginkgo .236 initial young specimen. CPU, no denoiser/OIDN, no save of source scene.
Draft optical evidence only; not lifecycle or production acceptance."""
import argparse,hashlib,json,sys,struct
from pathlib import Path
import bpy
MASTER='ffd4c0a6978f4b1b839b0d5c3a0d6ec43a952ef32c9eb4335de542df1ee513f3'
AUTHOR='3f4a95b99282fda39dfd5aa38c1e390d275e11d5b0fd453ece476dbe98a5cac5'
AG='f8a046df67c0a2c905bb3f1c484a4130544d2a74d4abed95d11c9b1685d7cbd9'
REOPEN='000b0906f1e7c21586bbea675a7d82b9716501a14b2332b67148e3ce7a0e85a6'
RG='ab11bedd4f29e61e1fdf3475dc38366e97dd5998bb2526609c57216bb073f7e2'
CAMS={'whole':'Whole juvenile','root':'Root collar macro','collar':'Young primary collar','active-collar':'Corrected juvenile active primary collar'}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def stock(w):
 a=w/'ginkgo-dec28-young236-native-v3-author';r=w/'ginkgo-dec28-young236-native-v3-reopen';m=a/'actual-autumn-gold-young236-v3.blend';pins=[(m,MASTER),(a/'receipt.json',AUTHOR),(a/'guard.json',AG),(r/'receipt.json',REOPEN),(r/'guard.json',RG)]
 pins.extend([(w/'ginkgo-dec28-young236-native-author'/'actual-autumn-gold-young236.blend','4f0ea6fe7ebd0357cfb81cfca529b698630a3d6b410f14a815261c96f0656068'),(w/'ginkgo-dec28-young236-native-initial-draft-whole'/'draft.png','944f6c20c5c326e56f67b913e83de1c55142271c4c7cc640271ee0e58e92cbec')])
 for p,h in pins:need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact independent author/reopen '+p.name)
 aa=json.loads((a/'receipt.json').read_bytes());rr=json.loads((r/'receipt.json').read_bytes());ag=json.loads((a/'guard.json').read_bytes());rg=json.loads((r/'guard.json').read_bytes())
 need(aa['master_sha256']==rr['master_sha256']==ag['master_sha256']==rg['master_sha256']==MASTER and ag['result']==rg['result']=='success' and aa['proof']==rr['proof'],'exact actual independent static native proof')
 need(aa['master_bytes']==m.stat().st_size==13705072 and rr['proof']['actual_native_source_leaf_count']==28 and rr['proof']['actual_native_root_grade_rays']==1622 and rr['proof']['actual_original_native_grass_blades']==1084 and rr['proof']['actual_native_grass_base_rays']==2168 and rr['actual_root_source_clearance_sha256']=='8f996edfd190ca4344583b3df9678bbf79a34baa83e2796210f3827f53a9e539' and rr['actual_qualified_all27_crown_sha256']=='39a688a6353b2ad2b45c09949ef6a283e4d36ac712bd8ab8bba7ed33febb0a72' and rr['actual_current_bark_field_manifest_sha256']=='0f1614e9f707feff2dc90cb3e933fc3a09d8566ec4df6a91e13eeaf1cb844d0d' and rr['actual_final_all28_source_clearance_sha256']=='8fddc736a6376d248f6f7356cc39eea7f50f8e7b345e9e8097a0af8ecb7d5aca' and rr['proof']['actual_native_grain_projector_graph_verified'],'actual initial Ginkgo native scope counts')
 return m
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',required=True,type=Path);p.add_argument('--camera',required=True,choices=tuple(CAMS));p.add_argument('--out',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 m=stock(a.workspace);need(not a.out.exists() and not a.receipt.exists() and a.out.parent==a.receipt.parent,'fresh separate output')
 bpy.ops.wm.open_mainfile(filepath=str(m),load_ui=False,use_scripts=False);s=bpy.context.scene
 need(s['source_static_age']==.236 and s['source_static_season']==.5 and s.objects[CAMS[a.camera]].type=='CAMERA','actual authored inspection camera and date')
 s.camera=s.objects[CAMS[a.camera]]
 if a.camera=='whole':
  prev=json.loads((a.workspace/'ginkgo-dec28-young236-native-initial-draft-whole'/'receipt.json').read_bytes())
  need(list(s.camera.location)==prev['camera_location_m'] and list(s.camera.rotation_euler)==prev['camera_rotation_euler'] and s.camera.data.lens==prev['camera_lens_mm'],'actual matched initial whole camera pose and lens exact')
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
 j={'schema':'anuxeve.ginkgo.dec28.independent-stock-matched-v3-native-static-draft-camera','master_sha256':MASTER,'actual_independent_stock_sha256':REOPEN,'actual_author_sha256':AUTHOR,'camera':a.camera,'actual_native_camera_name':s.camera.name,'camera_location_m':list(s.camera.location),'camera_rotation_euler':list(s.camera.rotation_euler),'camera_lens_mm':s.camera.data.lens,'age':.236,'season':.5,'render_engine':'CYCLES CPU','samples':16,'denoising':False,'dimensions':[360,540],'image_sha256':sha(a.out),'image_bytes':a.out.stat().st_size,'source_master_untouched':True,'scope':'Actual corrected Ginkgo V3 wider/shorter source scene with all28 existing physical fans and actual native projector graph. Authored initial whole/root/primary cameras preserved; optional corrected primary collar camera separately named. Prior initial whole image/master untouched. No full lifecycle, native previous master recovery, photoreal acceptance, or app claim.'}
 with a.receipt.open('x')as f:json.dump(j,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':main()
