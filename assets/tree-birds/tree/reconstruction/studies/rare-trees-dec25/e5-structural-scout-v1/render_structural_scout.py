"""One actual E5 matched f261 native scout; local only, existing source untouched."""
import bpy,sys,json,hashlib,math,os,struct,time,importlib.util
from pathlib import Path
from mathutils import Matrix,Vector
sys.dont_write_bytecode=True
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
P,shot,slot=sys.argv[sys.argv.index('--')+1:];P=Path(P);slot=Path(slot);base=P.parent.parent
plan=json.loads(P.read_text());spec=plan['source'];settings=plan['settings'];target=plan['shots'][shot];kind=plan['kind'];rt=plan['official_runtime']
assert kind=='eucalyptus'and shot=='matched-bark-root-f261'
master=Path(bpy.data.filepath);assert master.resolve()==(base/spec['native_path']).resolve() and master.stat().st_size==spec['native_bytes'] and sha(master)==spec['native_sha256']
assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False) and bpy.app.version_string==rt['version'] and bpy.app.build_hash.decode('ascii')==rt['build_hash'] and sha(bpy.app.binary_path)==rt['binary_sha256']
for p,h in plan['provenance'].items():assert sha(base/p)==h
for p,h in plan['code'].items():assert sha(P.parent/p)==h
def load(name,path):
    su=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(su);su.loader.exec_module(m);return m
F=load('framing',base/'eucalyptus-e2-structural-scout-portable-v2/structural_close_framing_portable.py')
S=bpy.context.scene;assert S.render.engine=='CYCLES' and [S.frame_start,S.frame_end,S.render.fps]==settings['source_timeline'] and [S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage]==settings['source_raster'] and S.view_settings.view_transform==settings['source_view_transform'] and S.view_settings.look==settings['source_look'] and abs(S.view_settings.exposure-settings['source_exposure_ev'])<1e-6
prior=json.loads((base/spec['independent_reopen']).read_text())
def snapshot(cam):
    e=cam.evaluated_get(bpy.context.evaluated_depsgraph_get());d=e.data
    return dict(name=cam.name,matrix=[list(r)for r in e.matrix_world],type=d.type,ortho_scale=float(d.ortho_scale),lens=float(d.lens),sensor_fit=d.sensor_fit,shift_x=float(d.shift_x),shift_y=float(d.shift_y),clip_start=float(d.clip_start),clip_end=float(d.clip_end))
if kind=='eucalyptus':
    assert prior['verified'] and prior['sha256']==spec['native_sha256']and prior['exact_bytes']==spec['native_bytes']
    assert S.camera.name=='Profile · same root in the whole portrait'
    manifest=base/spec['source_manifest'];assert sha(manifest)==spec['source_manifest_sha256'];closure=json.loads(manifest.read_text());assert len(closure['paths'])==16
    for q in closure['paths']:
        p=manifest.parent.parent/q['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==q['bytes']and sha(p)==q['sha256']
    G=load('e5_optical_gate',P.parent/'e5_optical_gate.py');expected=json.loads((base/spec['expected_geometry']).read_text());assert expected['source_manifest_sha256']==spec['source_manifest_sha256'] and expected['source_cache_sha256']==spec['source_cache_sha256']
    assert shot=='matched-bark-root-f261';frame=261;S.frame_set(frame);bpy.context.view_layer.update()
    auth=G.gate(bpy,expected,prior);phase=G.phase_at_frame(bpy,frame,expected);assert abs(phase['age_years']-27.5)<1e-5 and abs(phase['local_day']-103.96784210205078)<1e-5 and all(i in phase['actual_visible_peel_ids']for i in (3,4))
    receipt=base/spec['e2_reference_receipt'];rows=[json.loads(x)for x in receipt.read_text().splitlines()];assert len(rows)==3 and rows[1]['source_frame']==261 and rows[2]['complete']
    ref=rows[1]['native_camera_proof'];assert ref['actual_post_camera_equal'] and ref['width']==432 and ref['height']==832
    cam,old=F.camera_exact(bpy,ref['camera_matrix'],ref['ortho_scale_m']);temporary=True
    # True uneven grade at each camera ray start: retain the old matched matrix, no reframing.
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];matrix=cam.matrix_world;right=matrix.to_3x3().col[0];up=matrix.to_3x3().col[1];eye=matrix.translation
    low=[eye+right*x*ref['ortho_scale_m']*432/832/2-up*ref['ortho_scale_m']/2 for x in (-1.,0.,1.)]
    clearance=min(q.z-F.ground_z(ground,q.x,q.y)for q in low);assert clearance>.02
    proof=dict(species='Rainbow Eucalyptus E5',actual_source_frame=frame,geometry_authority=auth,actual_phase=phase,e2_exact_prior_camera_receipt_sha256=sha(receipt),matched_camera_matrix=ref['camera_matrix'],matched_ortho_scale_m=ref['ortho_scale_m'],actual_lowest_orthographic_ray_clearance_m=clearance,root_ends_may_extend_beyond_matched_older_view=True,e4_exact_art_hold_reference_sha256=plan['provenance'][spec['e4_art_hold_reference']])
else:raise ValueError(kind)
before=snapshot(cam);assert S.camera==cam and S.frame_current==target['frame'];assert not temporary or (cam.animation_data is None and cam.data.animation_data is None)
if kind=='eucalyptus':
    delta=max(abs(x-y)for a,b in zip(before['matrix'],proof['matched_camera_matrix'])for x,y in zip(a,b));assert delta<2e-6 and abs(before['ortho_scale']-proof['matched_ortho_scale_m'])<1e-5
    proof['matched_prior_camera_matrix_max_abs_delta']=delta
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
        assert scene==S and scene.camera==cam and scene.frame_current==frame
        z=snapshot(cam);assert z==before
        observed.append(z);write(dict(kind='render_camera_pre',actual_native_frame=frame,exact_expected_camera=True,camera_snapshot=z))
    bpy.app.handlers.render_pre.append(pre)
    try:
        print('ONE ACTUAL NATIVE STRUCTURAL SCOUT',kind,shot,frame,flush=True);S.render.filepath=str(out);assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
    finally:bpy.app.handlers.render_pre.remove(pre)
    assert observed==[before]
    bpy.context.view_layer.update();assert S.camera==cam and S.frame_current==frame and before==snapshot(cam)
    if kind=='eucalyptus':
        after=G.phase_at_frame(bpy,frame,expected);assert all(after[k]==proof['actual_phase'][k]for k in ('source_frame','age_years','local_day','actual_visible_peel_ids')) and all(abs(after[k]-proof['actual_phase'][k])<1e-6 for k in ('actual_root_tip_highest_above_true_grade_m','actual_outer_integrated_root_tip_above_grade_m','actual_raised_integrated_bole_shoulder_m','actual_root_extension_shape_value'))
    data=out.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack_from('>II',data,16)==(target['width'],target['height'])
    proof.update(actual_pre_post_camera_equal=True,actual_native_camera=before,actual_native_frame=frame,source_file_unchanged=sha(master)==spec['native_sha256'],original_foliage_not_hidden=True,source_geometry_material_clock_untouched=True)
    assert proof['source_file_unchanged']
    write(dict(kind='exposure',scope=kind,shot=shot,source_frame=frame,filename=name,raw_png_bytes=len(data),raw_png_sha256=hashlib.sha256(data).hexdigest(),native_proof=proof,actual_native_pose=True,synthetic_interpolation=False,added_static_filler=False,elapsed_seconds=round(time.monotonic()-t0,3)))
    if temporary:
        S.camera=old;d0=cam.data;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(d0)
    assert sha(master)==spec['native_sha256'];write(dict(kind='footer',complete=True,source_unchanged=True,exposures=1))
