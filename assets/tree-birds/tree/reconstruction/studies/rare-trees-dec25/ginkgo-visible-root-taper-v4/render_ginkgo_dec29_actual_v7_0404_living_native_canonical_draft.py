"""Render only one existing camera from actual independently reopened static
Ginkgo .404 living canonical specimen. CPU, no denoiser/OIDN, no save of source scene.
Draft optical evidence only; not lifecycle or production acceptance."""
import argparse,hashlib,json,sys,struct
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
MASTER='e15e787d75f43718a5f84e788e99f90228e4c82b9a309057e1f0c321cf7c9e06'
AUTHOR='0fa27cc4a545b4264e95c8dce7247a160d3d58bc7dab737524e4479e5ed352cb'
AG='498e2abe196dbe0475ed2b036b75c7829cdda61fd47ad7ce2ea223323f4847bf'
REOPEN='14f21139427fd88d6eef26858c002d4bc94612ef5b11a56711f9ba34543d6101'
RG='3af768fdd620e4d19f256236159378313af085842571059258c1f651e076ea0d'
CAMS={'whole':'Whole larger Ginkgo'}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def stock(w):
 a=w/'ginkgo-dec29-actual-v7-0404-living-native-canonical-author';r=w/'ginkgo-dec29-actual-v7-0404-living-native-canonical-reopen';m=a/'actual-autumn-gold-v7-0404-living-canonical.blend';pins=[(m,MASTER),(a/'receipt.json',AUTHOR),(a/'guard.json',AG),(r/'receipt.json',REOPEN),(r/'guard.json',RG)]
 pins.extend([(w/'ginkgo-dec28-young236-native-author'/'actual-autumn-gold-young236.blend','4f0ea6fe7ebd0357cfb81cfca529b698630a3d6b410f14a815261c96f0656068'),(w/'ginkgo-dec28-young236-native-initial-draft-whole'/'draft.png','944f6c20c5c326e56f67b913e83de1c55142271c4c7cc640271ee0e58e92cbec')])
 pins.extend([(w/'ginkgo-dec28-young236-native-v3-author'/'actual-autumn-gold-young236-v3.blend','ffd4c0a6978f4b1b839b0d5c3a0d6ec43a952ef32c9eb4335de542df1ee513f3'),(w/'ginkgo-dec28-young236-native-v3-draft-whole'/'draft.png','717a0687127201a2b7011a129cf5e54e028cb6352403053833ea0a1f1188d78f'),(w/'ginkgo-dec28-actual-native-larger-0345-retirement-author'/'guard.json','e9a7ec0cae7ddcc399b2633ad5a906e1b8f4074b54be3b75f92740efc2ff36c5'),(w/'ginkgo-dec28-actual-native-larger-0345-retirement-author'/'native.log','18df030b68255493d5e5b1e5abab85484926cf22b57e9a080cd4b9554bfac6dc')])
 pins.extend([(w/'ginkgo-dec29-actual-v7-0404-living-native-author'/'guard.json','19ac1731e2e74f656b26b6487ab0abd7e2d925b36892f234f90de4bb96b3b7d8'),(w/'ginkgo-dec29-actual-v7-0404-living-native-author'/'native.log','0d5eae45c079b5300b81197fcceb9e1ddce332861956ae929912cfc1ed0e5f1a')])
 for p,h in pins:need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact independent author/reopen '+p.name)
 aa=json.loads((a/'receipt.json').read_bytes());rr=json.loads((r/'receipt.json').read_bytes());ag=json.loads((a/'guard.json').read_bytes());rg=json.loads((r/'guard.json').read_bytes())
 need(aa['master_sha256']==rr['master_sha256']==ag['master_sha256']==rg['master_sha256']==MASTER and ag['result']==rg['result']=='success' and aa['proof']==rr['proof'],'exact actual independent static native proof')
 need(aa['master_bytes']==m.stat().st_size==14994406 and aa['actual_current_source_composition_sha256']==rr['actual_current_source_composition_sha256']=='124714e4adf2c5488b1a69f4f24b7ec3b0ad43801f6fa95a046a874b25e75f44' and rr['proof']['actual_wood_key_sha256']=='e82473bf3e96f2ffed2752b9e863c2aaba4758403df19515b10183e7d4fd0d08' and rr['proof']['actual_native_source_leaf_count']==306 and rr['proof']['actual_native_fullsize_retirement_target_count']==12 and rr['proof']['actual_scoped_physical_target_count']==41 and rr['proof']['actual_other_source_peers_not_globally_certified']==265 and rr['proof']['actual_native_root_grade_rays']==1622 and rr['proof']['actual_original_native_grass_blades']==2428 and rr['proof']['actual_native_grass_base_rays']==4856 and rr['proof']['actual_native_grain_projector_graph_verified'],'actual larger Ginkgo static native scope counts')
 need(aa['actual_held_original_axillary_actor_ids']==rr['actual_held_original_axillary_actor_ids']==[83130,83131] and rr['proof']['actual_native_bark_field_visible_rows']==35905,'actual held identities and material rows')
 return m
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',required=True,type=Path);p.add_argument('--camera',required=True,choices=tuple(CAMS));p.add_argument('--out',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 m=stock(a.workspace);need(not a.out.exists() and not a.receipt.exists() and a.out.parent==a.receipt.parent,'fresh separate output')
 bpy.ops.wm.open_mainfile(filepath=str(m),load_ui=False,use_scripts=False);s=bpy.context.scene
 need(s['source_static_age']==.404 and s['source_static_season']==.5 and s.objects[CAMS[a.camera]].type=='CAMERA','actual authored inspection camera and date')
 s.camera=s.objects[CAMS[a.camera]]
 if a.camera=='whole':
  source=Path(__file__).resolve().parent/'Ginkgo-Dec29-Actual-V7-0404-Living-Native-Canonical-Source-Composition.json'
  need(sha(source)=='124714e4adf2c5488b1a69f4f24b7ec3b0ad43801f6fa95a046a874b25e75f44','actual exact full portrait camera source')
  z=json.loads(source.read_bytes())['actual_current_camera'];stored=Vector(z['actual_camera_location_m']);target=Vector(z['actual_camera_target_m']);rotation=(target-stored).to_track_quat('-Z','Y').to_euler()
  need(list(s.camera.location)==list(stored) and list(s.camera.rotation_euler)==list(rotation) and s.camera.data.lens==52. and s.camera.data.sensor_fit=='VERTICAL' and s.camera.data.sensor_height==36.,'actual exact full portrait authored camera')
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
 j={'schema':'anuxeve.ginkgo.dec29.independent-stock-matched-v7-0404-living-native-canonical-draft-camera','master_sha256':MASTER,'actual_independent_stock_sha256':REOPEN,'actual_author_sha256':AUTHOR,'camera':a.camera,'actual_native_camera_name':s.camera.name,'camera_location_m':list(s.camera.location),'camera_rotation_euler':list(s.camera.rotation_euler),'camera_lens_mm':s.camera.data.lens,'age':.404,'season':.5,'render_engine':'CYCLES CPU','samples':16,'denoising':False,'dimensions':[360,540],'image_sha256':sha(a.out),'image_bytes':a.out.stat().st_size,'source_master_untouched':True,'scope':'Actual V7 .404 canonical Ginkgo source subset, original 306 source fans (12 full-size retirement), 41 scoped physical targets and 265 other peers not globally certified; two original axillary cohorts held. Living cap, root taper, current bark and full portrait camera. Newer material rosette source work is separate, not part of this master. No continuous/lifecycle or artistic acceptance.'}
 with a.receipt.open('x')as f:json.dump(j,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':main()
