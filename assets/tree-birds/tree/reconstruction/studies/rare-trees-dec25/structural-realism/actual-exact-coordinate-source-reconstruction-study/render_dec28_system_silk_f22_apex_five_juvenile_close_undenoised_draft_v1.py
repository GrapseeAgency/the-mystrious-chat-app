"""One actual independently stocked Silk f22 five juvenile/rounded apex
same prior secondary diagnostic view. Explicit 6spp undenoised Cycles,
no native save, no historical/full lifecycle/visual acceptance."""
from pathlib import Path
import hashlib,json,importlib.util,sys
import numpy as np
import bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent;O=D/'dec28-silk-f22-apex-five-juvenile-native-v1'
MASTER=O/'Persian-Silk-f22-Apex-Five-Juvenile-v1.blend';AUTHOR=O/'fresh-native-author-receipt.json';STOCK=O/'fresh-native-stock-receipt.json'
P=D/'native_dec28_silk_f22_apex_five_juvenile_author_stock_v1.py';PH='e9eeecc56bc6b4efc2f45cf35815ed4353cabe85ee0ad8eec6f3e6160096070a'
PLAN=D/'DEC28-SILK-SEEDLING-OPTIC-AND-CLOSE-CAMERA-v1.json';PS='b8aea900bf34e740a586ed714e7c7c7c77e44eb55f72356f62d9b8f2a0b08d38'
PERMIT='ROOT_COORDINATED_DEC28_SILK_F22_APEX_FIVE_JUVENILE_CLOSE_UNDENOISED_DRAFT_V1_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(out,ms,ars,ss,permit):
 assert (ms,ars,ss)==('bea5bae6c31aecf913bb10a39cd15517eeb4f814cbc3c9713145c3defcd7235e','204c572a7fed94545f7ec90f60a6f0ade0d0ab3f2ad729f2f60b17b8da22eb7b','a4b355b3841dfeb9ea531fbc12d0b07fee8a6e3f6ff3754fa2af6e042e2eb60b')
 assert permit==PERMIT and out==D/'dec28-silk-f22-apex-five-juvenile-close-undenoised-draft-v1'and out.is_dir()and not any(out.iterdir());assert bpy.app.version[:3]==(4,3,2)and Path(bpy.data.filepath).resolve()==MASTER
 def check():assert all(p.is_file()and not p.is_symlink()and sha(p)==h for p,h in((P,PH),(PLAN,PS),(MASTER,ms),(AUTHOR,ars),(STOCK,ss)))
 check();spec=importlib.util.spec_from_file_location('actual_stocked_silk_five_juvenile_verifier',P);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
 A=json.loads(AUTHOR.read_bytes());R=json.loads(STOCK.read_bytes());assert A['actual_fresh_native_author_pass']and R['actual_fresh_native_stock_pass']and A['actual_master_sha256']==ms==R['actual_master_sha256']and R['actual_author_receipt_sha256']==ars and A['actual_source_input_sha256']==N.PS==R['actual_source_input_sha256']and A['actual_source_receipt_sha256']==N.JS==R['actual_source_receipt_sha256']
 J,K,Z,M=N.inputs();proof=N.verify(J,K,Z,M);assert proof==A['actual_stock_observations']==R['actual_stock_observations']
 S=bpy.context.scene;original=S.camera;oldmat=[list(x)for x in original.matrix_world];oldortho=float(original.data.ortho_scale);assert original.name==K['original_camera_name']
 plan=json.loads(PLAN.read_bytes());assert plan['actual_optic_rejected'];cp=plan['secondary_camera_plan'];assert cp['frame']==22.
 data=bpy.data.cameras.new(cp['camera_name']);data.type='ORTHO';data.clip_start=.004;data.clip_end=450.;data.ortho_scale=cp['selected']['ortho_scale_m'];cam=bpy.data.objects.new(cp['camera_name'],data);S.collection.objects.link(cam);cam.matrix_world=Matrix(cp['selected']['camera_matrix_world']);S.camera=cam;bpy.context.view_layer.update()
 assert np.max(abs(np.asarray(cam.matrix_world,dtype='f8')-np.asarray(cp['selected']['camera_matrix_world'])))<2e-6 and abs(float(data.ortho_scale)-cp['selected']['ortho_scale_m'])<2e-7
 settings=dict(frame=22,camera_name=cam.name,source_camera_plan_sha256=PS,original_camera_name=original.name,original_camera_matrix_world=oldmat,original_camera_ortho_scale=oldortho,camera_matrix_world=[list(x)for x in cam.matrix_world],camera_ortho_scale=float(cam.data.ortho_scale),clip_start=float(cam.data.clip_start),clip_end=float(cam.data.clip_end),dimensions=[384,682],engine='CYCLES',device='CPU',samples=6,seed=579,denoising=False,compositing=False,sequencer=False)
 S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
 S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=False;S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 for layer in S.view_layers:
  if hasattr(layer.cycles,'use_denoising'):layer.cycles.use_denoising=False
 S.use_nodes=False;S.render.use_compositing=False;S.render.use_sequencer=False;S.render.use_motion_blur=False;S.render.film_transparent=False
 assert not S.cycles.use_denoising and S.cycles.device=='CPU' and S.cycles.samples==6
 png=out/'Persian-Silk-f22-Apex-Five-Juvenile-Close-Undenoised-Draft.png';rec=out/'fresh-silk-f22-apex-five-juvenile-close-draft-receipt.json';assert not png.exists()and not rec.exists()
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.use_file_extension=True;S.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 assert png.is_file()and png.stat().st_size>100 and png.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n';S.camera=original;bpy.data.objects.remove(cam,do_unlink=True);bpy.context.view_layer.update();assert [list(x)for x in original.matrix_world]==oldmat and float(original.data.ortho_scale)==oldortho;check()
 rec.write_text(json.dumps(dict(scope='Actual independently stocked Silk f22 five juvenile/source rounded apex in exact prior same diagnostic camera, deliberately undenoised 6spp; no native save, historical/full lifecycle/visual acceptance.',actual_native_master_sha256=ms,actual_native_author_sha256=ars,actual_native_stock_sha256=ss,actual_source_input_sha256=N.PS,actual_source_receipt_sha256=N.JS,actual_source_world_verification=proof,settings=settings,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size),indent=2)+'\n')
if __name__=='__main__':
 out,ms,ars,ss,permit=sys.argv[sys.argv.index('--')+1:];main(Path(out).resolve(),ms,ars,ss,permit)
