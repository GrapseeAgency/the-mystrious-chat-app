"""Actual reconstructed Silk source diagnostic: every original actor retained.
Matched prior/current physical candidate, same exact native full profile
camera at f534 (bloom) or literal original published f738 root macro.
No master saves, no artistic/final acceptance claim.
"""
from pathlib import Path
import hashlib,sys,json
import bpy
from mathutils import Matrix
import numpy as np
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(base,mode,view,P,SHA,stock,ST,out):
    assert mode=='candidate'and view in ('young','portrait','rootmacro')
    assert sha(P)==SHA and sha(stock)==ST and Path(bpy.data.filepath).resolve()==P
    A=P.with_suffix('.author.json');a=json.loads(A.read_bytes());r=json.loads(stock.read_bytes())
    assert a['sha256']==SHA and r['master_sha256']==SHA and r['species']=='silk'
    assert r['actual_cortical_material_native_stock_pass'] and r['actual_optical_acceptance_held']
    assert a['distinct_silk_cortical_material_author']['actual_no_geometry_changed']
    S=bpy.context.scene;D=bpy.data;assert not D.libraries and S.camera.name==a['full_profile_camera']
    f={'young':115,'portrait':534,'rootmacro':738}[view];S.frame_set(f);bpy.context.view_layer.update()
    orig={o.name:(o.data.as_pointer()if o.data else None,bool(o.hide_render),bool(o.hide_viewport))for o in S.objects}
    camera=S.camera;plan=None
    if view=='rootmacro':
        plan=base/'structural-realism/native-root-safe-trunk-cap-study/actual-root-crest-macro-plan-attempt1/silk-fixed-root-crest-macro-camera-plan.json'
        assert sha(plan)=='41d124ca8d379e390785a1af12c752af7b4e3ae5e4ed9cc26daedbdaeb6fb5f9'
        q=json.loads(plan.read_bytes());assert q['source_frame']==738;fc=q['fixed_camera']
        name='Temporary reconstructed Silk fixed root macro';assert name not in D.objects
        cd=D.cameras.new(name);cd.type='ORTHO';cd.ortho_scale=fc['ortho_scale_m'];cd.clip_start=fc['clip_start_m'];cd.clip_end=fc['clip_end_m'];cd.dof.use_dof=False
        camera=D.objects.new(name,cd);S.collection.objects.link(camera);camera.matrix_world=Matrix(fc['matrix_world']);S.camera=camera
        dimensions=[384,384]
    else:dimensions=[384,682]
    S.render.resolution_x,S.render.resolution_y=dimensions;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.
    bpy.context.view_layer.update()
    assert orig=={o.name:(o.data.as_pointer()if o.data else None,bool(o.hide_render),bool(o.hide_viewport))for o in S.objects if o.name in orig}
    assert len(S.objects)==len(orig)+int(view=='rootmacro')
    settings=dict(camera_name=camera.name,camera_matrix=[list(row)for row in camera.matrix_world],camera_type=camera.data.type,lens_mm=float(camera.data.lens),ortho_scale_m=float(camera.data.ortho_scale),clip_start=float(camera.data.clip_start),clip_end=float(camera.data.clip_end),sensor_width=float(camera.data.sensor_width),sensor_height=float(camera.data.sensor_height),frame=f,dimensions=dimensions,samples=12,seed=579,denoiser='OPENIMAGEDENOISE',original_scene_actor_count=len(orig),no_actor_omissions=True)
    if mode=='candidate':
        prior=out.parent/f'actual-silk-physical-diagnostic-candidate-{view}-v1/actual-native-optic-receipt.json'
        assert prior.is_file()
        pr=json.loads(prior.read_bytes());assert pr['settings']==settings and pr['actual_native_png_sha256']==sha(prior.parent/'actual-native-optic.png')
        parent=base/'structural-realism/actual-exact-coordinate-source-reconstruction-study/actual-silk-root-upper-diagnostic-native-v1/Persian-Silk-Rebuilt-Root-Upper-Diagnostic-v1.blend'
        assert pr['actual_native_source_sha256']==sha(parent)==a['distinct_silk_cortical_material_author']['actual_parent_master_sha256']
    else:prior=None
    S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=12;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
    if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
    S.render.use_motion_blur=False;S.render.film_transparent=False
    S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8'
    png=out/'actual-native-optic.png';rec=out/'actual-native-optic-receipt.json';assert not png.exists()and not rec.exists()
    S.render.filepath=str(png);S.render.use_file_extension=True;bpy.ops.render.render(write_still=True)
    assert png.is_file() and png.stat().st_size>0 and sha(P)==SHA and sha(stock)==ST
    rr=dict(scope='Actual native cortical material diagnostic still at exact same prior physical candidate camera, original actor scene; no source save, no production/full artistic acceptance.',species='silk',mode=mode,view=view,actual_native_source_sha256=SHA,actual_native_author_sha256=sha(A),actual_native_stock_receipt_sha256=ST,actual_native_png_sha256=sha(png),actual_native_png_bytes=png.stat().st_size,actual_prior_native_optic_receipt_sha256=sha(prior)if prior else None,actual_original_fixed_macro_plan_sha256=sha(plan)if plan else None,settings=settings,actual_no_native_source_saved=True)
    rec.write_text(json.dumps(rr,indent=2)+'\n');print(json.dumps(rr),flush=True)
if __name__=='__main__':
    mode,view,p,sha0,s,sha1,o,permit=sys.argv[sys.argv.index('--')+1:]
    assert permit=='ROOT_COORDINATED_SILK_MATCHED_CORTICAL_BARK_OPTIC_ONLY'
    main(Path(__file__).resolve().parents[2],mode,view,Path(p).resolve(),sha0,Path(s).resolve(),sha1,Path(o).resolve())
