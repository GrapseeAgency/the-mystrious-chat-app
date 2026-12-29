"""First actual full provisional Jac mature static f451 diagnostic.
Exact native author/independent stock, saved source camera, no save.
Raw separate roots, global source and artistic holds retained."""
from pathlib import Path
import hashlib,json,importlib.util,sys
import numpy as np
import bpy
D=Path(__file__).resolve().parent;O=D/'dec29-jac-mature-graded-herbaceous-habitat-native-v1'
MASTER=O/'Provisional-Jac-Mature-Graded-Herbaceous-Habitat-v1.blend';AUTHOR=O/'fresh-native-author-receipt.json';STOCK=O/'fresh-native-stock-receipt.json'
P=D/'native_dec29_jac_mature_graded_herbaceous_habitat_author_stock_v1.py';PH='6bc0afd2501506cec1e71ff914d576c438c39ceb91d9f3b344f51c2191279918'
PERMIT='ROOT_COORDINATED_DEC29_JAC_MATURE_GRADED_HERBACEOUS_HABITAT_WHOLE_UNDENOISED_DRAFT_V1_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(out,ms,ars,ss,permit):
 assert (ms,ars,ss)==('1ce805d09cd67ba02907285a3bbd450c2d774ed2ec32c39376e48536b2e00a52','d49da5b641194bbfbcb37d3ac8ed4d8b2a9951f71fa57aa30587a14777f0ffcb','64ba0a07a0c3e750710105db5b3273ff94a84de993b42015c6e3f3f809a63330')
 assert permit==PERMIT and out==D/'dec29-jac-mature-graded-herbaceous-habitat-whole-undenoised-draft-v1'and out.is_dir()and not any(out.iterdir());assert bpy.app.version[:3]==(4,3,2)and Path(bpy.data.filepath).resolve()==MASTER
 def check():assert all(p.is_file()and not p.is_symlink()and sha(p)==h for p,h in((P,PH),(MASTER,ms),(AUTHOR,ars),(STOCK,ss)))
 check();spec=importlib.util.spec_from_file_location('actual_stocked_jac_whole_verifier',P);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
 A=json.loads(AUTHOR.read_bytes());R=json.loads(STOCK.read_bytes());assert A['actual_fresh_native_author_pass']and R['actual_fresh_native_stock_pass']and A['actual_master_sha256']==ms==R['actual_master_sha256']and R['actual_author_receipt_sha256']==ars and A['actual_habitat_source_sha256']==N.HPS==R['actual_habitat_source_sha256'] and A['actual_soil_source_sha256']==N.MPS==R['actual_soil_source_sha256']
 inputs=N.inputs();proof=N.verify(*inputs);assert proof==A['actual_stock_observations']==R['actual_stock_observations']
 S=bpy.context.scene;cam=S.camera;oldmat=[list(x)for x in cam.matrix_world];oldortho=float(cam.data.ortho_scale);assert cam.name==N.N.N.CAM and S.frame_current==451
 settings=dict(frame=451,camera_name=cam.name,camera_matrix_world=oldmat,camera_ortho_scale=oldortho,clip_start=float(cam.data.clip_start),clip_end=float(cam.data.clip_end),dimensions=[384,682],engine='CYCLES',device='CPU',samples=6,seed=579,denoising=False,compositing=False,sequencer=False)
 S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
 S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=False;S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 for layer in S.view_layers:
  if hasattr(layer.cycles,'use_denoising'):layer.cycles.use_denoising=False
 S.use_nodes=False;S.render.use_compositing=False;S.render.use_sequencer=False;S.render.use_motion_blur=False;S.render.film_transparent=False
 assert not S.cycles.use_denoising and S.cycles.device=='CPU' and S.cycles.samples==6
 prior=D/'dec29-jac-mature-measured-root-shoulder-whole-undenoised-draft-v1';oldpng=prior/'Provisional-Jac-Mature-Measured-Root-Whole-Draft.png';oldrec=prior/'fresh-jac-mature-measured-root-whole-draft-receipt.json';assert sha(oldpng)=='07ae8e079d01020da1f4b2a938c2c97395fded4a6d9c68de60ffaa010e3639fb'and sha(oldrec)=='dff0fb363580c0c521a1db5cc02a88defae16fcb3b6756c3b1b0fef98bd165e7'
 assert settings==json.loads(oldrec.read_bytes())['settings']
 assert np.max(abs(np.asarray(oldmat)-inputs[-1][-1][1]['actual_camera_world']))<3e-6 and abs(oldortho-float(inputs[-1][-1][1]['actual_camera_ortho']))<3e-6
 png=out/'Provisional-Jac-Mature-Graded-Herbaceous-Habitat-Whole-Draft.png';rec=out/'fresh-jac-mature-graded-herbaceous-habitat-whole-draft-receipt.json';assert not png.exists()and not rec.exists()
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.use_file_extension=True;S.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 assert png.is_file()and png.stat().st_size>100 and png.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n';assert S.camera==cam and [list(x)for x in cam.matrix_world]==oldmat and float(cam.data.ortho_scale)==oldortho;check()
 rec.write_text(json.dumps(dict(scope='Actual graded herbaceous habitat mature provisional Jac f451 matched whole diagnostic, 6spp undenoised; original raw roots hidden preserved, full historic merge, continuous and art held. No native save.',actual_native_master_sha256=ms,actual_native_author_sha256=ars,actual_native_stock_sha256=ss,actual_habitat_source_sha256=N.HPS,actual_soil_source_sha256=N.MPS,actual_source_world_verification=proof,settings=settings,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size),indent=2)+'\n')
if __name__=='__main__':
 out,ms,ars,ss,permit=sys.argv[sys.argv.index('--')+1:];main(Path(out).resolve(),ms,ars,ss,permit)
