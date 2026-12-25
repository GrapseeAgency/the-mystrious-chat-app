"""One actual D8 young whole-tree needle/cambium scout; local only; immutable source."""
import bpy,sys,json,hashlib,math,os,struct,time,importlib.util
from pathlib import Path
from mathutils import Matrix,Vector
sys.dont_write_bytecode=True
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
P,shot,slot=sys.argv[sys.argv.index('--')+1:];P=Path(P);slot=Path(slot);base=P.parent.parent
plan=json.loads(P.read_text());spec=plan['source'];settings=plan['settings'];target=plan['shots'][shot];kind=plan['kind'];rt=plan['official_runtime']
assert kind=='spruce'and shot=='young-anatomy-matched-d8-f43'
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
    assert prior['verified']and prior['sha256']==spec['native_sha256']and prior['exact_bytes']==spec['native_bytes'] and prior['actual_old_D7_base_nonjuvenile_fields_exact']
    assert S.camera.name=='Profile · same root in the whole portrait'
    manifest=base/spec['source_manifest'];assert sha(manifest)==spec['source_manifest_sha256'];closure=json.loads(manifest.read_text());assert len(closure['paths'])==15
    for q in closure['paths']:
        p=manifest.parent.parent/q['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==q['bytes']and sha(p)==q['sha256']
    G=load('spruce_d8_optical_gate',P.parent/'spruce_d8_optical_gate.py')
    juvenile=json.loads((base/spec['juvenile_reopen']).read_text());cont=json.loads((base/spec['continuity']).read_text())
    assert juvenile['native_sha256']==cont['native_sha256']==spec['native_sha256']and juvenile['native_bytes']==spec['native_bytes']and cont['actual_same_D7_nonjuvenile_base_except_documented_source_identity'] and cont['source_old_axes']==3110 and cont['source_old_linked_sprays']==5488 and cont['source_original_direct_needle_sites']==744 and cont['new_genuine_direct_needle_sites']==1635
    frame=43;assert target['frame']==43;S.frame_set(frame);bpy.context.view_layer.update()
    V,pure,author,records,expected,model,auth=G.load_authority(bpy,base,prior,juvenile,base/spec['author_receipt'],(base/spec['pure_proof']).parent)
    old_timing=V.timing_ledger(bpy);assert old_timing==author['actual_preserved_timing_parent_camera_sha256']
    root=json.loads((base/spec['root_source_proof']).read_bytes())
    physical=G.physical(bpy,V,author,records,expected,model,root,prior)
    cam,old,proof=G.matched_view(bpy,F,expected,juvenile,base/spec['d7_actual_reference']);temporary=True
    proof.update(species='Colorado Blue Spruce D8',actual_source_frame=frame,geometry_authority=auth,actual_phase=physical,actual_D8_native_base_sha256=plan['provenance'][spec['independent_reopen']],actual_D8_native_juvenile_sha256=plan['provenance'][spec['juvenile_reopen']],actual_D8_native_continuity_sha256=plan['provenance'][spec['continuity']],source_D8_pure_sha256=plan['provenance'][spec['pure_proof']])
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
        after=G.physical(bpy,V,author,records,expected,model,root,prior);assert after==proof['actual_phase']
        _,_,_,young_after=G.direct(bpy,F,juvenile);assert all(young_after[k]==proof[k]for k in young_after)
    data=out.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack_from('>II',data,16)==(target['width'],target['height'])
    proof.update(actual_pre_post_camera_equal=True,actual_native_camera=before,actual_native_frame=frame,source_file_unchanged=sha(master)==spec['native_sha256'],original_foliage_not_hidden=True,source_geometry_material_clock_untouched=True,actual_evaluated_render_camera_equal=True,actual_D8_real_root_cambial_and_needle_pre_post_equal=True)
    assert proof['source_file_unchanged']
    write(dict(kind='exposure',scope=kind,shot=shot,source_frame=frame,filename=name,raw_png_bytes=len(data),raw_png_sha256=hashlib.sha256(data).hexdigest(),native_proof=proof,actual_native_pose=True,synthetic_interpolation=False,added_static_filler=False,elapsed_seconds=round(time.monotonic()-t0,3)))
    if temporary:
        S.camera=old;d0=cam.data;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(d0)
    bpy.context.view_layer.update();assert S.camera==loaded_camera and S.frame_current==loaded_frame and markers==[(m.name,m.frame,m.camera.name if m.camera else None)for m in S.timeline_markers]
    assert sha(master)==spec['native_sha256'] and V.timing_ledger(bpy)==old_timing;write(dict(kind='footer',complete=True,source_unchanged=True,exposures=1))
