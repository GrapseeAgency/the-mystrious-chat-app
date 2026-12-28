"""Single bounded f22 secondary close-up of actual fresh early Silk specimen.
Temporary diagnostic camera from source bounds; original camera unchanged.
Explicit undenoised Cycles CPU; no native save.
This is neither historical matched optic nor production visual acceptance.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent
O=D/'dec28-silk-early-specimen-native-v2'
MASTER=O/'Persian-Silk-Early-Source-Specimen-v2.blend'
AUTHOR=O/'early-source-specimen-author-receipt.json'
STOCK=O/'early-source-specimen-stock-receipt.json'
SOURCE=D/'dec28-silk-early-specimen-source-input-v1/early-specimen-native-source-input.npz'
MS='8cff7efb53c78408172491a8c7bc93e42962f9b417344a3b167095b78069cf90'
AS='7f9760ae3450b1ceaf8da916070b5af1b2c661a338517c509c429b976ffc75c8'
SS='4e308c7020a38346006be1d657ec5234ca0cff39eaee816c141dffe07879af6a'
NS='8ee623ef47b38602e76794d40366772aee10fb93acf4a77f8dbdfe8199ce64d4'
PERMIT='ROOT_COORDINATED_DEC28_SILK_EARLY_SPECIMEN_F22_CLOSE_UNDENOISED_DRAFT_ONLY'
PLAN=D/'DEC28-SILK-SEEDLING-OPTIC-AND-CLOSE-CAMERA-v1.json'
PS='b8aea900bf34e740a586ed714e7c7c7c77e44eb55f72356f62d9b8f2a0b08d38'
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check():
    assert Path(bpy.data.filepath).resolve()==MASTER and all(p.is_file()and not p.is_symlink()and sha(p)==h for p,h in((MASTER,MS),(AUTHOR,AS),(STOCK,SS),(SOURCE,NS)))
def world(o,dg):
    e=o.evaluated_get(dg);m=e.to_mesh()
    try:
        c=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',c);c=c.reshape(-1,3).astype('f8')
        A=np.asarray(e.matrix_world,dtype='f8');return c@A[:3,:3].T+A[:3,3]
    finally:e.to_mesh_clear()
def main(out,permit):
    assert permit==PERMIT and out==D/'dec28-silk-early-specimen-f22-close-undenoised-draft-v1' and out.is_dir()and not any(out.iterdir())
    assert bpy.app.version[:3]==(4,3,2);check()
    A=json.loads(AUTHOR.read_bytes());R=json.loads(STOCK.read_bytes())
    assert A['actual_fresh_native_author_pass']and R['actual_fresh_native_stock_pass']and A['actual_native_master_sha256']==MS==R['actual_native_master_sha256']and R['actual_native_author_receipt_sha256']==AS
    assert sha(PLAN)==PS;plan=json.loads(PLAN.read_bytes());assert plan['actual_optic_rejected'];cp=plan['secondary_camera_plan'];assert cp['frame']==22.
    row=next(x for x in R['actual_sampled_native_world_rows']if x['frame']==22.)
    S=bpy.context.scene;assert (S.frame_start,S.frame_end,S.render.fps)==(1,22,24)
    S.frame_set(22);bpy.context.view_layer.update();cam=S.camera
    assert cam.name=='01 | Portrait from seedling through standing seasons'and cam.data.type=='ORTHO'
    assert [list(x)for x in cam.matrix_world]==row['camera_matrix_world']and float(cam.data.ortho_scale)==row['camera_ortho_scale']
    original=cam;original_matrix=[list(x)for x in original.matrix_world];original_ortho=float(original.data.ortho_scale)
    data=bpy.data.cameras.new(cp['camera_name']);data.type='ORTHO';data.clip_start=.004;data.clip_end=450.;data.ortho_scale=cp['selected']['ortho_scale_m']
    cam=bpy.data.objects.new(cp['camera_name'],data);S.collection.objects.link(cam);cam.matrix_world=Matrix(cp['selected']['camera_matrix_world']);S.camera=cam;bpy.context.view_layer.update()
    assert np.max(np.abs(np.asarray(cam.matrix_world,dtype='f8')-np.asarray(cp['selected']['camera_matrix_world'],dtype='f8')))<2e-6 and abs(float(data.ortho_scale)-cp['selected']['ortho_scale_m'])<2e-7
    dg=bpy.context.evaluated_depsgraph_get()
    root=world(bpy.data.objects['000 • exact early rooted Silk host'],dg)
    organ=world(bpy.data.objects['Leaf 0000 • 000 axis actual station'],dg)
    with np.load(SOURCE,allow_pickle=False)as z:
        i=int(np.flatnonzero(z['sample_frames']==22.)[0]);re=float(np.max(np.abs(root-z['root_world_positions'][i])));pe=float(np.max(np.abs(organ-z['first_world_positions'][i])))
    assert re<5e-7 and pe<5e-7
    first=bpy.data.objects['Leaf 0000 • 000 axis actual station'];assert not first.hide_render and not first.hide_viewport and max(first.scale)>0
    settings=dict(frame=22,camera_name=cam.name,source_camera_plan_sha256=PS,original_camera_name=original.name,original_camera_matrix_world=original_matrix,original_camera_ortho_scale=original_ortho,camera_matrix_world=[list(x)for x in cam.matrix_world],camera_type=cam.data.type,camera_ortho_scale=float(cam.data.ortho_scale),clip_start=float(cam.data.clip_start),clip_end=float(cam.data.clip_end),dimensions=[384,682],engine='CYCLES',device='CPU',samples=6,seed=579,denoising=False,compositing=False,sequencer=False)
    S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
    S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=False
    S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
    for layer in S.view_layers:
        if hasattr(layer.cycles,'use_denoising'):layer.cycles.use_denoising=False
    S.use_nodes=False;S.render.use_compositing=False;S.render.use_sequencer=False
    S.render.use_motion_blur=False;S.render.film_transparent=False
    assert not S.cycles.use_denoising and S.cycles.device=='CPU' and S.cycles.samples==6
    png=out/'Persian-Silk-Early-f22-Close-Undenoised-Draft.png';rec=out/'early-f22-close-undenoised-draft-receipt.json'
    assert not png.exists()and not rec.exists()
    S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.use_file_extension=True;S.render.filepath=str(png)
    bpy.ops.render.render(write_still=True)
    assert png.is_file()and png.stat().st_size>100 and png.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n';S.camera=original;bpy.data.objects.remove(cam,do_unlink=True);bpy.context.view_layer.update();assert [list(x)for x in original.matrix_world]==original_matrix and float(original.data.ortho_scale)==original_ortho;check()
    rec.write_text(json.dumps(dict(scope='Actual newly authored f22 early Silk specimen distinct temporary diagnostic camera, physically derived from actual source plant bounds. Original source portrait retained. Deliberately undenoised 6spp Cycles CPU, no native save, not historical optic or final art.',actual_native_master_sha256=MS,actual_native_author_sha256=AS,actual_native_stock_sha256=SS,actual_numeric_source_sha256=NS,actual_root_source_world_error_m=re,actual_first_pinnate_source_world_error_m=pe,actual_root_height_above_initial_plane_m=float(root[:,2].max()+.012000000104308128),actual_first_pinnate_world_bounds_m=[organ.min(0).tolist(),organ.max(0).tolist()],settings=settings,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size),indent=2)+'\n')
if __name__=='__main__':
    out,permit=sys.argv[sys.argv.index('--')+1:];main(Path(out).resolve(),permit)
