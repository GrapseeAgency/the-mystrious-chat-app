"""Render only one existing camera from actual independently reopened static
Sweetgum .236 corrected V3 specimen. CPU, no denoiser/OIDN, no save of source scene.
Draft optical evidence only; not lifecycle or production acceptance."""
import argparse,hashlib,json,sys,struct
from pathlib import Path
import bpy
MASTER='a8f11002bb9153684fe28527f6d9cee75e6c9f79acf6adf534eb12ae21f02e86'
AUTHOR='5c5856d09f1c8f85b295b89c0276c5c3a3c3d57a51742574b967177906e7530e'
AG='49f82971cdf2806610856bb5c89cacae770b84ff4a97c116f52d1e7b18ee83a2'
REOPEN='e1db4a1da493af8f8c9c7d212467212994d90e84b90be63363ca6bdf1779fd1e'
RG='dd35c07f0d98ecf6864c3d9d8d79aade55f85dd2b12839bb6387ed6e193a714e'
CAMS={'whole':'Whole juvenile','root':'Root collar macro',}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def stock(w):
 a=w/'sweetgum-dec28-native-static-0236-v3-author';r=w/'sweetgum-dec28-native-static-0236-v3-reopen';m=a/'actual-sweetgum-juvenile-v3.blend';pins=[(m,MASTER),(a/'receipt.json',AUTHOR),(a/'guard.json',AG),(r/'receipt.json',REOPEN),(r/'guard.json',RG)]
 pins.extend([(w/'sweetgum-dec28-native-static-0236-author'/'actual-sweetgum-juvenile.blend','021b71f9af0a59c79d6e8bf662d3a7b55dd8af01c446396fd2cf1a666ad19ab3'),(w/'sweetgum-dec28-native-static-0236-draft-whole'/'draft.png','474762284dfb9e26182dd0a477c7f53fd3372185f4d254001e71d23c34c6ea04'),(w/'sweetgum-dec28-native-static-0236-draft-root'/'draft.png','da77559963a376729b2f8a4cbb3af66e66da5a1007e1ccaba89ff94a07497c0f')])
 pins.extend([(w/'sweetgum-dec28-native-static-0236-v2-author'/'actual-sweetgum-juvenile-v2.blend','51a3d3118d5a2cf91046b0137522ccab7e6f137009d7cb6ef8f438e775e3f730'),(w/'sweetgum-dec28-native-static-0236-v2-draft-whole'/'draft.png','fb1b42c0c1bcd7fcd716f5f0390789c5decba884b9dec1d6a2c1496d18c2ab19'),(w/'sweetgum-dec28-native-static-0236-v2-draft-root'/'draft.png','fb90d8f419baa001880307ee82c6173297c9786d2f375892ef3e8bcbb132cf0d')])
 for p,h in pins:need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact independent author/reopen '+p.name)
 aa=json.loads((a/'receipt.json').read_bytes());rr=json.loads((r/'receipt.json').read_bytes());ag=json.loads((a/'guard.json').read_bytes());rg=json.loads((r/'guard.json').read_bytes())
 need(aa['master_sha256']==rr['master_sha256']==ag['master_sha256']==rg['master_sha256']==MASTER and ag['result']==rg['result']=='success' and aa['proof']==rr['proof'],'exact actual independent static native proof')
 need(aa['master_bytes']==m.stat().st_size==8623375 and len(rr['proof']['actual_leaf_source_ids'])==30 and rr['proof']['actual_native_root_grade_rays']==1621 and rr['proof']['actual_original_native_grass_blades']==1112 and rr['proof']['actual_native_grass_base_rays']==2224 and rr['actual_source_distal30_clearance_sha256']=='7beeac1148b2d968fcea46dac49006f12f19465e185033f5dcf85f538613e30d' and rr['actual_source_basal_flare_clearance_sha256']=='8137054f3b0fdb819dd9faaba3871862f1472206b6f1f1f6fb0238ac9a3b3ea7' and rr['actual_source_original_grass_flare_clearance_sha256']=='83875cd0d4fe01d6fd05e5fe73ef23306937651a6e506d70e5480a027856733c','actual native scope counts')
 return m
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',required=True,type=Path);p.add_argument('--camera',required=True,choices=tuple(CAMS));p.add_argument('--out',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 m=stock(a.workspace);need(not a.out.exists() and not a.receipt.exists() and a.out.parent==a.receipt.parent,'fresh separate output')
 bpy.ops.wm.open_mainfile(filepath=str(m),load_ui=False,use_scripts=False);s=bpy.context.scene
 need(s['static_source_age']==.236 and s['static_source_season']==.5 and s.objects[CAMS[a.camera]].type=='CAMERA','actual authored inspection camera and date')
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
 j={'schema':'anuxeve.sweetgum.dec28.independent-stock-matched-native-static-v3-draft-camera','master_sha256':MASTER,'actual_independent_stock_sha256':REOPEN,'actual_author_sha256':AUTHOR,'camera':a.camera,'actual_native_camera_name':s.camera.name,'camera_location_m':list(s.camera.location),'camera_rotation_euler':list(s.camera.rotation_euler),'camera_lens_mm':s.camera.data.lens,'age':.236,'season':.5,'render_engine':'CYCLES CPU','samples':16,'denoising':False,'dimensions':[360,540],'image_sha256':sha(a.out),'image_bytes':a.out.stat().st_size,'source_master_untouched':True,'scope':'Actual corrected V3 newly authored static scene draft image; comparable prior V1 camera positions and lens retained, prior V1/V2 rejected images untouched. No full lifecycle, native previous master recovery, photoreal acceptance, or app claim.'}
 with a.receipt.open('x')as f:json.dump(j,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':main()
