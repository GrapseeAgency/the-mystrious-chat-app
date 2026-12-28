"""One actual fresh provisional Jac f15 draft from the independently stocked
editable specimen, original portrait retained, no save and no historical or
production visual acceptance."""
from pathlib import Path
import hashlib,importlib.util,json,sys
import bpy
D=Path(__file__).resolve().parent
O=D/'dec28-jac-f15-fresh-rooted-juvenile-apex-native-v2'
MASTER=O/'Jacaranda-Fresh-Rooted-Juvenile-Apex-f15-v1.blend'
AUTHOR=O/'fresh-native-author-receipt.json';STOCK=O/'fresh-native-stock-receipt.json'
P=D/'native_dec28_jac_f15_fresh_rooted_juvenile_apex_author_stock_v2.py'
PH='a3b7b5469b656aec41b8d61f8742b8769c345a3be59d6164e849c40126a6277e'
PERMIT='ROOT_COORDINATED_DEC28_JAC_F15_FRESH_ROOTED_CLOSE_UNDENOISED_DRAFT_V1_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(out,ms,ars,ss,permit):
 assert all(len(x)==64 and all(c in '0123456789abcdef'for c in x)for x in(ms,ars,ss))
 assert permit==PERMIT and out==D/'dec28-jac-f15-fresh-rooted-close-undenoised-draft-v1' and out.is_dir()and not any(out.iterdir())
 assert bpy.app.version[:3]==(4,3,2)and Path(bpy.data.filepath).resolve()==MASTER
 def check():
  assert all(p.is_file()and not p.is_symlink()and sha(p)==h for p,h in ((P,PH),(MASTER,ms),(AUTHOR,ars),(STOCK,ss)))
 check();spec=importlib.util.spec_from_file_location('fresh_rooted_jac_stock_verifier',P);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
 A=json.loads(AUTHOR.read_bytes());R=json.loads(STOCK.read_bytes());assert A['actual_fresh_native_author_pass']and R['actual_fresh_native_stock_pass']and A['actual_master_sha256']==ms==R['actual_master_sha256']and R['actual_author_receipt_sha256']==ars and A['actual_source_input_sha256']==N.PS==R['actual_source_input_sha256']and A['actual_source_receipt_sha256']==N.JS==R['actual_source_receipt_sha256']
 J,Z,C=N.inputs();proof=N.verify(J,Z,C);assert proof==A['actual_stock_observations']==R['actual_stock_observations']
 S=bpy.context.scene;original=S.camera;cam=bpy.data.objects[N.CAM];assert original!=cam and cam.data.type=='ORTHO'
 original_matrix=[list(x)for x in original.matrix_world];original_ortho=float(original.data.ortho_scale)
 S.camera=cam;bpy.context.view_layer.update()
 settings=dict(frame=15,camera_name=cam.name,original_camera_name=original.name,original_camera_matrix_world=original_matrix,original_camera_ortho_scale=original_ortho,camera_matrix_world=[list(x)for x in cam.matrix_world],camera_ortho_scale=float(cam.data.ortho_scale),clip_start=float(cam.data.clip_start),clip_end=float(cam.data.clip_end),dimensions=[384,682],engine='CYCLES',device='CPU',samples=6,seed=579,denoising=False,compositing=False,sequencer=False)
 S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
 S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=False;S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 for layer in S.view_layers:
  if hasattr(layer.cycles,'use_denoising'):layer.cycles.use_denoising=False
 S.use_nodes=False;S.render.use_compositing=False;S.render.use_sequencer=False;S.render.use_motion_blur=False;S.render.film_transparent=False
 assert not S.cycles.use_denoising and S.cycles.device=='CPU' and S.cycles.samples==6
 png=out/'Jacaranda-Fresh-Early-f15-Close-Undenoised-Draft.png';rec=out/'fresh-jac-f15-close-undenoised-draft-receipt.json'
 assert not png.exists()and not rec.exists();S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.use_file_extension=True;S.render.filepath=str(png)
 bpy.ops.render.render(write_still=True)
 assert png.is_file()and png.stat().st_size>100 and png.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n';S.camera=original;bpy.context.view_layer.update();assert [list(x)for x in original.matrix_world]==original_matrix and float(original.data.ortho_scale)==original_ortho;check()
 rec.write_text(json.dumps(dict(scope='Actual independently stocked fresh provisional Jac f15 true grounded root and four juvenile leaves with living apex. Separate physically derived diagnostic camera, original source portrait preserved. Undenoised 6spp Cycles CPU, no save; not historical or final art.',actual_native_master_sha256=ms,actual_native_author_sha256=ars,actual_native_stock_sha256=ss,actual_source_input_sha256=N.PS,actual_source_receipt_sha256=N.JS,actual_source_world_verification=proof,settings=settings,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size),indent=2)+'\n')
if __name__=='__main__':
 out,ms,ars,ss,permit=sys.argv[sys.argv.index('--')+1:];main(Path(out).resolve(),ms,ars,ss,permit)
