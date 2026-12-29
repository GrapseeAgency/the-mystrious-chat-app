"""Render only one existing camera from actual independently reopened static
Ginkgo .404 living canonical specimen. CPU, no denoiser/OIDN, no save of source scene.
Draft optical evidence only; not lifecycle or production acceptance."""
import argparse,hashlib,json,sys,struct
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
MASTER='46469f87c12e245f4c1a3707d413befebe8fdc400074b96fd51740fb61c68c90'
AUTHOR='cba4e92b79cd5434e4dce7367f1a219734548580d8a66873fdfcdcfd974c5a41'
AG='5584639aec162fab50a17eee8a2eec862711d62766339f5f592d3dfbfc5d7a2f'
CAMS={'whole':'Actual full source mature portrait'}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def stock(w,REOPEN,RG):
 a=w/'sweetgum-dec29-actual-mature-terminal-yard-native-author';r=w/'sweetgum-dec29-actual-mature-terminal-yard-native-reopen';m=a/'actual-sweetgum-mature-terminal-yard.blend';pins=[(m,MASTER),(a/'receipt.json',AUTHOR),(a/'guard.json',AG),(r/'receipt.json',REOPEN),(r/'guard.json',RG)]
 for p,h in pins:need(p.is_file()and not p.is_symlink()and len(h)==64 and sha(p)==h,'exact root-provided independent author/stock '+p.name)
 aa=json.loads((a/'receipt.json').read_bytes());rr=json.loads((r/'receipt.json').read_bytes());ag=json.loads((a/'guard.json').read_bytes());rg=json.loads((r/'guard.json').read_bytes())
 need(aa['master_sha256']==rr['master_sha256']==ag['master_sha256']==rg['master_sha256']==MASTER and ag['result']==rg['result']=='success' and aa['proof']==rr['proof'] and rg['receipt_sha256']==REOPEN,'exact independent actual native stock proof')
 need(aa['master_bytes']==m.stat().st_size==22250627 and rr['proof']['actual_native_source_leaf_actor_count']==49035 and rr['proof']['actual_native_source_fruit_actor_count']==180 and rr['proof']['actual_native_source_living_cap_count']==29 and rr['proof']['actual_native_source_rooted_grass_count']==11271 and len(rr['proof']['leaf_records'])==20,'actual full mature source physical instances and scope')
 return m
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',required=True,type=Path);p.add_argument('--camera',required=True,choices=tuple(CAMS));p.add_argument('--out',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);p.add_argument('--stock-sha',required=True);p.add_argument('--stock-guard-sha',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);REOPEN=a.stock_sha;RG=a.stock_guard_sha
 m=stock(a.workspace,REOPEN,RG);need(not a.out.exists() and not a.receipt.exists() and a.out.parent==a.receipt.parent,'fresh separate output')
 bpy.ops.wm.open_mainfile(filepath=str(m),load_ui=False,use_scripts=False);s=bpy.context.scene
 need(s['actual_source_age']==1. and s['actual_source_season']==.5 and s.objects[CAMS[a.camera]].type=='CAMERA','actual authored inspection camera and date')
 s.camera=s.objects[CAMS[a.camera]]
 if a.camera=='whole':
  source=Path(__file__).resolve().parent/'Sweetgum-Dec29-Actual-Mature-Terminal-Yard-Native-Source.json'
  need(sha(source)=='53f13c086ba7474be47ab7d9d89497be83390912edc7bfb4b8a6b1bfa4b24c5f','actual exact full portrait camera source')
  z=json.loads(source.read_bytes())['actual_source_camera_fit'];stored=Vector(z['actual_camera_location_m']);target=Vector(z['actual_camera_target_m']);rotation=(target-stored).to_track_quat('-Z','Y').to_euler()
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
 stock(a.workspace,REOPEN,RG)
 j={'schema':'anuxeve.sweetgum.dec29.independent-stock-matched-mature-terminal-yard-draft-camera','master_sha256':MASTER,'actual_independent_stock_sha256':REOPEN,'actual_author_sha256':AUTHOR,'camera':a.camera,'actual_native_camera_name':s.camera.name,'camera_location_m':list(s.camera.location),'camera_rotation_euler':list(s.camera.rotation_euler),'camera_lens_mm':s.camera.data.lens,'age':1.,'season':.5,'render_engine':'CYCLES CPU','samples':16,'denoising':False,'dimensions':[360,540],'image_sha256':sha(a.out),'image_bytes':a.out.stat().st_size,'source_master_untouched':True,'scope':'Actual mature Sweetgum source 49035 original linked material foliage, 180 original fruit,29 physically qualified primary living caps,11271 rooted grass and 20 exposure classes, exact camera and independent author/reopen. Full physical canopy/seasonal and artistic acceptance held.'}
 with a.receipt.open('x')as f:json.dump(j,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':main()
