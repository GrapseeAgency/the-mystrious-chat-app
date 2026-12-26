"""Actual read-only E6.1 f261 same-lens bark/root image *only after* full
stock native acceptance; actual source arrays and geometry checked, not
an unverified render. No altered source, no prior PNG copied or filler.
Root-only approved OIDN scope, exact original native resource limits.
"""
import bpy,sys,json,hashlib,math,os,struct,time,importlib.util
from pathlib import Path
from mathutils import Matrix,Vector
sys.dont_write_bytecode=True
P,shot,slot=sys.argv[sys.argv.index('--')+1:];P=Path(P);slot=Path(slot);base=P.parent.parent
sys.path.insert(0,str(base/'eucalyptus-e61-scar-continuity-v1'));import e61_scar_continuity as E61
C=E61.C
D='62af37814ede928acc8842643393a4dd380d3d18b8f184b8883071fd015fc262';AUTHOR='0a992caee31afb64c323bd67cbc9228dbef39e358e5b170e29d47b7c6eedc443'
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
plan=json.loads(P.read_text());spec=plan['source'];settings=plan['settings'];target=plan['shots'][shot];kind=plan['kind'];rt=plan['official_runtime'];assert kind=='eucalyptus'and shot=='matched-bark-root-f261'
master=Path(bpy.data.filepath);assert master.resolve()==(base/spec['native_path']).resolve() and master.stat().st_size==spec['native_bytes']==23860227 and sha(master)==spec['native_sha256']==D
assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False) and bpy.app.version_string==rt['version']and bpy.app.build_hash.decode('ascii')==rt['build_hash']and sha(bpy.app.binary_path)==rt['binary_sha256']
for p,h in plan['provenance'].items():assert sha(base/p)==h
for p,h in plan['code'].items():assert sha(P.parent/p)==h
def load(name,path):
    su=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(su);su.loader.exec_module(m);return m
F=load('same_framing',base/'eucalyptus-e2-structural-scout-portable-v2/structural_close_framing_portable.py')
def read(rel):return json.loads((base/rel).read_bytes())
S=bpy.context.scene;assert S.render.engine=='CYCLES'and [S.frame_start,S.frame_end,S.render.fps]==settings['source_timeline']and [S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage]==settings['source_raster']and S.view_settings.view_transform==settings['source_view_transform']and S.view_settings.look==settings['source_look']and abs(S.view_settings.exposure-settings['source_exposure_ev'])<1e-6
assert S.frame_current==43 and S.camera.name=='Profile · same root in the whole portrait'and len(S.objects)==6416
A=read(spec['author']);assert A['native_sha256']==D and A['native_bytes']==23860227 and sha(base/spec['author'])==AUTHOR;embedded=json.loads(bpy.data.texts[E61.TEXT].as_string());assert all(A[k]==v for k,v in embedded.items())
restore=read(spec['independent_reopen']);assert restore['complete']and restore['mode']=='restore'and restore['native_sha256']==D and restore['source_author_sha256']==AUTHOR and restore['actual_all_6416_world_and_basis_parent_condition_exact_after_chronology']and restore['actual_20_scar_world_geometry_exact_after_restore']and restore['actual_full_source_persistent_mesh_group_and_action_values_exact']and restore['actual_prior_all_nine_date_proofs_retained']
prior=read(spec['date261']);assert prior['complete']and prior['mode']=='date-261' and prior['native_sha256']==D and prior['source_author_sha256']==AUTHOR and prior['actual_all_scars_rooted_through_ages_and_exact_render_chronology']and prior['actual_unchanged_other_6396_world_against_exact_actual_old']
stock=read(spec['static']);old=read(spec['old_E6_author']);oldstatic=read(spec['old_E6_static']);clock=bpy.data.objects['Clock · plant age apart from local weather'];trunk=bpy.data.objects['Wood continuous bole · shared annual rings'];peels=[bpy.data.objects[f'Actual loose bark ribbon E {i:03d}']for i in range(48)];axes=json.loads(C.GENOME.read_bytes())['genome_axes'];assert len(axes)==1336
assert all(x['complete']and x['native_sha256']==D for x in (prior,stock,restore))
rep=A['actual_scar_exact_driver_replacements'];E61.Compat.bind(bpy,C.DRIVER);E61.verify_changes(bpy,clock,axes,rep)
# Renderer independently checks actual finite stored root/48 peel float32
# shape arrays, original trunk/peel topology, both real packed phase atlases,
# all metric soil fields, real layer materials and strict material drivers.
# No runtime-derived source generator digest: actual cached stored values.
auth=E61.static_native(bpy,S,clock,trunk,peels,axes,old,oldstatic);assert all(stock[k]==v for k,v in auth.items())
assert E61.C.group_digest(bpy.data.node_groups[E61.NAME])==A['actual_single_new_node_group_digest']
auth.update(actual_exact_E61_stock_static_sha256=sha(base/spec['static']),actual_full_E61_native_restore_sha256=sha(base/spec['independent_reopen']),actual_exact_f261_native_date_receipt_sha256=sha(base/spec['date261']),actual_all_6416_native_source_and_restore_already_strictly_accepted=True)
for date in (43,85,241,261):S.frame_set(date);bpy.context.view_layer.update()
assert S.frame_current==261 and prior['chronological_frames_traversed']==[43,85,241,261]
def phase():
    dg=bpy.context.evaluated_depsgraph_get();p=E61.physical(bpy,S,clock,trunk,peels,dg);want=prior['actual_root_peel_lifecycle_physical'];assert p['frame']==261 and p['actual_visible_peel_ids']==want['actual_visible_peel_ids']and p['exact_dormant_legacy_state']==want['exact_dormant_legacy_state']
    for k in ('age_years','local_day'):assert abs(p[k]-want[k])<1e-5
    for k in ('actual_root_tip_highest_above_grade_m','actual_mature_root_crest_m'):assert abs(p[k]-want[k])<3e-6
    assert p['actual_root_tip_highest_above_grade_m']<.006 and p['actual_mature_root_crest_m']>.05 and 3 in p['actual_visible_peel_ids'] and 4 in p['actual_visible_peel_ids']
    actual=E61.scar_fields(bpy,axes,dg,rep);previous=prior['actual_scar_physical_and_visible_geometry'];assert set(actual)==set(previous) and len(actual)==20;greatest=0.
    for n,x in actual.items():
        y=previous[n];assert all(x[k]==y[k]for k in ('axis','actual_render_hidden','actual_viewport_hidden','actual_local_basis','actual_mesh_counts','actual_live_mesh_digest','actual_dormant_mesh_empty'))
        err=max(abs(a-b)for a,b in zip(x['actual_world'],y['actual_world']));greatest=max(greatest,err);assert err<2e-5 and x['actual_max_world_parent_product_error']<2e-5
    return dict(actual_root_and_rind_phase=p,actual_all_20_scar_render_and_mesh_geometry_exact=True,actual_native_scar_world_max_difference_from_accepted_stock_m=greatest)
ph=phase();receipt=base/spec['e2_reference_receipt'];rows=[json.loads(x)for x in receipt.read_text().splitlines()];ref=rows[1]['native_camera_proof'];assert len(rows)==3 and rows[1]['source_frame']==261 and rows[2]['complete']and ref['actual_post_camera_equal']and ref['width']==432 and ref['height']==832
priorE5=[json.loads(x)for x in(base/spec['e5_reference_receipt']).read_text().splitlines()];assert priorE5[-1]['complete']and priorE5[-2]['source_frame']==261 and priorE5[-2]['native_proof']['matched_prior_camera_matrix_max_abs_delta']<2e-6
prev=priorE5[-2]['native_proof']['actual_native_camera'];assert max(abs(a-b)for x,y in zip(prev['matrix'],ref['camera_matrix'])for a,b in zip(x,y))<2e-6 and abs(prev['ortho_scale']-ref['ortho_scale_m'])<1e-5
cam,oldcam=F.camera_exact(bpy,ref['camera_matrix'],ref['ortho_scale_m']);assert cam.animation_data is None and cam.data.animation_data is None and S.camera==cam
G=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];matrix=cam.matrix_world;right=matrix.to_3x3().col[0];up=matrix.to_3x3().col[1];eye=matrix.translation
low=[eye+right*x*ref['ortho_scale_m']*432/832/2-up*ref['ortho_scale_m']/2 for x in (-1.,0.,1.)];clearance=min(q.z-F.ground_z(G,q.x,q.y)for q in low);assert clearance>.02
def snapshot(cam):
    e=cam.evaluated_get(bpy.context.evaluated_depsgraph_get());d=e.data
    return dict(name=cam.name,matrix=[list(r)for r in e.matrix_world],type=d.type,ortho_scale=float(d.ortho_scale),lens=float(d.lens),sensor_fit=d.sensor_fit,shift_x=float(d.shift_x),shift_y=float(d.shift_y),clip_start=float(d.clip_start),clip_end=float(d.clip_end))
before=snapshot(cam);delta=max(abs(x-y)for a,b in zip(before['matrix'],ref['camera_matrix'])for x,y in zip(a,b));assert delta<2e-6 and abs(before['ortho_scale']-ref['ortho_scale_m'])<1e-5
proof=dict(species='Rainbow Eucalyptus E6.1',actual_source_frame=261,geometry_authority=auth,actual_phase=ph,e2_exact_prior_camera_receipt_sha256=sha(receipt),e5_actual_rejected_optic_reference_sha256=sha(base/spec['e5_reference_receipt']),matched_camera_matrix=ref['camera_matrix'],matched_ortho_scale_m=ref['ortho_scale_m'],actual_lowest_orthographic_ray_clearance_m=clearance,matched_prior_camera_matrix_max_abs_delta=delta,root_ends_may_extend_beyond_matched_older_view=True)
S.view_settings.exposure=settings['scout_exposure_ev'];S.render.resolution_x=target['width'];S.render.resolution_y=target['height'];S.render.resolution_percentage=100;S.render.use_stamp=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False
S.cycles.device='CPU';S.cycles.samples=settings['samples'];S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.seed=settings['native_seed'];S.cycles.use_adaptive_sampling=False;S.cycles.use_animated_seed=False
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
assert S.cycles.denoiser=='OPENIMAGEDENOISE'and S.cycles.use_denoising;S.render.threads_mode='FIXED';S.render.threads=2;S.render.use_file_extension=True
name=f'{shot}-f0261.png';out=slot/name;assert slot.is_dir()and not out.exists()and not(slot/'native-exposures.jsonl').exists();t0=time.monotonic()
with (slot/'native-exposures.jsonl').open('x')as log:
    def write(q):log.write(json.dumps(q,separators=(',',':'))+'\n');log.flush();os.fsync(log.fileno())
    write(dict(kind='header',scope=kind,shot=shot,count=1,plan_sha256=sha(P),source_native_sha256=D,prior_reopen_sha256=sha(base/spec['independent_reopen']),width=target['width'],height=target['height'],samples=settings['samples'],denoising='OPENIMAGEDENOISE CPU',geometry_authority=auth,source_geometry_material_clock_untouched=True));observed=[]
    def pre(scene):
        assert scene==S and scene.camera==cam and scene.frame_current==261;z=snapshot(cam);assert z==before;observed.append(z);write(dict(kind='render_camera_pre',actual_native_frame=261,exact_expected_camera=True,camera_snapshot=z))
    bpy.app.handlers.render_pre.append(pre)
    try:
        print('ONE NATIVE E6.1 actual matched f261 after full accepted native restore',flush=True);S.render.filepath=str(out);assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
    finally:bpy.app.handlers.render_pre.remove(pre)
    assert observed==[before];bpy.context.view_layer.update();assert S.camera==cam and S.frame_current==261 and before==snapshot(cam)
    after=phase();assert after['actual_all_20_scar_render_and_mesh_geometry_exact']and after['actual_root_and_rind_phase']==ph['actual_root_and_rind_phase']and abs(after['actual_native_scar_world_max_difference_from_accepted_stock_m']-ph['actual_native_scar_world_max_difference_from_accepted_stock_m'])<1e-6
    data=out.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack_from('>II',data,16)==(target['width'],target['height'])
    proof.update(actual_pre_post_camera_equal=True,actual_native_camera=before,actual_native_frame=261,source_file_unchanged=sha(master)==D,original_foliage_not_hidden=True,source_geometry_material_clock_untouched=True,actual_pre_post_phase_equal=True);assert proof['source_file_unchanged']
    write(dict(kind='exposure',scope=kind,shot=shot,source_frame=261,filename=name,raw_png_bytes=len(data),raw_png_sha256=hashlib.sha256(data).hexdigest(),native_proof=proof,actual_native_pose=True,synthetic_interpolation=False,added_static_filler=False,elapsed_seconds=round(time.monotonic()-t0,3)))
    S.camera=oldcam;d0=cam.data;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(d0);assert sha(master)==D;write(dict(kind='footer',complete=True,source_unchanged=True,exposures=1))
