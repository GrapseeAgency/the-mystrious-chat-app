"""Distinct stock-backed close basal diagnostic, 6spp undenoised Cycles,
same old rendering settings, transient physically source-framed camera.
No native save or root geometry acceptance."""
from pathlib import Path
import hashlib,json,importlib.util,sys
import numpy as np
import bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent;O=D/'dec29-silk-asymmetric-root-two-qualified-collars-native-v1'
MASTER=O/'Persian-Silk-Asymmetric-Root-Two-Qualified-Collars-v1.blend';AUTHOR=O/'fresh-native-author-receipt.json';STOCK=O/'fresh-native-stock-receipt.json'
P=D/'native_dec29_silk_asymmetric_root_two_qualified_collars_author_stock_v1.py';PH='130dded0a27ea84a6336f62ca19d0c503c5ed5c1f302b7fc3a094c262a9326a9'
PLAN=D/'DEC29-SILK-MATURE-ACTUAL-BOLE-BARK-CLOSE-CAMERA-v1.json';PLH='4cab079689a3226f816225f775d7e13bf9364e11694e725bbe9f07e2d2090ec1'
OLD=D/'dec29-silk-mature-measured-root-shoulder-close-undenoised-draft-v1';OLDPNG=OLD/'Persian-Silk-Mature-Measured-Root-Shoulder-Close-Draft.png';OLDREC=OLD/'fresh-silk-mature-measured-root-shoulder-close-draft-receipt.json'
OLDPS='856d0c2e86ad7d8e1167a7aa73ea2273b5b3606d89f61e70034d34e01582e54f';OLDRS='b4cc731f462d022f24714da43313a8e103a5b83898ca1cbd1d70674eaa6d6bff'
PERMIT='ROOT_COORDINATED_DEC29_SILK_ASYMMETRIC_ROOT_TWO_QUALIFIED_COLLARS_CLOSE_UNDENOISED_DRAFT_V1_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(out,ms,ars,ss,permit):
 assert (ms,ars,ss)==('ee7dea08da84cd79345ac56d5953e77dc042725d955c24e58a2041a7724ee7b0','da629084ca7796eb8c85bbb14963e7553cfeb2ae52bedbfbc534bcaecb45ebda','10f3c367b4f4fda7820bebff550e5ccedd8c256f26d8c6f52040c253012a5bd6')
 assert permit==PERMIT and out==D/'dec29-silk-asymmetric-root-two-qualified-collars-close-undenoised-draft-v1'and out.is_dir()and not any(out.iterdir());assert bpy.app.version[:3]==(4,3,2)and Path(bpy.data.filepath).resolve()==MASTER
 def check():assert all(p.is_file()and not p.is_symlink()and sha(p)==h for p,h in((P,PH),(MASTER,ms),(AUTHOR,ars),(STOCK,ss),(OLDPNG,OLDPS),(OLDREC,OLDRS),(PLAN,PLH)))
 check();spec=importlib.util.spec_from_file_location('actual_stocked_bark_verifier',P);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
 A=json.loads(AUTHOR.read_bytes());R=json.loads(STOCK.read_bytes());assert A['actual_fresh_native_author_pass']and R['actual_fresh_native_stock_pass']and A['actual_master_sha256']==ms==R['actual_master_sha256']and R['actual_author_receipt_sha256']==ars and A['actual_combined_source_sha256']==N.HPS==R['actual_combined_source_sha256'] and A['actual_combined_contact_receipt_sha256']==N.CPS==R['actual_combined_contact_receipt_sha256']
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
 oldsettings=json.loads(OLDREC.read_bytes())['settings'];assert settings==oldsettings;assert np.max(abs(np.asarray(settings['camera_matrix_world'])-np.asarray(plan['actual_camera_matrix_world'])))<3e-6 and abs(settings['camera_ortho_scale']-plan['actual_camera_ortho_m'])<2e-6
 png=out/'Persian-Silk-Asymmetric-Root-Two-Qualified-Collars-Close-Draft.png';rec=out/'fresh-silk-asymmetric-root-two-qualified-collars-close-draft-receipt.json';assert not png.exists()and not rec.exists()
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.use_file_extension=True;S.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 assert png.is_file()and png.stat().st_size>100 and png.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n';S.camera=old;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(camdata);assert S.camera==old and [list(x)for x in old.matrix_world]==oldmat and float(old.data.ortho_scale)==oldortho;check()
 rec.write_text(json.dumps(dict(scope='Actual mature Albizia f451 asymmetric rooted basal and two real collars matched close diagnostic with distinct source-bounds camera, deliberately undenoised 6spp; exact old source geometry retained, local geometry pass; continuous and artistic holds unchanged. No native save or art acceptance.',actual_native_master_sha256=ms,actual_native_author_sha256=ars,actual_native_stock_sha256=ss,actual_combined_source_sha256=N.HPS,actual_combined_contact_receipt_sha256=N.CPS,actual_camera_plan_sha256=PLH,actual_source_world_verification=proof,actual_previous_rejected_draft_png_sha256=OLDPS,actual_previous_rejected_draft_receipt_sha256=OLDRS,settings=settings,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size),indent=2)+'\n')
if __name__=='__main__':
 out,ms,ars,ss,permit=sys.argv[sys.argv.index('--')+1:];main(Path(out).resolve(),ms,ars,ss,permit)
