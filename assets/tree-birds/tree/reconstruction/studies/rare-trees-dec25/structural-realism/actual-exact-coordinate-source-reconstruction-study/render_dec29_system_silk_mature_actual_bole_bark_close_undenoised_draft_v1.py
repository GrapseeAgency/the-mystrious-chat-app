"""Distinct stock-backed close basal diagnostic, 6spp undenoised Cycles,
same old rendering settings, transient physically source-framed camera.
No native save or root geometry acceptance."""
from pathlib import Path
import hashlib,json,importlib.util,sys
import numpy as np
import bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent;O=D/'dec29-silk-mature-actual-bole-bark-native-v1'
MASTER=O/'Persian-Silk-Mature-Actual-Bole-Bark-v1.blend';AUTHOR=O/'fresh-native-author-receipt.json';STOCK=O/'fresh-native-stock-receipt.json'
P=D/'native_dec29_silk_mature_actual_bole_bark_author_stock_v1.py';PH='692ede259468d7983f4fd176cea6962922a1d3285ac7de7fd55bf4493d2b65bf'
PLAN=D/'DEC29-SILK-MATURE-ACTUAL-BOLE-BARK-CLOSE-CAMERA-v1.json';PLH='4cab079689a3226f816225f775d7e13bf9364e11694e725bbe9f07e2d2090ec1'
OLD=D/'dec28-silk-fresh-mature-crown-soil-groundsafe-undenoised-draft-v1';OLDPNG=OLD/'Persian-Silk-Fresh-Mature-Crown-Soil-Groundsafe-Undenoised-Draft.png';OLDREC=OLD/'fresh-silk-mature-crown-soil-groundsafe-draft-receipt.json'
OLDPS='8e7442a82e0ab5e0b3c5161c8cf4486345bee3606182036b32eff9ac64839122';OLDRS='6c417e9403b5e9adfd06dd845f84d743551681c73f197622ab9a49ce19f1f86a'
PERMIT='ROOT_COORDINATED_DEC29_SILK_MATURE_ACTUAL_BOLE_BARK_CLOSE_UNDENOISED_DRAFT_V1_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(out,ms,ars,ss,permit):
 assert (ms,ars,ss)==('cb052d10a5215fb89ee272c7138df8c9285bd262697951a3eaa00c6b63fca09f','05e12d969ffc25e1cb0c48e93494ec59f3583f2b87ae14f87735a52061edafe0','447b6a72ce7c7aa2bdd2a43e6f099490f7d651d8277fa64d81e795600e9ac6c7')
 assert permit==PERMIT and out==D/'dec29-silk-mature-actual-bole-bark-close-undenoised-draft-v1'and out.is_dir()and not any(out.iterdir());assert bpy.app.version[:3]==(4,3,2)and Path(bpy.data.filepath).resolve()==MASTER
 def check():assert all(p.is_file()and not p.is_symlink()and sha(p)==h for p,h in((P,PH),(MASTER,ms),(AUTHOR,ars),(STOCK,ss),(OLDPNG,OLDPS),(OLDREC,OLDRS),(PLAN,PLH)))
 check();spec=importlib.util.spec_from_file_location('actual_stocked_bark_verifier',P);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
 A=json.loads(AUTHOR.read_bytes());R=json.loads(STOCK.read_bytes());assert A['actual_fresh_native_author_pass']and R['actual_fresh_native_stock_pass']and A['actual_master_sha256']==ms==R['actual_master_sha256']and R['actual_author_receipt_sha256']==ars and A['actual_bark_source_sha256']==N.APS==R['actual_bark_source_sha256']
 inputs=N.inputs();proof=N.verify(*inputs);assert proof==A['actual_stock_observations']==R['actual_stock_observations']
 plan=json.loads(PLAN.read_bytes());assert all((D.parent.parent/p).is_file()and sha(D.parent.parent/p)==h for p,h in plan['source_hashes'].items())
 S=bpy.context.scene;old=S.camera;oldmat=[list(x)for x in old.matrix_world];oldortho=float(old.data.ortho_scale);assert S.frame_current==451
 name='Mature Albizia close lower bole';camdata=bpy.data.cameras.new(name);camdata.type='ORTHO';camdata.clip_start=old.data.clip_start;camdata.clip_end=old.data.clip_end;camdata.ortho_scale=plan['actual_camera_ortho_m'];cam=bpy.data.objects.new(name,camdata);S.collection.objects.link(cam);cam.matrix_world=Matrix(plan['actual_camera_matrix_world']);S.camera=cam;bpy.context.view_layer.update()
 settings=dict(frame=451,camera_name=cam.name,camera_matrix_world=[list(x)for x in cam.matrix_world],camera_ortho_scale=float(cam.data.ortho_scale),clip_start=float(cam.data.clip_start),clip_end=float(cam.data.clip_end),dimensions=[384,682],engine='CYCLES',device='CPU',samples=6,seed=579,denoising=False,compositing=False,sequencer=False)
 S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
 S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=False;S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 for layer in S.view_layers:
  if hasattr(layer.cycles,'use_denoising'):layer.cycles.use_denoising=False
 S.use_nodes=False;S.render.use_compositing=False;S.render.use_sequencer=False;S.render.use_motion_blur=False;S.render.film_transparent=False
 assert not S.cycles.use_denoising and S.cycles.device=='CPU' and S.cycles.samples==6
 oldsettings=json.loads(OLDREC.read_bytes())['settings'];assert all(settings[k]==oldsettings[k]for k in settings if k not in ('camera_name','camera_matrix_world','camera_ortho_scale'));assert np.max(abs(np.asarray(settings['camera_matrix_world'])-np.asarray(plan['actual_camera_matrix_world'])))<3e-6 and abs(settings['camera_ortho_scale']-plan['actual_camera_ortho_m'])<2e-6
 png=out/'Persian-Silk-Mature-Actual-Bole-Bark-Close-Draft.png';rec=out/'fresh-silk-mature-actual-bole-bark-close-draft-receipt.json';assert not png.exists()and not rec.exists()
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.use_file_extension=True;S.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 assert png.is_file()and png.stat().st_size>100 and png.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n';S.camera=old;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(camdata);assert S.camera==old and [list(x)for x in old.matrix_world]==oldmat and float(old.data.ortho_scale)==oldortho;check()
 rec.write_text(json.dumps(dict(scope='Actual mature Albizia f451 lower bole close diagnostic with distinct source-bounds camera, deliberately undenoised 6spp; exact old source geometry retained, root candidate holds unchanged. No native save or art acceptance.',actual_native_master_sha256=ms,actual_native_author_sha256=ars,actual_native_stock_sha256=ss,actual_bark_source_sha256=N.APS,actual_camera_plan_sha256=PLH,actual_source_world_verification=proof,actual_previous_rejected_draft_png_sha256=OLDPS,actual_previous_rejected_draft_receipt_sha256=OLDRS,settings=settings,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size),indent=2)+'\n')
if __name__=='__main__':
 out,ms,ars,ss,permit=sys.argv[sys.argv.index('--')+1:];main(Path(out).resolve(),ms,ars,ss,permit)
