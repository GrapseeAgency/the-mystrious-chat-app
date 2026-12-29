"""Render only one existing camera from actual independently reopened static
Ginkgo .345 larger retirement specimen. CPU, no denoiser/OIDN, no save of source scene.
Draft optical evidence only; not lifecycle or production acceptance."""
import argparse,hashlib,json,sys,struct
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
MASTER='cbf667b069ae7450a194c79ef4fdd2d2ba799bc6d5b1d5f22ea9ef4a43a1ec09'
AUTHOR='ad3cd591e128ec8abcab304ce79e926a99cea3437ca6b09a39317e1b20b30f6c'
AG='59c6a933470d3774f5b7d9644042f5d83e1bc280b0b458c667da7edaa2bf670a'
REOPEN='37ac5e770b34ea595a5cf876be1885a0e785d8f53a9f74a8cd6ad019fb32abc5'
RG='26dbbd3091dcb875e0c708b0254f2db0fd8559510d18945b008c15a4a7a98cd2'
CAMS={'whole':'Whole larger Ginkgo'}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def stock(w):
 a=w/'ginkgo-dec28-actual-v6-0345-native-subset-author';r=w/'ginkgo-dec28-actual-v6-0345-native-subset-reopen';m=a/'actual-autumn-gold-v6-0345-subset.blend';pins=[(m,MASTER),(a/'receipt.json',AUTHOR),(a/'guard.json',AG),(r/'receipt.json',REOPEN),(r/'guard.json',RG)]
 pins.extend([(w/'ginkgo-dec28-young236-native-author'/'actual-autumn-gold-young236.blend','4f0ea6fe7ebd0357cfb81cfca529b698630a3d6b410f14a815261c96f0656068'),(w/'ginkgo-dec28-young236-native-initial-draft-whole'/'draft.png','944f6c20c5c326e56f67b913e83de1c55142271c4c7cc640271ee0e58e92cbec')])
 pins.extend([(w/'ginkgo-dec28-young236-native-v3-author'/'actual-autumn-gold-young236-v3.blend','ffd4c0a6978f4b1b839b0d5c3a0d6ec43a952ef32c9eb4335de542df1ee513f3'),(w/'ginkgo-dec28-young236-native-v3-draft-whole'/'draft.png','717a0687127201a2b7011a129cf5e54e028cb6352403053833ea0a1f1188d78f'),(w/'ginkgo-dec28-actual-native-larger-0345-retirement-author'/'guard.json','e9a7ec0cae7ddcc399b2633ad5a906e1b8f4074b54be3b75f92740efc2ff36c5'),(w/'ginkgo-dec28-actual-native-larger-0345-retirement-author'/'native.log','18df030b68255493d5e5b1e5abab85484926cf22b57e9a080cd4b9554bfac6dc')])
 for p,h in pins:need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact independent author/reopen '+p.name)
 aa=json.loads((a/'receipt.json').read_bytes());rr=json.loads((r/'receipt.json').read_bytes());ag=json.loads((a/'guard.json').read_bytes());rg=json.loads((r/'guard.json').read_bytes())
 need(aa['master_sha256']==rr['master_sha256']==ag['master_sha256']==rg['master_sha256']==MASTER and ag['result']==rg['result']=='success' and aa['proof']==rr['proof'],'exact actual independent static native proof')
 need(aa['master_bytes']==m.stat().st_size==14433393 and aa['actual_current_source_composition_sha256']==rr['actual_current_source_composition_sha256']=='68ccf7503f983335919cf9e692d3eb991bf478588e3570c62f425e3f6b282f45' and rr['proof']['actual_wood_key_sha256']=='e9e17fcf5d7b1b179034934d180c3754c8a06fab956bb8e7d2d41b494d026874' and rr['proof']['actual_native_source_leaf_count']==97 and rr['proof']['actual_native_fullsize_retirement_target_count']==12 and rr['proof']['actual_scoped_physical_target_count']==41 and rr['proof']['actual_other_source_peers_not_globally_certified']==56 and rr['proof']['actual_native_root_grade_rays']==1622 and rr['proof']['actual_original_native_grass_blades']==2444 and rr['proof']['actual_native_grass_base_rays']==4888 and rr['proof']['actual_native_grain_projector_graph_verified'],'actual larger Ginkgo static native scope counts')
 need(aa['actual_held_original_axillary_actor_ids']==rr['actual_held_original_axillary_actor_ids']==[83130,83131] and rr['proof']['actual_native_bark_field_visible_rows']==32926,'actual held identities and material rows')
 return m
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',required=True,type=Path);p.add_argument('--camera',required=True,choices=tuple(CAMS));p.add_argument('--out',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 m=stock(a.workspace);need(not a.out.exists() and not a.receipt.exists() and a.out.parent==a.receipt.parent,'fresh separate output')
 bpy.ops.wm.open_mainfile(filepath=str(m),load_ui=False,use_scripts=False);s=bpy.context.scene
 need(s['source_static_age']==.345 and s['source_static_season']==.5 and s.objects[CAMS[a.camera]].type=='CAMERA','actual authored inspection camera and date')
 s.camera=s.objects[CAMS[a.camera]]
 if a.camera=='whole':
  key=a.workspace/'ginkgo-dec28-actual-leader-material-internode-development-v6'/'Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-0p345.f32le'
  need(sha(key)=='e9e17fcf5d7b1b179034934d180c3754c8a06fab956bb8e7d2d41b494d026874','actual authored stage geometry')
  V=np.fromfile(key,'<f4').reshape(-1,3);top=float(np.max(V[:,2]));target=(0.,0.,top*.5);direction=np.array((2.8,-3.6,.55));direction=direction/np.linalg.norm(direction);pos=tuple(np.asarray(target)+direction*(top*1.67));stored=Vector(pos);rotation=(Vector(target)-stored).to_track_quat('-Z','Y').to_euler()
  need(list(s.camera.location)==list(stored) and list(s.camera.rotation_euler)==list(rotation) and s.camera.data.lens==52,'exact stage-authored whole camera (distinct from .236 camera)')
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
 j={'schema':'anuxeve.ginkgo.dec29.independent-stock-matched-v6-0345-native-subset-draft-camera','master_sha256':MASTER,'actual_independent_stock_sha256':REOPEN,'actual_author_sha256':AUTHOR,'camera':a.camera,'actual_native_camera_name':s.camera.name,'camera_location_m':list(s.camera.location),'camera_rotation_euler':list(s.camera.rotation_euler),'camera_lens_mm':s.camera.data.lens,'age':.345,'season':.5,'render_engine':'CYCLES CPU','samples':16,'denoising':False,'dimensions':[360,540],'image_sha256':sha(a.out),'image_bytes':a.out.stat().st_size,'source_master_untouched':True,'scope':'Actual V6 material-development .345 Ginkgo source subset; two impossible previous axillary cohorts held: 97 source fans (12 full-size retirement), 41 scoped physical targets and 56 other peers not globally certified. Distinct authored stage camera, previous .236 optics and held source remain preserved. No continuous/lifecycle or artistic acceptance.'}
 with a.receipt.open('x')as f:json.dump(j,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':main()
