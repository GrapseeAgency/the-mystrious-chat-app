"""One actual D7 young whole-tree needle/cambium scout; local only; immutable source."""
import bpy,sys,json,hashlib,math,os,struct,time,importlib.util
from pathlib import Path
from mathutils import Matrix,Vector
sys.dont_write_bytecode=True
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
P,shot,slot=sys.argv[sys.argv.index('--')+1:];P=Path(P);slot=Path(slot);base=P.parent.parent
plan=json.loads(P.read_text());spec=plan['source'];settings=plan['settings'];target=plan['shots'][shot];kind=plan['kind'];rt=plan['official_runtime']
assert kind=='spruce'and shot=='young-physically-rooted-whole-f43'
master=Path(bpy.data.filepath);assert master.resolve()==(base/spec['native_path']).resolve() and master.stat().st_size==spec['native_bytes'] and sha(master)==spec['native_sha256']
assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False) and bpy.app.version_string==rt['version'] and bpy.app.build_hash.decode('ascii')==rt['build_hash'] and sha(bpy.app.binary_path)==rt['binary_sha256']
for p,h in plan['provenance'].items():assert sha(base/p)==h
for p,h in plan['code'].items():assert sha(P.parent/p)==h
def load(name,path):
    su=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(su);su.loader.exec_module(m);return m
F=load('framing',base/'eucalyptus-e2-structural-scout-portable-v2/structural_close_framing_portable.py')
S=bpy.context.scene;loaded_frame=S.frame_current;loaded_camera=S.camera;markers=[(m.name,m.frame,m.camera.name if m.camera else None)for m in S.timeline_markers];assert loaded_frame==43 and all(x[2]is None for x in markers)
assert S.render.engine=='CYCLES' and [S.frame_start,S.frame_end,S.render.fps]==settings['source_timeline'] and [S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage]==settings['source_raster'] and S.view_settings.view_transform==settings['source_view_transform'] and S.view_settings.look==settings['source_look'] and abs(S.view_settings.exposure-settings['source_exposure_ev'])<1e-6
prior=json.loads((base/spec['independent_reopen']).read_text())
def snapshot(cam):
    e=cam.evaluated_get(bpy.context.evaluated_depsgraph_get());d=e.data
    return dict(name=cam.name,matrix=[list(r)for r in e.matrix_world],type=d.type,ortho_scale=float(d.ortho_scale),lens=float(d.lens),sensor_fit=d.sensor_fit,shift_x=float(d.shift_x),shift_y=float(d.shift_y),clip_start=float(d.clip_start),clip_end=float(d.clip_end))
if kind=='spruce':
    assert prior['verified'] and prior['sha256']==spec['native_sha256']and prior['exact_bytes']==spec['native_bytes']
    assert S.camera.name=='Profile · same root in the whole portrait'
    manifest=base/spec['source_manifest'];assert sha(manifest)==spec['source_manifest_sha256'];closure=json.loads(manifest.read_text());assert len(closure['paths'])==15
    for q in closure['paths']:
        p=manifest.parent.parent/q['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==q['bytes']and sha(p)==q['sha256']
    G=load('spruce_d7_optical_gate',P.parent/'spruce_d7_optical_gate.py');expected=json.loads((base/spec['expected_geometry']).read_text());assert expected['source_manifest_sha256']=='1cd4c25d6c8cf7fdd99fdf70427718d3a7e206ff1e06cdcdce9defea65916e98'
    Y=load('spruce_d6_young_optics',base/'d6-young-structural-scout-v1/spruce_d6_young_optics.py');juvenile=json.loads((base/spec['juvenile_reopen']).read_text());assert juvenile['native_sha256']==spec['native_sha256'] and juvenile['native_bytes']==spec['native_bytes']
    frame=43;assert target['frame']==43;S.frame_set(frame);bpy.context.view_layer.update()
    rootproof=json.loads((base/spec['root_source_proof']).read_text());cont=json.loads((base/spec['continuity']).read_text());meta=json.loads((base/spec['metadata']).read_text())
    assert cont['D7_native_sha256']==spec['native_sha256']and cont['D6_all_original_nonroot_receipt_fields_exact']and cont['D6_entire_juvenile_receipt_exact_except_native_identity']and cont['D6_mature_root_tip_and_radius_receipts_exact']
    assert meta['native_sha256']==spec['native_sha256'] and meta['metadata_relative_already'] and not meta['derivative_required'] and meta['native_bytes_unchanged']
    rootapi=load('spruce_d7_root_native',base/'spruce-d7-root-continuity-v1/d7_root_native.py')
    auth=G.gate(bpy,expected,prior,rootproof,rootapi)
    def actual_root():
        _,C,rig,roots=rootapi.rootset(bpy,rootproof,True);dg=bpy.context.evaluated_depsgraph_get()
        q=rootapi.root_pose_one(bpy,rootproof,roots,rig,C,dg);oldroot=cont['actual_f43_root_grade']
        assert q['frame']==oldroot['frame']==43 and q['age_years']==oldroot['age_years'] and q['local_day']==oldroot['local_day']
        assert q['actual_root_burial_shape_value']==1. and q['actual_exposed_root_radius_m']<.10 and q['actual_camera_selection_with_old_grade_margin_radius_m']<.12 and q['actual_root_tip_highest_above_grade_m']<-.12
        for key in ('actual_exposed_root_radius_m','actual_root_radius_above_3mm_m','actual_root_tip_highest_above_grade_m','actual_root_shoulder_maximum_height_m','actual_camera_selection_with_old_grade_margin_radius_m'):
            assert abs(q[key]-oldroot[key])<1e-5,(key,q[key],oldroot[key])
        return q
    live_root=actual_root()
    cam,old,proof=Y.fit(bpy,F,expected,juvenile);temporary=True
    proof['actual_D7_real_root_grade_before_render']=live_root
    phase=G.phase_at_frame(bpy,frame,expected,prior)
    assert abs(phase['age_years']-2.8)<1e-5 and phase['actual_root_tip_highest_above_grade_m']<.006
    w=phase['bark_age_radius_witness'];assert w['mature_bark_fraction']<.05 and w['normal_bump_distance_m']<.00035
    proof.update(species='Colorado Blue Spruce D7',actual_source_frame=frame,geometry_authority=auth,actual_phase=phase,young_native_bark_not_mature_scale=True,original_D51_buried_root_art_hold_receipt_sha256=plan['provenance'][spec['d51_art_hold_reference']],actual_clean_juvenile_native_proof_sha256=plan['provenance'][spec['juvenile_reopen']],source_D6_manifest_sha256=spec['source_manifest_sha256'],D7_source_root_proof_sha256=plan['provenance'][spec['root_source_proof']],D7_native_continuity_sha256=plan['provenance'][spec['continuity']],D6_failed_binding_unchanged=True)
else:raise ValueError(kind)
def actual_camera():
    ec=bpy.context.evaluated_depsgraph_get().scene_eval.camera;assert ec is not None
    return getattr(ec,'original',None)or ec
before=snapshot(cam);assert actual_camera()==cam
assert S.camera==cam and S.frame_current==target['frame'];assert not temporary or (cam.animation_data is None and cam.data.animation_data is None)
S.view_settings.exposure=settings['scout_exposure_ev'];S.render.resolution_x=target['width'];S.render.resolution_y=target['height'];S.render.resolution_percentage=100
S.render.use_stamp=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False
S.cycles.device='CPU';S.cycles.samples=settings['samples'];S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.seed=settings['native_seed'];S.cycles.use_adaptive_sampling=False;S.cycles.use_animated_seed=False
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
assert S.cycles.denoiser=='OPENIMAGEDENOISE' and S.cycles.use_denoising;S.render.threads_mode='FIXED';S.render.threads=2;S.render.use_file_extension=True
name=f'{shot}-f{S.frame_current:04d}.png';out=slot/name;assert slot.is_dir()and not out.exists()and not(slot/'native-exposures.jsonl').exists()
frame=S.frame_current;t0=time.monotonic()
with (slot/'native-exposures.jsonl').open('x')as log:
    def write(x):log.write(json.dumps(x,separators=(',',':'))+'\n');log.flush();os.fsync(log.fileno())
    write(dict(kind='header',scope=kind,shot=shot,count=1,plan_sha256=sha(P),source_native_sha256=spec['native_sha256'],prior_reopen_sha256=plan['provenance'][spec['independent_reopen']],width=target['width'],height=target['height'],samples=settings['samples'],denoising='OPENIMAGEDENOISE CPU',geometry_authority=proof['geometry_authority'],source_geometry_material_clock_untouched=True))
    observed=[]
    def pre(scene):
        assert scene==S and scene.camera==cam and scene.frame_current==frame and actual_camera()==cam
        z=snapshot(cam);assert z==before;observed.append(z);write(dict(kind='render_camera_pre',actual_native_frame=frame,exact_expected_camera=True,camera_snapshot=z))
    bpy.app.handlers.render_pre.append(pre)
    try:
        print('ONE ACTUAL NATIVE STRUCTURAL SCOUT',kind,shot,frame,flush=True);S.render.filepath=str(out);assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
    finally:bpy.app.handlers.render_pre.remove(pre)
    assert observed==[before]
    bpy.context.view_layer.update();assert S.camera==cam and S.frame_current==frame and before==snapshot(cam)and actual_camera()==cam
    if kind=='spruce':
        after=G.phase_at_frame(bpy,frame,expected,prior);p0=proof['actual_phase']
        assert all(after[k]==p0[k]for k in ('frame','age_years','source_day','actual_live_linked_sprays','actual_modeled_attached_needles')) and abs(after['actual_root_tip_highest_above_grade_m']-p0['actual_root_tip_highest_above_grade_m'])<1e-6
        assert actual_root()==proof['actual_D7_real_root_grade_before_render']
        _,_,_,young_after=Y.direct(bpy,F,juvenile);assert all(young_after[k]==proof[k]for k in young_after)
        assert abs(after['bark_age_radius_witness']['actual_measured_bole_base_radius_m']-p0['bark_age_radius_witness']['actual_measured_bole_base_radius_m'])<1e-6
    data=out.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack_from('>II',data,16)==(target['width'],target['height'])
    proof.update(actual_pre_post_camera_equal=True,actual_native_camera=before,actual_native_frame=frame,source_file_unchanged=sha(master)==spec['native_sha256'],original_foliage_not_hidden=True,source_geometry_material_clock_untouched=True,actual_evaluated_render_camera_equal=True,actual_D7_real_root_grade_pre_post_equal=True)
    assert proof['source_file_unchanged']
    write(dict(kind='exposure',scope=kind,shot=shot,source_frame=frame,filename=name,raw_png_bytes=len(data),raw_png_sha256=hashlib.sha256(data).hexdigest(),native_proof=proof,actual_native_pose=True,synthetic_interpolation=False,added_static_filler=False,elapsed_seconds=round(time.monotonic()-t0,3)))
    if temporary:
        S.camera=old;d0=cam.data;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(d0)
    bpy.context.view_layer.update();assert S.camera==loaded_camera and S.frame_current==loaded_frame and markers==[(m.name,m.frame,m.camera.name if m.camera else None)for m in S.timeline_markers]
    assert sha(master)==spec['native_sha256'];write(dict(kind='footer',complete=True,source_unchanged=True,exposures=1))
