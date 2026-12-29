"""One actual native stock-backed mature Albizia f451 diagnostic.
Exactly saved source camera; 6spp undenoised Cycles, no native save.
Full root/collar, continuous seasonal lifecycle, and art acceptance held."""
from pathlib import Path
import hashlib,json,importlib.util,sys
import numpy as np
import bpy
D=Path(__file__).resolve().parent;O=D/'dec29-silk-mature-taper-cork-lenticels-native-v1'
MASTER=O/'Persian-Silk-Mature-Taper-Cork-Lenticels-v1.blend';AUTHOR=O/'fresh-native-author-receipt.json';STOCK=O/'fresh-native-stock-receipt.json';STOCKLOG=D/'dec29-silk-mature-taper-cork-lenticels-native-v1-stock-state'/'native.log';STOCKLOGHASH='15d4fa63b53100aab1dabe50462547cd99944344fa154c2c9ced6ba0a655c939'
P=D/'native_dec29_silk_mature_taper_cork_lenticel_author_stock_v1.py';PH='95529d3ea5e32dcae85124663471297db5abaec7ac6b036bc9ca75757d2057dc'
OLD=D/'dec29-silk-mature-physical-cortex-crown-habitat-whole-undenoised-draft-v1';OLDPNG=OLD/'Persian-Silk-Mature-Physical-Cortex-Crown-Habitat-Whole-Draft.png';OLDREC=OLD/'fresh-silk-mature-physical-cortex-crown-habitat-whole-draft-receipt.json'
OLDPS='10d1c755ca8a8df2565cb03e9e7ad751141a4d829efa04728cd226594f3aab63';OLDRS='d0f14e2f42d0615c281f0a44df96ed148ac4168a1b5132412e4c9472ea3c661c'
PERMIT='ROOT_COORDINATED_DEC29_SILK_MATURE_TAPER_CORK_LENTICELS_WHOLE_UNDENOISED_DRAFT_V1_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(out,ms,ars,ss,permit):
 assert (ms,ars,ss)==('80efe7ea1b5300dcb38bba5ee7959cf13a7390fadddd2cc91f3422f1b0156e71','0b3e2c4c6b7206518fee347896118f41ee7fb14b1565e2dae1f9e242264850c8','7c5f09b7b13967643adb8b179d76c5a7aca5dd31630c5f39d80b7feecbc627c6')
 assert permit==PERMIT and out==D/'dec29-silk-mature-taper-cork-lenticels-whole-undenoised-draft-v1' and out.is_dir()and not any(out.iterdir());assert bpy.app.version[:3]==(4,3,2)and Path(bpy.data.filepath).resolve()==MASTER
 def check():assert all(p.is_file()and not p.is_symlink()and sha(p)==h for p,h in((P,PH),(MASTER,ms),(AUTHOR,ars),(STOCK,ss),(STOCKLOG,STOCKLOGHASH),(OLDPNG,OLDPS),(OLDREC,OLDRS)))
 check();spec=importlib.util.spec_from_file_location('actual_stocked_mature_silk_verifier',P);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
 A=json.loads(AUTHOR.read_bytes());R=json.loads(STOCK.read_bytes());assert A['actual_fresh_native_author_pass']and R['actual_fresh_native_stock_pass']and A['actual_master_sha256']==ms==R['actual_master_sha256']and R['actual_author_receipt_sha256']==ars
 proof=N.verify(*N.inputs());assert proof==A['actual_stock_observations']==R['actual_stock_observations'] and proof['actual_v5_coherent_cortex_source_sha256']==N.TPS and proof['actual_raised_physical_cork_count']==1100 and proof['actual_cork_lenticel_source_sha256']==N.KPS and proof['actual_prior_complete_stock_exact']['actual_crown_new_source']['actual_unchanged_old_actor_count']==2850 and len(proof['actual_prior_complete_stock_exact']['actual_crown_new_source']['actual_new_stems'])==16 and proof['actual_prior_complete_stock_exact']['actual_habitat_new_source']['actual_new_grass_count']==14255
 S=bpy.context.scene;cam=S.camera;oldmat=[list(x)for x in cam.matrix_world];oldortho=float(cam.data.ortho_scale);assert cam.name=='Mature whole | ground-safe fresh viewpoint' and S.frame_current==451
 settings=dict(frame=451,camera_name=cam.name,camera_matrix_world=oldmat,camera_ortho_scale=oldortho,clip_start=float(cam.data.clip_start),clip_end=float(cam.data.clip_end),dimensions=[384,682],engine='CYCLES',device='CPU',samples=6,seed=579,denoising=False,compositing=False,sequencer=False)
 S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
 S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=False;S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 for layer in S.view_layers:
  if hasattr(layer.cycles,'use_denoising'):layer.cycles.use_denoising=False
 S.use_nodes=False;S.render.use_compositing=False;S.render.use_sequencer=False;S.render.use_motion_blur=False;S.render.film_transparent=False
 assert not S.cycles.use_denoising and S.cycles.device=='CPU' and S.cycles.samples==6
 oldsettings=json.loads(OLDREC.read_bytes())['settings'];assert settings==oldsettings
 png=out/'Persian-Silk-Mature-Taper-Cork-Lenticels-Whole-Draft.png';rec=out/'fresh-silk-mature-taper-cork-lenticels-whole-draft-receipt.json';assert not png.exists()and not rec.exists()
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.use_file_extension=True;S.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 assert png.is_file()and png.stat().st_size>100 and png.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n';assert S.camera==cam and [list(x)for x in cam.matrix_world]==oldmat and float(cam.data.ortho_scale)==oldortho;check()
 rec.write_text(json.dumps(dict(scope='Actual matched mature Albizia f451 whole diagnostic of V5 physical coherent bole taper and1100 real raised cork lenticels, exact previous 2850 original old compounds and16 new stems, original/additional rooted habitat preserved. Exact previous source camera and same studio illumination, 384x682 6spp undenoised; no new camera, art acceptance, continuous lifecycle or native save.',actual_native_master_sha256=ms,actual_native_author_sha256=ars,actual_native_stock_sha256=ss,actual_source_coherent_taper_sha256=N.TPS,actual_source_cork_lenticels_sha256=N.KPS,actual_native_stock_log_sha256=STOCKLOGHASH,actual_raised_physical_cork_count=1100,actual_old_original_compound_count=2850,actual_new_true_complete_crown_shoot_count=16,actual_old_grass_count=8378,actual_new_grass_count=14255,actual_source_world_verification=proof,actual_previous_rejected_draft_png_sha256=OLDPS,actual_previous_rejected_draft_receipt_sha256=OLDRS,settings=settings,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size),indent=2)+'\n')
if __name__=='__main__':
 out,ms,ars,ss,permit=sys.argv[sys.argv.index('--')+1:];main(Path(out).resolve(),ms,ars,ss,permit)
