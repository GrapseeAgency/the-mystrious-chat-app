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
O=D/'dec28-silk-joint-static-f22-native-v1'
MASTER=O/'Persian-Silk-Joint-Static-f22-v1.blend'
AUTHOR=O/'early-source-specimen-author-receipt.json'
STOCK=O/'early-source-specimen-stock-receipt.json'
SOURCE=D/'dec28-silk-joint-static-f22-native-input-v1/joint-static-f22-native-source-input.npz'
MS=AS=SS=None
NS='5d41fffca08acdc118761f4ae747320341ce267917cb9bef465219e48452242f'
PERMIT='ROOT_COORDINATED_DEC28_SILK_JOINT_STATIC_F22_CLOSE_UNDENOISED_DRAFT_ONLY'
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
def main(out,ms,ass,ss,permit):
    global MS,AS,SS
    assert all(len(x)==64 and all(c in '0123456789abcdef'for c in x)for x in (ms,ass,ss));MS,AS,SS=ms,ass,ss
    assert permit==PERMIT and out==D/'dec28-silk-joint-static-f22-close-undenoised-draft-v1' and out.is_dir()and not any(out.iterdir())
    assert bpy.app.version[:3]==(4,3,2);check()
    A=json.loads(AUTHOR.read_bytes());R=json.loads(STOCK.read_bytes())
    assert A['actual_fresh_native_author_pass']and R['actual_fresh_native_stock_pass']and A['actual_native_master_sha256']==MS==R['actual_native_master_sha256']and R['actual_native_author_receipt_sha256']==AS and A['source_receipt_sha256']==R['source_receipt_sha256']=='c8d67829a797c86174ce01bd9222e8e9678776fcb7e8d024d6a0b8dcb68e23b0' and A['source_archive_sha256']==NS
    assert sha(PLAN)==PS;plan=json.loads(PLAN.read_bytes());assert plan['actual_optic_rejected'];cp=plan['secondary_camera_plan'];assert cp['frame']==22.
    row=next(x for x in R['actual_sampled_native_world_rows']if x['frame']==22.)
    S=bpy.context.scene;assert (S.frame_start,S.frame_end,S.render.fps)==(22,22,24)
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
        second=bpy.data.objects['Leaf 0001 • 000 axis actual station'];assert not second.hide_render and not second.hide_viewport and max(second.scale)>0
        organ2=world(second,dg);se=float(np.max(np.abs(organ2-z['second_world_positions'][i])))
        further=[]
        for j,key in ((2,'third'),(3,'fourth')):
            obj=bpy.data.objects[f'Leaf {j:04d} • 000 axis actual station'];assert not obj.hide_render and not obj.hide_viewport and max(obj.scale)>0
            v=world(obj,dg);err=float(np.max(np.abs(v-z[key+'_world_positions'][i])));assert err<3e-6
            further.append(dict(actor=obj.name,actual_source_world_error_m=err,actual_world_bounds_m=[v.min(0).tolist(),v.max(0).tolist()]))
        material=bpy.data.objects['000 • exact early rooted Silk host'].data.materials[0];assert material.name=='Early living Albizia cortex • exact source field'
        attr=bpy.data.objects['000 • exact early rooted Silk host'].data.attributes[f'Living source mask {i:02d}'];mm=np.empty(len(root),dtype='f4');attr.data.foreach_get('value',mm);assert np.array_equal(mm,z['living_cortex_weights'][i])
    assert re<5e-7 and pe<5e-7 and se<3e-6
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
    rec.write_text(json.dumps(dict(scope='Actual joint static f22 true belowgrade root and four juvenile Silk leaves, same prior exact temporary diagnostic camera, physically derived from actual source plant bounds. Original source portrait retained. Deliberately undenoised 6spp Cycles CPU, no native save, not historical optic or final art.',actual_native_master_sha256=MS,actual_native_author_sha256=AS,actual_native_stock_sha256=SS,actual_numeric_source_sha256=NS,actual_root_source_world_error_m=re,actual_first_pinnate_source_world_error_m=pe,actual_second_one_pair_source_world_error_m=se,actual_third_and_fourth_source_world_witness=further,actual_second_one_pair_world_bounds_m=[organ2.min(0).tolist(),organ2.max(0).tolist()],actual_f22_green_source_mask_sha256=hashlib.sha256(mm.tobytes()).hexdigest(),actual_root_height_above_initial_plane_m=float(root[:,2].max()+.012000000104308128),actual_first_pinnate_world_bounds_m=[organ.min(0).tolist(),organ.max(0).tolist()],settings=settings,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size),indent=2)+'\n')
if __name__=='__main__':
    out,ms,ass,ss,permit=sys.argv[sys.argv.index('--')+1:];main(Path(out).resolve(),ms,ass,ss,permit)
