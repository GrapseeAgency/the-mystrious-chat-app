"""One actual native stock-backed mature Albizia f451 diagnostic.
Exactly saved source camera; 6spp undenoised Cycles, no native save.
Full root/collar, continuous seasonal lifecycle, and art acceptance held."""
from pathlib import Path
import hashlib,json,importlib.util,sys
import numpy as np
import bpy
D=Path(__file__).resolve().parent;O=D/'dec29-silk-mature-ground-litter-differentiated-canopy-native-v1'
MASTER=O/'Persian-Silk-Mature-Ground-Litter-Differentiated-Canopy-v1.blend';AUTHOR=O/'fresh-native-author-receipt.json';STOCK=O/'fresh-native-stock-receipt.json'
P=D/'native_dec29_silk_mature_ground_litter_differentiated_canopy_author_stock_v1.py';PH='0d8f206b0ec0972ac2c7008f8f0e929a1fea7ef889252a81b53b091ae51b2321'
OLD=D/'dec28-silk-fresh-mature-crown-soil-groundsafe-undenoised-draft-v1';OLDPNG=OLD/'Persian-Silk-Fresh-Mature-Crown-Soil-Groundsafe-Undenoised-Draft.png';OLDREC=OLD/'fresh-silk-mature-crown-soil-groundsafe-draft-receipt.json'
OLDPS='8e7442a82e0ab5e0b3c5161c8cf4486345bee3606182036b32eff9ac64839122';OLDRS='6c417e9403b5e9adfd06dd845f84d743551681c73f197622ab9a49ce19f1f86a'
PERMIT='ROOT_COORDINATED_DEC29_SILK_MATURE_GROUND_LITTER_DIFFERENTIATED_CANOPY_WHOLE_UNDENOISED_DRAFT_V1_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(out,ms,ars,ss,permit):
 assert (ms,ars,ss)==('99f24cbcb6a12a3a1cde3f8e7b6a3f89b184c456bffdc61a82e34b65f12ff762','f370c1e3436390bdccf7d590bfef6552b9351a3412b33a4b7c095397150ba738','d8993f8921abcdbb73d8e9551dda743dd69c42ff36ee52c9005c757dc2c9cdbd')
 assert permit==PERMIT and out==D/'dec29-silk-mature-ground-litter-differentiated-canopy-whole-undenoised-draft-v1' and out.is_dir()and not any(out.iterdir());assert bpy.app.version[:3]==(4,3,2)and Path(bpy.data.filepath).resolve()==MASTER
 def check():assert all(p.is_file()and not p.is_symlink()and sha(p)==h for p,h in((P,PH),(MASTER,ms),(AUTHOR,ars),(STOCK,ss),(OLDPNG,OLDPS),(OLDREC,OLDRS)))
 check();spec=importlib.util.spec_from_file_location('actual_stocked_mature_silk_verifier',P);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
 A=json.loads(AUTHOR.read_bytes());R=json.loads(STOCK.read_bytes());assert A['actual_fresh_native_author_pass']and R['actual_fresh_native_stock_pass']and A['actual_master_sha256']==ms==R['actual_master_sha256']and R['actual_author_receipt_sha256']==ars and A['actual_canopy_source_sha256']==N.CPS==R['actual_canopy_source_sha256'] and A['actual_habitat_source_sha256']==N.HPS==R['actual_habitat_source_sha256'] and A['actual_litter_source_sha256']==N.LPS==R['actual_litter_source_sha256'] and A['actual_leaf_material_source_sha256']==N.MPS==R['actual_leaf_material_source_sha256']
 inputs=N.inputs();proof=N.verify(*inputs);assert proof==A['actual_stock_observations']==R['actual_stock_observations']
 S=bpy.context.scene;cam=S.camera;oldmat=[list(x)for x in cam.matrix_world];oldortho=float(cam.data.ortho_scale);assert cam.name=='Whole adult diagnostic | consistent seasonal framing' and S.frame_current==451
 settings=dict(frame=451,camera_name=cam.name,camera_matrix_world=oldmat,camera_ortho_scale=oldortho,clip_start=float(cam.data.clip_start),clip_end=float(cam.data.clip_end),dimensions=[384,682],engine='CYCLES',device='CPU',samples=6,seed=579,denoising=False,compositing=False,sequencer=False)
 S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
 S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=False;S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 for layer in S.view_layers:
  if hasattr(layer.cycles,'use_denoising'):layer.cycles.use_denoising=False
 S.use_nodes=False;S.render.use_compositing=False;S.render.use_sequencer=False;S.render.use_motion_blur=False;S.render.film_transparent=False
 assert not S.cycles.use_denoising and S.cycles.device=='CPU' and S.cycles.samples==6
 oldsettings=json.loads(OLDREC.read_bytes())['settings'];assert settings==oldsettings
 png=out/'Persian-Silk-Mature-Ground-Litter-Differentiated-Canopy-Whole-Draft.png';rec=out/'fresh-silk-mature-ground-litter-differentiated-canopy-whole-draft-receipt.json';assert not png.exists()and not rec.exists()
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.use_file_extension=True;S.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 assert png.is_file()and png.stat().st_size>100 and png.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n';assert S.camera==cam and [list(x)for x in cam.matrix_world]==oldmat and float(cam.data.ortho_scale)==oldortho;check()
 rec.write_text(json.dumps(dict(scope='Actual mature Albizia f451 exact 2850 physically sourced leaf actors, actual grass and previous-season physical litter, differentiated canopy and rooted two collars stock-backed matched whole source diagnostic, deliberately undenoised 6spp, prior basal candidate retained hidden, new basal local passed, lifecycle held; no native save, continuous life or art acceptance.',actual_native_master_sha256=ms,actual_native_author_sha256=ars,actual_native_stock_sha256=ss,actual_canopy_source_sha256=N.CPS,actual_habitat_source_sha256=N.HPS,actual_litter_source_sha256=N.LPS,actual_leaf_material_source_sha256=N.MPS,actual_source_world_verification=proof,actual_previous_rejected_draft_png_sha256=OLDPS,actual_previous_rejected_draft_receipt_sha256=OLDRS,settings=settings,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size),indent=2)+'\n')
if __name__=='__main__':
 out,ms,ars,ss,permit=sys.argv[sys.argv.index('--')+1:];main(Path(out).resolve(),ms,ars,ss,permit)
