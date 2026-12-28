"""One actual fresh provisional Jac f15 draft from the independently stocked
editable specimen, original portrait retained, no save and no historical or
production visual acceptance."""
from pathlib import Path
import hashlib,importlib.util,json,sys
import bpy
D=Path(__file__).resolve().parent
O=D/'dec28-jac-fresh-tapered-collar-membrane-habitat-native-v2'
MASTER=O/'Jacaranda-Fresh-Tapered-Collar-Membrane-Habitat-v2.blend'
AUTHOR=O/'fresh-native-author-receipt.json';STOCK=O/'fresh-native-stock-receipt.json'
P=D/'native_dec28_jac_fresh_tapered_collar_membrane_habitat_author_stock_v2.py'
PH='63f5607006d491770f1a505838578fc31ede87fbc78cd1975973b550ae71d6f7'
PERMIT='ROOT_COORDINATED_DEC28_JAC_FRESH_TAPERED_COLLAR_MEMBRANE_HABITAT_CLOSE_UNDENOISED_DRAFT_V2_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(out,ms,ars,ss,permit):
 assert (ms,ars,ss)==('9bbb510c497e06bf8b9625804e9f5df3b9d994f022a9386748d72c307f15ca82','8e763e96e1758e0db2aa94b63c22e0b5a5124210dbebd9c07cfcdc171b707d03','4d3cdd61710e3e8e821f384dec94a01ad9da3b7d3cfe456207979aa3ee6d1f53')
 prior=D/'dec28-jac-fresh-cotyledon-protophyll-habitat-close-undenoised-draft-v1';priorr=prior/'fresh-jac-cotyledon-protophyll-habitat-close-draft-receipt.json';priorpng=prior/'Jacaranda-Fresh-Cotyledon-Protophyll-Habitat-Close-Undenoised-Draft.png'
 assert sha(priorr)=='a2325cea4c4b6b0b921cddfef0d5804ddd9fb264fc40fe215b414f30611a911f'and sha(priorpng)=='3179aa2652da67b644d292e637c20dc8e637d23e53859ef01e551fd62cec0451';old_settings=json.loads(priorr.read_bytes())['settings']
 assert permit==PERMIT and out==D/'dec28-jac-fresh-tapered-collar-membrane-habitat-close-undenoised-draft-v2' and out.is_dir()and not any(out.iterdir())
 assert bpy.app.version[:3]==(4,3,2)and Path(bpy.data.filepath).resolve()==MASTER
 def check():
  assert all(p.is_file()and not p.is_symlink()and sha(p)==h for p,h in ((P,PH),(MASTER,ms),(AUTHOR,ars),(STOCK,ss)))
 check();spec=importlib.util.spec_from_file_location('fresh_rooted_jac_stock_verifier',P);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
 A=json.loads(AUTHOR.read_bytes());R=json.loads(STOCK.read_bytes());assert A['actual_fresh_native_author_pass']and R['actual_fresh_native_stock_pass']and A['actual_master_sha256']==ms==R['actual_master_sha256']and R['actual_author_receipt_sha256']==ars and A['actual_source_input_sha256']==N.PS==R['actual_source_input_sha256']and A['actual_source_receipt_sha256']==N.JS==R['actual_source_receipt_sha256']
 J,Z,C=N.inputs();proof=N.verify(J,Z,C);assert proof==A['actual_stock_observations']==R['actual_stock_observations']
 S=bpy.context.scene;original=S.camera;cam=bpy.data.objects[N.N.CAM];assert original!=cam and cam.data.type=='ORTHO'
 original_matrix=[list(x)for x in original.matrix_world];original_ortho=float(original.data.ortho_scale)
 S.camera=cam;bpy.context.view_layer.update()
 settings=dict(frame=15,camera_name=cam.name,original_camera_name=original.name,original_camera_matrix_world=original_matrix,original_camera_ortho_scale=original_ortho,camera_matrix_world=[list(x)for x in cam.matrix_world],camera_ortho_scale=float(cam.data.ortho_scale),clip_start=float(cam.data.clip_start),clip_end=float(cam.data.clip_end),dimensions=[384,682],engine='CYCLES',device='CPU',samples=6,seed=579,denoising=False,compositing=False,sequencer=False)
 assert settings==old_settings,('matched previous camera/settings required',settings,old_settings)
 S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
 S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=False;S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 for layer in S.view_layers:
  if hasattr(layer.cycles,'use_denoising'):layer.cycles.use_denoising=False
 S.use_nodes=False;S.render.use_compositing=False;S.render.use_sequencer=False;S.render.use_motion_blur=False;S.render.film_transparent=False
 assert not S.cycles.use_denoising and S.cycles.device=='CPU' and S.cycles.samples==6
 png=out/'Jacaranda-Fresh-Tapered-Collar-Membrane-Habitat-Close-Undenoised-Draft.png';rec=out/'fresh-jac-tapered-collar-membrane-habitat-close-draft-receipt.json'
 assert not png.exists()and not rec.exists();S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.use_file_extension=True;S.render.filepath=str(png)
 bpy.ops.render.render(write_still=True)
 assert png.is_file()and png.stat().st_size>100 and png.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n';S.camera=original;bpy.context.view_layer.update();assert [list(x)for x in original.matrix_world]==original_matrix and float(original.data.ortho_scale)==original_ortho;check()
 rec.write_text(json.dumps(dict(scope='Actual independently stocked fresh reference-guided biological Jac seedling, opposite bilobed cotyledons and first true protophylls, true rooted soil habitat. Diagnostic slot f15 only; no invented historical developmental date. Separate physically derived diagnostic camera, original source portrait preserved. Undenoised 6spp Cycles CPU, no save; not historical or final art.',actual_native_master_sha256=ms,actual_native_author_sha256=ars,actual_native_stock_sha256=ss,actual_source_input_sha256=N.PS,actual_source_receipt_sha256=N.JS,actual_source_world_verification=proof,settings=settings,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size),indent=2)+'\n')
if __name__=='__main__':
 out,ms,ars,ss,permit=sys.argv[sys.argv.index('--')+1:];main(Path(out).resolve(),ms,ars,ss,permit)
