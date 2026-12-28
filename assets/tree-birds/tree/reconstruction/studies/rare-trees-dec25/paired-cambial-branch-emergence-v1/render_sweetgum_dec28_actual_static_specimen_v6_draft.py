"""Render only one existing camera from actual independently reopened static
Sweetgum .236 corrected V6 specimen. CPU, no denoiser/OIDN, no save of source scene.
Draft optical evidence only; not lifecycle or production acceptance."""
import argparse,hashlib,json,sys,struct
from pathlib import Path
import bpy
MASTER='758d979146c5b1d279756d2fe7e214ac7fcd8ed4807be5ceb912c265b1abdaec'
AUTHOR='c951cbb8a70a6d4ab91c0670bef904776a06192081b25701c3d80aed536495bb'
AG='eed2688c16052c81b0dc48585d1b36252d7212b53444ed8c7be3a7079a50dded'
REOPEN='eb39b5706bf2148f312018c33f13106ff7053bb81dabe48e3e03f49543d21ffa'
RG='e825b5b0f33e25ee4aa1d9716be02f5353355d0e975fd55593cf3e555ce20a24'
CAMS={'whole':'Whole juvenile','root':'Root collar macro',}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def stock(w):
 a=w/'sweetgum-dec28-native-static-0236-v6-author';r=w/'sweetgum-dec28-native-static-0236-v6-reopen';m=a/'actual-sweetgum-juvenile-v6.blend';pins=[(m,MASTER),(a/'receipt.json',AUTHOR),(a/'guard.json',AG),(r/'receipt.json',REOPEN),(r/'guard.json',RG)]
 pins.extend([(w/'sweetgum-dec28-native-static-0236-author'/'actual-sweetgum-juvenile.blend','021b71f9af0a59c79d6e8bf662d3a7b55dd8af01c446396fd2cf1a666ad19ab3'),(w/'sweetgum-dec28-native-static-0236-draft-whole'/'draft.png','474762284dfb9e26182dd0a477c7f53fd3372185f4d254001e71d23c34c6ea04'),(w/'sweetgum-dec28-native-static-0236-draft-root'/'draft.png','da77559963a376729b2f8a4cbb3af66e66da5a1007e1ccaba89ff94a07497c0f')])
 pins.extend([(w/'sweetgum-dec28-native-static-0236-v2-author'/'actual-sweetgum-juvenile-v2.blend','51a3d3118d5a2cf91046b0137522ccab7e6f137009d7cb6ef8f438e775e3f730'),(w/'sweetgum-dec28-native-static-0236-v2-draft-whole'/'draft.png','fb1b42c0c1bcd7fcd716f5f0390789c5decba884b9dec1d6a2c1496d18c2ab19'),(w/'sweetgum-dec28-native-static-0236-v2-draft-root'/'draft.png','fb90d8f419baa001880307ee82c6173297c9786d2f375892ef3e8bcbb132cf0d')])
 pins.append((w/'sweetgum-dec28-native-static-0236-v3-author'/'actual-sweetgum-juvenile-v3.blend','a8f11002bb9153684fe28527f6d9cee75e6c9f79acf6adf534eb12ae21f02e86'))
 pins.append((w/'sweetgum-dec28-native-static-0236-v3-draft-whole'/'draft.png','5fc10318f50cc97fab3bd025a4f4019ca3ce6901f8b0dfa221ea3cc4993503d1'))
 pins.extend([(w/'sweetgum-dec28-native-static-0236-v4-author'/'actual-sweetgum-juvenile-v4.blend','4d1aafb7a22b3bff357910f7d14902e894f6c4b2c594511b0038c4a66e60ef74'),(w/'sweetgum-dec28-native-static-0236-v4-draft-whole'/'draft.png','6ce3abe204cbf517659efce4656b55ac2070f4503734b62aead71dfd94d7013f')])
 for p,h in pins:need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact independent author/reopen '+p.name)
 aa=json.loads((a/'receipt.json').read_bytes());rr=json.loads((r/'receipt.json').read_bytes());ag=json.loads((a/'guard.json').read_bytes());rg=json.loads((r/'guard.json').read_bytes())
 need(aa['master_sha256']==rr['master_sha256']==ag['master_sha256']==rg['master_sha256']==MASTER and ag['result']==rg['result']=='success' and aa['proof']==rr['proof'],'exact actual independent static native proof')
 need(aa['master_bytes']==m.stat().st_size==11804854 and len(rr['proof']['actual_leaf_source_ids'])==30 and rr['proof']['actual_native_root_grade_rays']==1621 and rr['proof']['actual_original_native_grass_blades']==1112 and rr['proof']['actual_native_grass_base_rays']==2224 and rr['proof']['actual_native_grain_projector_graph_verified'] and rr['actual_complete_all30_source_clearance_sha256']=='ff155aa9b480885c9d244cab41799327718c9b156a988b3593831621d915d2cd' and rr['actual_explicit_source_triangles_sha256']=='80961d4a7ffb0452cf0a384cf2cf02bee771b9ef0af5692deee11d83ea3eab38' and rr['actual_refined_donor_manifest_sha256']=='ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9','actual native V6 scope counts')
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
 j={'schema':'anuxeve.sweetgum.dec28.independent-stock-matched-native-static-v6-draft-camera','master_sha256':MASTER,'actual_independent_stock_sha256':REOPEN,'actual_author_sha256':AUTHOR,'camera':a.camera,'actual_native_camera_name':s.camera.name,'camera_location_m':list(s.camera.location),'camera_rotation_euler':list(s.camera.rotation_euler),'camera_lens_mm':s.camera.data.lens,'age':.236,'season':.5,'render_engine':'CYCLES CPU','samples':16,'denoising':False,'dimensions':[360,540],'image_sha256':sha(a.out),'image_bytes':a.out.stat().st_size,'source_master_untouched':True,'scope':'Actual corrected V6 newly authored static scene draft image; comparable prior V1 camera positions and lens retained, prior V1/V2/V3/V4 rejected images untouched; complete established source crown, refined original donor blades and geometry-bound grain. No full lifecycle, native previous master recovery, photoreal acceptance, or app claim.'}
 with a.receipt.open('x')as f:json.dump(j,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':main()
