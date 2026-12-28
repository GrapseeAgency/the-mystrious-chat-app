"""One actual native stock-backed mature Albizia f451 diagnostic.
Exactly saved source camera; 6spp undenoised Cycles, no native save.
Full root/collar, continuous seasonal lifecycle, and art acceptance held."""
from pathlib import Path
import hashlib,json,importlib.util,sys
import numpy as np
import bpy
D=Path(__file__).resolve().parent;O=D/'dec28-silk-fresh-mature-habitat-whole-native-v1'
MASTER=O/'Persian-Silk-Fresh-Mature-Habitat-Whole-v1.blend';AUTHOR=O/'fresh-native-author-receipt.json';STOCK=O/'fresh-native-stock-receipt.json'
P=D/'native_dec28_silk_fresh_mature_habitat_whole_author_stock_v1.py';PH='80fd2762cafc0d9dbb71ed9d94e117e57796761717357937b6481de63182f1f6'
OLD=D/'dec28-silk-fresh-mature-leafy-whole-undenoised-draft-v1';OLDPNG=OLD/'Persian-Silk-Fresh-Mature-Leafy-Whole-Undenoised-Draft.png';OLDREC=OLD/'fresh-silk-mature-leafy-whole-draft-receipt.json'
OLDPS='010976848b6d3c00d6b2c2967cfadbf3bb676c1d67e656d5b11185bdad73c49d';OLDRS='d07c6416569dec3806d4577a15ab1cc62faf2356d16e33cb63ca69beb3d822dd'
PERMIT='ROOT_COORDINATED_DEC28_SILK_FRESH_MATURE_HABITAT_WHOLE_UNDENOISED_DRAFT_V1_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(out,ms,ars,ss,permit):
 assert (ms,ars,ss)==('5031570397c4e0fbbc3f9aa0225357730c2f95be3ebf9f53927695b1b3535438','575e1d9f99045e5bb54922dd2805b75deff358ef4229f59f43697478e536c608','b333bce5b52204e89110a60f2bc228fed9e7a5503d95663e2007f26d0aa45d28')
 assert permit==PERMIT and out==D/'dec28-silk-fresh-mature-habitat-whole-undenoised-draft-v1' and out.is_dir()and not any(out.iterdir());assert bpy.app.version[:3]==(4,3,2)and Path(bpy.data.filepath).resolve()==MASTER
 def check():assert all(p.is_file()and not p.is_symlink()and sha(p)==h for p,h in((P,PH),(MASTER,ms),(AUTHOR,ars),(STOCK,ss),(OLDPNG,OLDPS),(OLDREC,OLDRS)))
 check();spec=importlib.util.spec_from_file_location('actual_stocked_mature_silk_verifier',P);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
 A=json.loads(AUTHOR.read_bytes());R=json.loads(STOCK.read_bytes());assert A['actual_fresh_native_author_pass']and R['actual_fresh_native_stock_pass']and A['actual_master_sha256']==ms==R['actual_master_sha256']and R['actual_author_receipt_sha256']==ars and A['actual_source_input_sha256']==N.AS==R['actual_source_input_sha256']and A['actual_source_receipt_sha256']==N.JS==R['actual_source_receipt_sha256']
 J,H,BA,BS,X=N.inputs();proof=N.verify(J,H,BA,BS,X);assert proof==A['actual_stock_observations']==R['actual_stock_observations']
 S=bpy.context.scene;cam=S.camera;oldmat=[list(x)for x in cam.matrix_world];oldortho=float(cam.data.ortho_scale);assert cam.name==N.N.CAM and S.frame_current==451
 settings=dict(frame=451,camera_name=cam.name,camera_matrix_world=oldmat,camera_ortho_scale=oldortho,clip_start=float(cam.data.clip_start),clip_end=float(cam.data.clip_end),dimensions=[384,682],engine='CYCLES',device='CPU',samples=6,seed=579,denoising=False,compositing=False,sequencer=False)
 S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
 S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=False;S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 for layer in S.view_layers:
  if hasattr(layer.cycles,'use_denoising'):layer.cycles.use_denoising=False
 S.use_nodes=False;S.render.use_compositing=False;S.render.use_sequencer=False;S.render.use_motion_blur=False;S.render.film_transparent=False
 assert not S.cycles.use_denoising and S.cycles.device=='CPU' and S.cycles.samples==6
 oldsettings=json.loads(OLDREC.read_bytes())['settings'];assert settings==oldsettings
 png=out/'Persian-Silk-Fresh-Mature-Habitat-Whole-Undenoised-Draft.png';rec=out/'fresh-silk-mature-habitat-whole-draft-receipt.json';assert not png.exists()and not rec.exists()
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.use_file_extension=True;S.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 assert png.is_file()and png.stat().st_size>100 and png.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n';assert S.camera==cam and [list(x)for x in cam.matrix_world]==oldmat and float(cam.data.ortho_scale)==oldortho;check()
 rec.write_text(json.dumps(dict(scope='Actual mature Albizia f451 whole rooted-habitat independently stocked diagnostic, exact saved camera, deliberately undenoised 6spp, visible prior basal candidate still held; no native save, continuous life or art acceptance.',actual_native_master_sha256=ms,actual_native_author_sha256=ars,actual_native_stock_sha256=ss,actual_source_input_sha256=N.AS,actual_source_receipt_sha256=N.JS,actual_source_world_verification=proof,actual_previous_matched_draft_png_sha256=OLDPS,actual_previous_matched_draft_receipt_sha256=OLDRS,settings=settings,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size),indent=2)+'\n')
if __name__=='__main__':
 out,ms,ars,ss,permit=sys.argv[sys.argv.index('--')+1:];main(Path(out).resolve(),ms,ars,ss,permit)
