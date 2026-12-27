"""Actual native V43 root/bark optics only following static and selected date
stock. Old original source detail camera or exact published historical root
camera matrix. No geometry/light/weather change; no blend save, no art claim."""
import argparse,hashlib,json,math,struct,sys
from pathlib import Path
import bpy
from mathutils import Matrix
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
    assert p.is_file() and not p.is_symlink() and sha(p)==h
    return json.loads(p.read_bytes())
def main():
    a=argparse.ArgumentParser();a.add_argument('master',type=Path);a.add_argument('master_sha');a.add_argument('static',type=Path);a.add_argument('static_sha');a.add_argument('date',type=Path);a.add_argument('date_sha');a.add_argument('plan',type=Path);a.add_argument('plan_sha');a.add_argument('out',type=Path);a.add_argument('kind',choices=('matched-root','original-bark-detail'));a.add_argument('frame',type=int);a.add_argument('--permit',required=True);q=a.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert q.permit=='ROOT_COORDINATED_EUC_V43_STOCK_BOUND_ACTUAL_SCOUT_ONLY' and sha(q.master)==q.master_sha and bpy.data.filepath==str(q.master.resolve()) and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    assert q.out.is_dir() and not q.out.is_symlink() and not(q.out/'actual.png').exists() and not(q.out/'receipt.json').exists()
    st=load(q.static,q.static_sha);date=load(q.date,q.date_sha);plan=load(q.plan,q.plan_sha)
    assert st['actual_native_master_sha256']==date['actual_native_master_sha256']==q.master_sha and st['actual_wood_source_topology_and_26_hooks_exact'] and len(st['actual_all_48_original_and_new_paper_shapes_material_faces_clocks_exact'])==48
    assert date['actual_frame']==q.frame and date['actual_all_22913_evaluated_bole_vertices_max_error_m']<.0005 and date['actual_64_outer_root_tip_max_above_terrain_m']<.006 and date['actual_source_inputs']==st['actual_source_inputs']
    assert st['actual_new_source_receipt_sha256']==date['actual_new_source_receipt_sha256'] and len(st['actual_additional_source_native_rows'])==14
    assert date['actual_date_visible_additional_weathered_sheet_count']>0 and date['actual_visible_evaluated_new_sheet_max_error_m']<.0005
    assert date['original_native_age_years']>=27.49
    S=bpy.context.scene;S.frame_set(q.frame);bpy.context.view_layer.update()
    C=next(o for o in S.objects if o.name.startswith('Clock · plant age apart from local weather'));clock={k:float(C[k])for k in ('Years','Day','Wind')}
    assert abs(clock['Years']-date['original_native_age_years'])<1e-6 and abs(clock['Day']-date['original_native_local_day'])<1e-6
    if q.kind=='matched-root':
        assert q.frame==261
        snap=plan['exact_same_prior_camera_snapshot'];cam=bpy.data.cameras.new('Temporary exact historical matched-root camera');o=bpy.data.objects.new('Temporary exact historical matched-root camera',cam);S.collection.objects.link(o);cam.type=snap['type'];cam.sensor_fit=snap['sensor_fit'];cam.lens=snap['lens'];cam.ortho_scale=snap['ortho_scale'];cam.clip_start=snap['clip_start'];cam.clip_end=snap['clip_end'];cam.shift_x=snap['shift_x'];cam.shift_y=snap['shift_y'];o.matrix_world=Matrix(snap['matrix']);bpy.context.view_layer.update()
        settings=plan['settings'];shot=plan['shots']['matched-bark-root-f261'];width,height=shot['width'],shot['height'];S.view_settings.exposure=settings['scout_exposure_ev'];samples=settings['samples'];seed=settings['native_seed']
        assert max(abs(float(o.matrix_world[i][j])-snap['matrix'][i][j])for i in range(4)for j in range(4))<2e-5
    else:
        assert q.frame in (261,338,423,593,696)
        o=bpy.data.objects['Detail · trunk sheets and fine dry lips'];cam=o.data;assert cam.type=='ORTHO' and abs(cam.ortho_scale-2.84)<1e-5
        width,height=432,832;samples=8;seed=579
    S.camera=o;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=samples;S.cycles.seed=seed;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.render.resolution_x=width;S.render.resolution_y=height;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False;cam.dof.use_dof=False
    before={k:float(C[k])for k in clock};assert before==clock
    fr=q.out/'actual.png';S.render.filepath=str(fr);bpy.ops.render.render(write_still=True)
    assert sha(q.master)==q.master_sha and {k:float(C[k])for k in clock}==clock and fr.is_file()
    with fr.open('rb')as f:head=f.read(33)
    assert head[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',head[16:24])==(width,height) and head[24]==8 and head[25]==2
    p=dict(scope='Actual mature native source V43 lower-sample art diagnostic only; no full lifecycle or final artistic acceptance.',actual_native_master_sha256=q.master_sha,actual_static_stock_sha256=q.static_sha,actual_selected_date_stock_sha256=q.date_sha,actual_original_local_clock=clock,actual_frame=q.frame,actual_kind=q.kind,actual_visible_additional_weathered_sheet_count=date['actual_date_visible_additional_weathered_sheet_count'],actual_camera_matrix=[list(r)for r in o.matrix_world],actual_camera_name=o.name,actual_ortho_scale=float(cam.ortho_scale),actual_match_reference_plan_sha=q.plan_sha,actual_render_size=[width,height],actual_samples=samples,actual_renderer='Cycles CPU + OpenImageDenoise',actual_stock_version=bpy.app.version_string,actual_scout_exposure=float(S.view_settings.exposure),actual_image_bytes=fr.stat().st_size,actual_image_sha256=sha(fr))
    with(q.out/'receipt.json').open('x')as f:f.write(json.dumps(p,sort_keys=True,indent=2)+'\n')
    print(json.dumps(p,sort_keys=True),flush=True)
if __name__=='__main__':main()
