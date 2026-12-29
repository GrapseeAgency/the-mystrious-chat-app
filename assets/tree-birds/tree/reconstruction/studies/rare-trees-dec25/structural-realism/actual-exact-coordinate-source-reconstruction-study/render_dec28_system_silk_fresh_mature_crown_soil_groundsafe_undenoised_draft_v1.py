"""One actual native stock-backed mature Albizia f451 diagnostic.
Exactly saved source camera; 6spp undenoised Cycles, no native save.
Full root/collar, continuous seasonal lifecycle, and art acceptance held."""
from pathlib import Path
import hashlib,json,importlib.util,sys
import numpy as np
import bpy
D=Path(__file__).resolve().parent;O=D/'dec28-silk-fresh-mature-crown-soil-groundsafe-native-v1'
MASTER=O/'Persian-Silk-Fresh-Mature-Crown-Soil-Groundsafe-v1.blend';AUTHOR=O/'fresh-native-author-receipt.json';STOCK=O/'fresh-native-stock-receipt.json'
P=D/'native_dec28_silk_fresh_mature_crown_soil_groundsafe_author_stock_v1.py';PH='e9cba5e10bbb7c29234bcfb385209487eb21210a74976ae2a5aa0920564d6053'
OLD=D/'dec28-silk-fresh-mature-habitat-whole-undenoised-draft-v1';OLDPNG=OLD/'Persian-Silk-Fresh-Mature-Habitat-Whole-Undenoised-Draft.png';OLDREC=OLD/'fresh-silk-mature-habitat-whole-draft-receipt.json'
OLDPS='dc57dc75205a31c612c4f2a3dca2b5a664e5465b4d62f4fd994b49ecf8b1f446';OLDRS='c40f00d364f543fc22d9cd51645ac830982736f3e25db354a52208388ec3883b'
PERMIT='ROOT_COORDINATED_DEC28_SILK_FRESH_MATURE_CROWN_SOIL_GROUNDSAFE_UNDENOISED_DRAFT_V1_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(out,ms,ars,ss,permit):
 assert (ms,ars,ss)==('ec99a3804e58d3cfb5f5e3aba600c820edcf57d3ed61ca1860925c31566fc589','87e462bc32edeaa26ac526abe97cff6d2c64f7fc598b74fd1d940e0f887827d1','b3b392554db73b91c52a8bfab001f911c06323fc96a01300dd8c18583d77c199')
 assert permit==PERMIT and out==D/'dec28-silk-fresh-mature-crown-soil-groundsafe-undenoised-draft-v1' and out.is_dir()and not any(out.iterdir());assert bpy.app.version[:3]==(4,3,2)and Path(bpy.data.filepath).resolve()==MASTER
 def check():assert all(p.is_file()and not p.is_symlink()and sha(p)==h for p,h in((P,PH),(MASTER,ms),(AUTHOR,ars),(STOCK,ss),(OLDPNG,OLDPS),(OLDREC,OLDRS)))
 check();spec=importlib.util.spec_from_file_location('actual_stocked_mature_silk_verifier',P);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
 A=json.loads(AUTHOR.read_bytes());R=json.loads(STOCK.read_bytes());assert A['actual_fresh_native_author_pass']and R['actual_fresh_native_stock_pass']and A['actual_master_sha256']==ms==R['actual_master_sha256']and R['actual_author_receipt_sha256']==ars and A['actual_canopy_source_sha256']==N.CS==R['actual_canopy_source_sha256']and A['actual_soil_source_sha256']==N.MS==R['actual_soil_source_sha256']and A['actual_camera_plan_sha256']==N.PS==R['actual_camera_plan_sha256']
 inputs=N.inputs();proof=N.verify(*inputs);assert proof==A['actual_stock_observations']==R['actual_stock_observations']
 S=bpy.context.scene;cam=S.camera;oldmat=[list(x)for x in cam.matrix_world];oldortho=float(cam.data.ortho_scale);assert cam.name==N.CAM and S.frame_current==451
 settings=dict(frame=451,camera_name=cam.name,camera_matrix_world=oldmat,camera_ortho_scale=oldortho,clip_start=float(cam.data.clip_start),clip_end=float(cam.data.clip_end),dimensions=[384,682],engine='CYCLES',device='CPU',samples=6,seed=579,denoising=False,compositing=False,sequencer=False)
 S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
 S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=False;S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 for layer in S.view_layers:
  if hasattr(layer.cycles,'use_denoising'):layer.cycles.use_denoising=False
 S.use_nodes=False;S.render.use_compositing=False;S.render.use_sequencer=False;S.render.use_motion_blur=False;S.render.film_transparent=False
 assert not S.cycles.use_denoising and S.cycles.device=='CPU' and S.cycles.samples==6
 oldsettings=json.loads(OLDREC.read_bytes())['settings'];assert all(settings[k]==oldsettings[k]for k in settings if k not in ('camera_name','camera_matrix_world','camera_ortho_scale')) and settings['camera_name']!=oldsettings['camera_name'];cp=inputs[4]['actual_selected_new_camera'];assert np.max(abs(np.asarray(settings['camera_matrix_world'])-np.asarray(cp['camera_matrix_world'])))<3e-6 and abs(settings['camera_ortho_scale']-cp['ortho_scale_m'])<2e-6
 png=out/'Persian-Silk-Fresh-Mature-Crown-Soil-Groundsafe-Undenoised-Draft.png';rec=out/'fresh-silk-mature-crown-soil-groundsafe-draft-receipt.json';assert not png.exists()and not rec.exists()
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.use_file_extension=True;S.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 assert png.is_file()and png.stat().st_size>100 and png.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n';assert S.camera==cam and [list(x)for x in cam.matrix_world]==oldmat and float(cam.data.ortho_scale)==oldortho;check()
 rec.write_text(json.dumps(dict(scope='Actual mature Albizia f451 whole recovered original crown/soil independent stock diagnostic, new source-bounds ground-safe camera, deliberately undenoised 6spp, visible prior basal candidate still held; no native save, continuous life or art acceptance.',actual_native_master_sha256=ms,actual_native_author_sha256=ars,actual_native_stock_sha256=ss,actual_canopy_source_sha256=N.CS,actual_soil_source_sha256=N.MS,actual_camera_plan_sha256=N.PS,actual_source_world_verification=proof,actual_previous_rejected_draft_png_sha256=OLDPS,actual_previous_rejected_draft_receipt_sha256=OLDRS,settings=settings,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size),indent=2)+'\n')
if __name__=='__main__':
 out,ms,ars,ss,permit=sys.argv[sys.argv.index('--')+1:];main(Path(out).resolve(),ms,ars,ss,permit)
