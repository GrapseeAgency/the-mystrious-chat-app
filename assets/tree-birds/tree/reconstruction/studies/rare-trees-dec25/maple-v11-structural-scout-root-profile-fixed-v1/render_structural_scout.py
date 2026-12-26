"""One actual Maple V11 f366 matched native root/fork optical scout. No source save or new geometry."""
import bpy,sys,json,hashlib,math,os,struct,time,importlib.util
from pathlib import Path
from mathutils import Matrix,Vector
sys.dont_write_bytecode=True
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
P,shot,slot=sys.argv[sys.argv.index('--')+1:];P=Path(P);slot=Path(slot);base=P.parent.parent
plan=json.loads(P.read_text());spec=plan['source'];settings=plan['settings'];target=plan['shots'][shot];kind=plan['kind'];rt=plan['official_runtime']
assert kind=="maple" and shot=="root-adult-matched-v11-root-profile-fixed"
master=Path(bpy.data.filepath);assert master.resolve()==(base/spec['native_path']).resolve() and master.stat().st_size==spec['native_bytes'] and sha(master)==spec['native_sha256']
assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False) and bpy.app.version_string==rt['version'] and bpy.app.build_hash.decode('ascii')==rt['build_hash'] and sha(bpy.app.binary_path)==rt['binary_sha256']
for p,h in plan['provenance'].items():assert sha(base/p)==h
for p,h in plan['code'].items():assert sha(P.parent/p)==h
def load(name,path):
    su=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(su);su.loader.exec_module(m);return m
F=load('framing',base/'eucalyptus-e2-structural-scout-portable-v2/structural_close_framing_portable.py')
S=bpy.context.scene;loaded_source_frame=S.frame_current;loaded_source_camera=S.camera
assert S.render.engine=='CYCLES' and [S.frame_start,S.frame_end,S.render.fps]==settings['source_timeline'] and [S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage]==settings['source_raster'] and S.view_settings.view_transform==settings['source_view_transform'] and S.view_settings.look==settings['source_look'] and abs(S.view_settings.exposure-settings['source_exposure_ev'])<1e-6
prior=json.loads((base/spec['independent_reopen']).read_text())
def snapshot(cam):
    e=cam.evaluated_get(bpy.context.evaluated_depsgraph_get());d=e.data
    return dict(name=cam.name,matrix=[list(r)for r in e.matrix_world],type=d.type,ortho_scale=float(d.ortho_scale),lens=float(d.lens),sensor_fit=d.sensor_fit,shift_x=float(d.shift_x),shift_y=float(d.shift_y),clip_start=float(d.clip_start),clip_end=float(d.clip_end))
assert kind=='maple'and shot=='root-adult-matched-v11-root-profile-fixed'and S.frame_current==484
V=load('maple_v11_author',base/'japanese-maple-structural-v11/maple_v11_author.py')
G=load('maple_v11_optical_gate',P.parent/'maple_v11_optical_gate.py')
s,q,o,gg,embedded,actual,exact=G.gate(bpy,V,base,prior);A=s['api']
frame=366;assert target['frame']==frame;temporary=True
cam,old,proof=G.view(bpy,F,V,s,q,o,base/spec['v10_actual_reference'],prior)
auth=dict(actual_axes=1040,actual_leaf_mounts=3306,actual_native_skin_topology_sha256=actual['actual_new_topology_sha256'],actual_native_skin_pose_sha256=actual['actual_new_pose_sha256'],actual_native_skin_field_sha256=actual['actual_new_wood_field_hashes'],actual_unchanged_60_appended_pose_sha256=actual['actual_unchanged_60_appended_sha256'],actual_old_V10_mesh_and_grass_hidden_and_exact=exact['old_hidden'],actual_visible_skin_vertices=len(o.data.vertices),actual_visible_skin_faces=len(o.data.polygons),actual_real_original_257_cambial_welds_preserved=q['actual_source_257_welds_and_all_original_parent_and_child_seats_unchanged'],actual_new_grass_shape_sha256=actual['actual_new_grass_shape_sha256'])
proof.update(species='Japanese Maple V11',actual_source_frame=frame,geometry_authority=auth)
assert S.frame_current==frame
# Exactly the failing source's five camera markers are the render-time override.
# Scope-local in-memory marker pointer suspension; preserve all marker IDs/frames/names.
assert loaded_source_frame==484 and loaded_source_camera.name=='FINAL · whole mature garden / 3D portrait'
assert temporary and frame==366 and shot=='root-adult-matched-v11-root-profile-fixed'
stored=[(m,m.name,m.frame,m.camera)for m in S.timeline_markers]
def marker_snapshot():
    return [[m.name,m.frame,m.camera.name if m.camera else None]for m in S.timeline_markers]
assert marker_snapshot()==plan['exact_saved_marker_map']
bound=[q for q in stored if q[3]is not None];assert len(stored)==13 and len(bound)==5
bounds=proof['selected_geometry_normalized_bounds'];assert bounds[1]-bounds[0]>=.26 and bounds[3]-bounds[2]>=.25,bounds
for m,n,f,c in bound:m.camera=None
assert all(m.camera is None for m in S.timeline_markers) and [(m.name,m.frame)for m in S.timeline_markers]==[(n,f)for m,n,f,c in stored]
S.frame_set(frame);S.camera=cam;bpy.context.view_layer.update()
before=snapshot(cam);assert S.camera==cam and S.frame_current==target['frame'] and cam.animation_data is None and cam.data.animation_data is None
def actual_scene_camera():
    ec=bpy.context.evaluated_depsgraph_get().scene_eval.camera
    assert ec is not None
    src=getattr(ec,'original',None) or ec
    return src
assert actual_scene_camera()==cam
S.view_settings.exposure=settings['scout_exposure_ev'];S.render.resolution_x=target['width'];S.render.resolution_y=target['height'];S.render.resolution_percentage=100
S.render.use_stamp=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False
S.cycles.device='CPU';S.cycles.samples=settings['samples'];S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.seed=settings['native_seed'];S.cycles.use_adaptive_sampling=False;S.cycles.use_animated_seed=False
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
assert S.cycles.denoiser=='OPENIMAGEDENOISE' and S.cycles.use_denoising;S.render.threads_mode='FIXED';S.render.threads=2;S.render.use_file_extension=True
name=f'{shot}-f{S.frame_current:04d}.png';out=slot/name;assert slot.is_dir()and not out.exists()and not(slot/'native-exposures.jsonl').exists()
frame=S.frame_current;t0=time.monotonic();pre_events=[]
with (slot/'native-exposures.jsonl').open('x')as log:
    def write(x):log.write(json.dumps(x,separators=(',',':'))+'\n');log.flush();os.fsync(log.fileno())
    write(dict(kind='header',scope=kind,shot=shot,count=1,plan_sha256=sha(P),source_native_sha256=spec['native_sha256'],prior_reopen_sha256=plan['provenance'][spec['independent_reopen']],width=target['width'],height=target['height'],samples=settings['samples'],denoising='OPENIMAGEDENOISE CPU',geometry_authority=proof['geometry_authority'],source_geometry_material_clock_untouched=True,actual_pre_camera=before,actual_root_normalized_bounds=bounds,source_marker_bindings_suspended_count=len(bound),source_marker_frames_and_names_unchanged=True))
    def actual_render_pre(scene,*unused):
        snap=snapshot(cam);ec=actual_scene_camera();ok=(scene==S and scene.camera==cam and scene.frame_current==frame and ec==cam and snap==before)
        event=dict(kind='render_camera_pre',actual_camera=scene.camera.name if scene.camera else None,actual_evaluated_camera=ec.name,source_frame=scene.frame_current,camera_snapshot=snap,exact_expected_camera=ok)
        pre_events.append(event);write(event)
        assert ok,'Render-time scene or evaluated camera did not match the exact close optic.'
    rendered=False
    bpy.app.handlers.render_pre.append(actual_render_pre)
    try:
        print('ONE ACTUAL NATIVE MAPLE V11 MATCHED MARKER-ISOLATED SCOUT',shot,frame,flush=True)
        S.render.filepath=str(out);assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
        bpy.context.view_layer.update()
        # The original strict camera equality is unchanged; add actual render-start
        # event and evaluated scene camera identity, not a tolerance or blind reframe.
        assert S.camera==cam and S.frame_current==frame and before==snapshot(cam)
        assert actual_scene_camera()==cam and len(pre_events)==1 and pre_events[0]['exact_expected_camera'] and pre_events[0]['camera_snapshot']==before
        data=out.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack_from('>II',data,16)==(target['width'],target['height']);rendered=True
    finally:
        if actual_render_pre in bpy.app.handlers.render_pre:bpy.app.handlers.render_pre.remove(actual_render_pre)
        for m,n,f,c in stored:
            assert m.name==n and m.frame==f
            m.camera=c
        S.frame_set(loaded_source_frame);S.camera=loaded_source_camera
        dat=cam.data;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(dat)
        bpy.context.view_layer.update()
        restored=marker_snapshot()==plan['exact_saved_marker_map'] and S.camera==loaded_source_camera and S.frame_current==loaded_source_frame and A['camera_digest'](S)==embedded['actual_exact_original_camera_sha256']
        original_wood_and_leaf=G.V11Fields(V,bpy,s,q,o,gg)==exact
        assert restored and original_wood_and_leaf and sha(master)==spec['native_sha256']
    assert rendered and restored
    proof.update(actual_pre_post_camera_equal=True,actual_native_camera=before,actual_native_frame=frame,source_file_unchanged=sha(master)==spec['native_sha256'],original_foliage_not_hidden=True,source_geometry_material_clock_untouched=True,actual_render_handler_camera_equal=True,actual_evaluated_render_camera_equal=True,source_marker_bindings_restored=True,source_camera_digest_restored=embedded['actual_exact_original_camera_sha256'],source_loaded_frame_restored=loaded_source_frame,source_marker_names_frames_unchanged=True)
    assert proof['source_file_unchanged']
    write(dict(kind='exposure',scope=kind,shot=shot,source_frame=frame,filename=name,raw_png_bytes=len(data),raw_png_sha256=hashlib.sha256(data).hexdigest(),native_proof=proof,actual_native_pose=True,synthetic_interpolation=False,added_static_filler=False,elapsed_seconds=round(time.monotonic()-t0,3)))
    write(dict(kind='footer',complete=True,source_unchanged=True,exposures=1))
