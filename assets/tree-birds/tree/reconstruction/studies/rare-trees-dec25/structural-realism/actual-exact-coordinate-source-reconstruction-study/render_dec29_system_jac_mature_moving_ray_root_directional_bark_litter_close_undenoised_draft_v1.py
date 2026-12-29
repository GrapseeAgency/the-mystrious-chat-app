"""Distinct stock-backed close basal diagnostic, 6spp undenoised Cycles,
same old rendering settings, transient physically source-framed camera.
No native save or root geometry acceptance."""
from pathlib import Path
import hashlib,json,importlib.util,sys
import numpy as np
import bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent;O=D/'dec29-jac-mature-moving-ray-root-directional-bark-litter-native-v2'
MASTER=O/'Provisional-Jac-Mature-Moving-Ray-Root-Directional-Bark-Litter-v2.blend';AUTHOR=O/'fresh-native-author-receipt.json';STOCK=O/'fresh-native-stock-receipt.json'
P=D/'native_dec29_jac_mature_moving_ray_root_directional_bark_litter_author_stock_v2.py';PH='12be72bc0f645bf1970671f40cbcd925f71faaff91fd671245d56dd19f655ac5'
PLAN=D/'DEC29-JAC-MEASURED-ROOT-SHOULDER-CLOSE-CAMERA-v1.json';PLH='eddd95d5b5a4fa35f2b44be27116c2de8d6c1be4f0830808b51a93c80397934d'
OLD=D/'dec29-jac-mature-measured-root-shoulder-close-undenoised-draft-v1';OLDPNG=OLD/'Provisional-Jac-Mature-Measured-Root-Shoulder-Close-Draft.png';OLDREC=OLD/'fresh-jac-mature-measured-root-shoulder-close-draft-receipt.json'
OLDPS='6f2bdb4e2b38729dba06c803bb5fc9098ba3c7e85a7f4212f7186e5486e5715f';OLDRS='70d3117660cb4fa3fcb77d0780fb6f266d096787d21fa3689db239a1f2e38117'
PERMIT='ROOT_COORDINATED_DEC29_JAC_MATURE_MOVING_RAY_ROOT_DIRECTIONAL_BARK_LITTER_CLOSE_UNDENOISED_DRAFT_V1_ONLY'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(out,ms,ars,ss,permit):
 assert (ms,ars,ss)==('2b1f7b0a57c3fa2a1ab15b26bdd1ceb7456275462bb7ddd131095f5f0df6cce3','366779d6e821b3ce69716e55fb86bf9908f4cde3fe4fe13258e76e5043e1e004','ed203c69b4e67e932a3443b03fc3a770052df78a530ae4a3c31c3912d67f61e8')
 assert permit==PERMIT and out==D/'dec29-jac-mature-moving-ray-root-directional-bark-litter-close-undenoised-draft-v1'and out.is_dir()and not any(out.iterdir());assert bpy.app.version[:3]==(4,3,2)and Path(bpy.data.filepath).resolve()==MASTER
 def check():assert all(p.is_file()and not p.is_symlink()and sha(p)==h for p,h in((P,PH),(MASTER,ms),(AUTHOR,ars),(STOCK,ss),(OLDPNG,OLDPS),(OLDREC,OLDRS),(PLAN,PLH)))
 check();spec=importlib.util.spec_from_file_location('actual_stocked_bark_verifier',P);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
 A=json.loads(AUTHOR.read_bytes());R=json.loads(STOCK.read_bytes());assert A['actual_fresh_native_author_pass']and R['actual_fresh_native_stock_pass']and A['actual_master_sha256']==ms==R['actual_master_sha256']and R['actual_author_receipt_sha256']==ars and A['actual_source_geometry_sha256']==N.HPS==R['actual_source_geometry_sha256'] and A['actual_source_bark_sha256']==N.MPS==R['actual_source_bark_sha256'] and A['actual_source_litter_sha256']==N.LPS==R['actual_source_litter_sha256']
 inputs=N.inputs();proof=N.verify(*inputs);assert proof==A['actual_stock_observations']==R['actual_stock_observations']
 plan=json.loads(PLAN.read_bytes());assert all((D.parent.parent/p).is_file()and sha(D.parent.parent/p)==h for p,h in plan['source_hashes'].items())
 S=bpy.context.scene;old=S.camera;oldmat=[list(x)for x in old.matrix_world];oldortho=float(old.data.ortho_scale);assert S.frame_current==451
 name='Mature provisional Jac measured basal close';camdata=bpy.data.cameras.new(name);camdata.type='ORTHO';camdata.clip_start=old.data.clip_start;camdata.clip_end=old.data.clip_end;camdata.ortho_scale=plan['actual_camera_ortho_m'];cam=bpy.data.objects.new(name,camdata);S.collection.objects.link(cam);cam.matrix_world=Matrix(plan['actual_camera_matrix_world']);S.camera=cam;bpy.context.view_layer.update()
 settings=dict(frame=451,camera_name=cam.name,camera_matrix_world=[list(x)for x in cam.matrix_world],camera_ortho_scale=float(cam.data.ortho_scale),clip_start=float(cam.data.clip_start),clip_end=float(cam.data.clip_end),dimensions=[384,682],engine='CYCLES',device='CPU',samples=6,seed=579,denoising=False,compositing=False,sequencer=False)
 S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
 S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=False;S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 for layer in S.view_layers:
  if hasattr(layer.cycles,'use_denoising'):layer.cycles.use_denoising=False
 S.use_nodes=False;S.render.use_compositing=False;S.render.use_sequencer=False;S.render.use_motion_blur=False;S.render.film_transparent=False
 assert not S.cycles.use_denoising and S.cycles.device=='CPU' and S.cycles.samples==6
 oldsettings=json.loads(OLDREC.read_bytes())['settings'];assert settings==oldsettings;assert np.max(abs(np.asarray(settings['camera_matrix_world'])-np.asarray(plan['actual_camera_matrix_world'])))<3e-6 and abs(settings['camera_ortho_scale']-plan['actual_camera_ortho_m'])<2e-6
 png=out/'Provisional-Jac-Mature-Moving-Ray-Root-Directional-Bark-Litter-Close-Draft.png';rec=out/'fresh-jac-mature-moving-ray-root-directional-bark-litter-close-draft-receipt.json';assert not png.exists()and not rec.exists()
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.use_file_extension=True;S.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 assert png.is_file()and png.stat().st_size>100 and png.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n';S.camera=old;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(camdata);assert S.camera==old and [list(x)for x in old.matrix_world]==oldmat and float(old.data.ortho_scale)==oldortho;check()
 rec.write_text(json.dumps(dict(scope='Actual provisional Jac mature f451 V4 moving-ray root, four real collars, physical directional bark and litter habitat matched basal close diagnostic with distinct source-bounds camera, deliberately undenoised 6spp; exact old source geometry retained, actual local root proven; full lifecycle unchanged held. No native save or art acceptance.',actual_native_master_sha256=ms,actual_native_author_sha256=ars,actual_native_stock_sha256=ss,actual_source_geometry_sha256=N.HPS,actual_source_bark_sha256=N.MPS,actual_source_litter_sha256=N.LPS,actual_camera_plan_sha256=PLH,actual_source_world_verification=proof,actual_previous_rejected_draft_png_sha256=OLDPS,actual_previous_rejected_draft_receipt_sha256=OLDRS,settings=settings,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size),indent=2)+'\n')
if __name__=='__main__':
 out,ms,ars,ss,permit=sys.argv[sys.argv.index('--')+1:];main(Path(out).resolve(),ms,ars,ss,permit)
