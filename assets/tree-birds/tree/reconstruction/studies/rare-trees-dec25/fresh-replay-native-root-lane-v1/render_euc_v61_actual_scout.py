"""Actual native V44 root/bark optics only following static and selected date
stock. Old original source detail camera or exact published historical root
camera matrix. No geometry/light/weather change; no blend save, no art claim."""
import argparse,hashlib,json,math,struct,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
    assert p.is_file() and not p.is_symlink() and sha(p)==h
    return json.loads(p.read_bytes())
def main():
    a=argparse.ArgumentParser();a.add_argument('master',type=Path);a.add_argument('master_sha');a.add_argument('static',type=Path);a.add_argument('static_sha');a.add_argument('date',type=Path);a.add_argument('date_sha');a.add_argument('plan',type=Path);a.add_argument('plan_sha');a.add_argument('out',type=Path);a.add_argument('kind',choices=('matched-root','original-bark-detail','neutral-raking-central'));a.add_argument('frame',type=int);a.add_argument('--permit',required=True);q=a.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert q.permit=='ROOT_COORDINATED_EUC_V61_STOCK_BOUND_ACTUAL_SCOUT_ONLY' and sha(q.master)==q.master_sha and bpy.data.filepath==str(q.master.resolve()) and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    assert q.out.is_dir() and not q.out.is_symlink() and not(q.out/'actual.png').exists() and not(q.out/'receipt.json').exists()
    st=load(q.static,q.static_sha);date=load(q.date,q.date_sha);plan=load(q.plan,q.plan_sha)
    assert st['actual_native_master_sha256']==date['actual_native_master_sha256']==q.master_sha and st['actual_wood_source_topology_and_26_hooks_exact'] and len(st['actual_all_48_original_and_new_paper_shapes_material_faces_clocks_exact'])==48
    assert date['actual_frame']==q.frame and date['actual_all_22913_evaluated_bole_vertices_max_error_m']<.0005 and date['actual_64_outer_root_tip_max_above_terrain_m']<.006 and date['actual_source_inputs']==st['actual_source_inputs']
    assert st['actual_new_source_receipt_sha256']==date['actual_new_source_receipt_sha256'] and len(st['actual_additional_source_native_rows'])==14
    assert date['actual_visible_evaluated_new_sheet_max_error_m']<.0005
    assert date['original_native_age_years']>=27.49
    assert st['actual_secondary_source_receipt_sha256']==date['actual_secondary_source_receipt_sha256'] and len(st['actual_secondary_native_source_rows'])==35
    assert date['actual_secondary_native_evaluated_error_m']<.0005
    assert st['actual_broad_primary_source_receipt_sha256']==date['actual_broad_primary_source_receipt_sha256'] and len(st['actual_broad_primary_native_source_rows'])==12
    assert st['actual_root_flank_source_receipt_sha256']==date['actual_root_flank_source_receipt_sha256'] and len(st['actual_literal_six_bole_key_rows_sha256'])==6 and date['actual_broad_primary_native_evaluated_error_m']<.0005
    assert st['actual_geometric_cortex_source_receipt_sha256']==date['actual_geometric_cortex_source_receipt_sha256'] and st['actual_geometric_cortex_separation_sha256']==date['actual_geometric_cortex_separation_sha256'] and st['actual_cohort_material_source_receipt_sha256']==date['actual_cohort_material_source_receipt_sha256'] and st['actual_v50_palette_source_ramps_exact'] and st['actual_v61_source_literal_host_fields_exact'] and st['actual_v61_closed_source_shell_count']==45 and date['actual_v61_native_visible_clock_conflict_count']==0 and date['actual_v61_native_host_vertex_error_m']<.00004 and len(st['actual_literal_nine_geometric_cortex_day_keys_sha256'])==9 and len(date['actual_v49_day_relief_weights'])==9
    if q.kind!='matched-root':
        assert date['actual_date_visible_additional_weathered_sheet_count']>0 and date['actual_secondary_native_visible_count']>0 and date['actual_broad_primary_native_visible_count']>0
    if q.frame==423:assert date['actual_v61_native_visible_shell_count']>=8
    S=bpy.context.scene;S.frame_set(q.frame);bpy.context.view_layer.update()
    C=next(o for o in S.objects if o.name.startswith('Clock · plant age apart from local weather'));clock={k:float(C[k])for k in ('Years','Day','Wind')}
    assert abs(clock['Years']-date['original_native_age_years'])<1e-6 and abs(clock['Day']-date['original_native_local_day'])<1e-6
    if q.kind=='matched-root':
        assert q.frame==261
        snap=plan['exact_same_prior_camera_snapshot'];cam=bpy.data.cameras.new('Temporary exact historical matched-root camera');o=bpy.data.objects.new('Temporary exact historical matched-root camera',cam);S.collection.objects.link(o);cam.type=snap['type'];cam.sensor_fit=snap['sensor_fit'];cam.lens=snap['lens'];cam.ortho_scale=snap['ortho_scale'];cam.clip_start=snap['clip_start'];cam.clip_end=snap['clip_end'];cam.shift_x=snap['shift_x'];cam.shift_y=snap['shift_y'];o.matrix_world=Matrix(snap['matrix']);bpy.context.view_layer.update()
        settings=plan['settings'];shot=plan['shots']['matched-bark-root-f261'];width,height=shot['width'],shot['height'];S.view_settings.exposure=settings['scout_exposure_ev'];samples=settings['samples'];seed=settings['native_seed']
        assert max(abs(float(o.matrix_world[i][j])-snap['matrix'][i][j])for i in range(4)for j in range(4))<2e-5
    else:
        assert q.frame in (261,338,423,506,593,672,696)
        o=bpy.data.objects['Detail · trunk sheets and fine dry lips'];cam=o.data;assert cam.type=='ORTHO' and abs(cam.ortho_scale-2.84)<1e-5
        width,height=432,832;samples=8;seed=579
    neutral=None
    if q.kind=='neutral-raking-central':
        assert q.frame==423
        names=[]
        bark_prefixes=('Replayed physical rainbow cortex','Replayed dry old outer physical paper','Replayed pale fibrous real paper','Replayed oxidized thin torn edge','V43','V44 secondary older dry cortex','V45 primary')
        for m in bpy.data.materials:
            if not m.name.startswith(bark_prefixes) or not m.use_nodes:continue
            count=0
            for n in m.node_tree.nodes:
                if n.bl_idname!='ShaderNodeBsdfPrincipled':continue
                for link in list(n.inputs['Base Color'].links):m.node_tree.links.remove(link)
                n.inputs['Base Color'].default_value=(.32,.32,.32,1);count+=1
            if count:names.append(m.name)
        assert len(names)>=7,names
        oldlights=[x.name for x in S.objects if x.type=='LIGHT']
        for x in S.objects:
            if x.type=='LIGHT':x.hide_render=True
        W=S.world.copy();S.world=W;W.use_nodes=True
        background=next(n for n in W.node_tree.nodes if n.bl_idname=='ShaderNodeBackground')
        for link in list(background.inputs['Color'].links)+list(background.inputs['Strength'].links):W.node_tree.links.remove(link)
        background.inputs['Color'].default_value=(.2,.2,.2,1);background.inputs['Strength'].default_value=.14
        mat=o.matrix_world.copy();forward=mat.to_quaternion()@Vector((0,0,-1));right=mat.to_quaternion()@Vector((1,0,0));up=mat.to_quaternion()@Vector((0,1,0))
        d=Vector((forward.x,forward.y,0));v=Vector((mat.translation.x,mat.translation.y,0));assert d.length_squared>.01
        target=mat.translation+forward*(-v.dot(d)/d.length_squared)
        L=bpy.data.lights.new('Temporary raking diagnostic','AREA');L.energy=145.;L.shape='DISK';L.size=.22
        lamp=bpy.data.objects.new('Temporary raking diagnostic',L);S.collection.objects.link(lamp);lamp.location=target+right*1.6-forward*.35+up*.35;lamp.rotation_euler=(target-lamp.location).to_track_quat('-Z','Y').to_euler()
        cam.ortho_scale=.86;width,height=432,432;samples=5
        neutral=dict(neutral_principled_materials=names,disabled_scene_lights=oldlights,raking_lamp_location=list(lamp.location),raking_target=list(target),raking_energy=L.energy,raking_size=L.size,original_surface_normals_untouched=True,diagnostic_overrides_never_saved=True)
    S.camera=o;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=samples;S.cycles.seed=seed;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.render.resolution_x=width;S.render.resolution_y=height;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False;cam.dof.use_dof=False
    before={k:float(C[k])for k in clock};assert before==clock
    fr=q.out/'actual.png';S.render.filepath=str(fr);bpy.ops.render.render(write_still=True)
    assert sha(q.master)==q.master_sha and {k:float(C[k])for k in clock}==clock and fr.is_file()
    with fr.open('rb')as f:head=f.read(33)
    assert head[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',head[16:24])==(width,height) and head[24]==8 and head[25]==2
    p=dict(scope='Actual mature native source V49 lower-sample art diagnostic only; no full lifecycle or final artistic acceptance.',actual_native_master_sha256=q.master_sha,actual_static_stock_sha256=q.static_sha,actual_selected_date_stock_sha256=q.date_sha,actual_original_local_clock=clock,actual_frame=q.frame,actual_kind=q.kind,actual_visible_additional_weathered_sheet_count=date['actual_date_visible_additional_weathered_sheet_count'],actual_v61_native_visible_shell_count=date['actual_v61_native_visible_shell_count'],actual_v61_native_visible_clock_conflict_count=date['actual_v61_native_visible_clock_conflict_count'],actual_secondary_native_visible_count=date['actual_secondary_native_visible_count'],actual_broad_primary_native_visible_count=date['actual_broad_primary_native_visible_count'],actual_root_flank_source_receipt_sha256=date['actual_root_flank_source_receipt_sha256'],actual_neutral_raking_scene_only=neutral,actual_geometric_cortex_source_receipt_sha256=date['actual_geometric_cortex_source_receipt_sha256'],actual_v49_day_relief_weights=date['actual_v49_day_relief_weights'],actual_camera_matrix=[list(r)for r in o.matrix_world],actual_camera_name=o.name,actual_ortho_scale=float(cam.ortho_scale),actual_match_reference_plan_sha=q.plan_sha,actual_render_size=[width,height],actual_samples=samples,actual_renderer='Cycles CPU + OpenImageDenoise',actual_stock_version=bpy.app.version_string,actual_scout_exposure=float(S.view_settings.exposure),actual_image_bytes=fr.stat().st_size,actual_image_sha256=sha(fr))
    with(q.out/'receipt.json').open('x')as f:f.write(json.dumps(p,sort_keys=True,indent=2)+'\n')
    print(json.dumps(p,sort_keys=True),flush=True)
if __name__=='__main__':main()
