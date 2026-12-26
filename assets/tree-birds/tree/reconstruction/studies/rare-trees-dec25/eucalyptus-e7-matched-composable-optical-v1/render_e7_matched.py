"""Exactly one E7 matched actual native bark/root f261, only after full
independent local source, all date and actual physical ray/restore acceptance.
Same original E2/E61 camera, lens, pixels, samples, exposure and native caps.
No altered geometry, foliage concealment or synthetic image. Root only.
"""
import bpy,sys,json,hashlib,math,os,struct,time,importlib.util
from pathlib import Path
from mathutils import Matrix,Vector
sys.dont_write_bytecode=True
P,shot,slot=sys.argv[sys.argv.index('--')+1:];P=Path(P);slot=Path(slot);base=P.parent.parent
sys.path.insert(0,str(base/'eucalyptus-e7-cortex-id-fixed-v1'));import e7_native_cortex as E7
E61=E7.V;C=E7.C
D='1e233178ce1561956447e27c445671e06092bb552bbd13473a8fd4087b0975b0';AUTHOR='db5968f8a77a8407105c9058a91b400b5097a8fafb634027b6d65dbae2bac342'
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
plan=json.loads(P.read_text());spec=plan['source'];settings=plan['settings'];target=plan['shots'][shot];kind=plan['kind'];rt=plan['official_runtime'];assert kind=='eucalyptus'and shot=='matched-bark-root-f261'
master=Path(bpy.data.filepath);assert master.resolve()==(base/spec['native_path']).resolve()and master.stat().st_size==spec['native_bytes']and sha(master)==spec['native_sha256']==D
assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)and bpy.app.version_string==rt['version']and bpy.app.build_hash.decode('ascii')==rt['build_hash']and sha(bpy.app.binary_path)==rt['binary_sha256']
for p,h in plan['provenance'].items():assert sha(base/p)==h
for p,h in plan['code'].items():assert sha(P.parent/p)==h
def load(name,path):
    su=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(su);su.loader.exec_module(m);return m
F=load('same_framing',base/'eucalyptus-e2-structural-scout-portable-v2/structural_close_framing_portable.py')
def read(rel):return json.loads((base/rel).read_bytes())
S=bpy.context.scene;assert S.render.engine=='CYCLES'and [S.frame_start,S.frame_end,S.render.fps]==settings['source_timeline']and [S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage]==settings['source_raster']and S.view_settings.view_transform==settings['source_view_transform']and S.view_settings.look==settings['source_look']and abs(S.view_settings.exposure-settings['source_exposure_ev'])<1e-6
assert S.frame_current==43 and S.camera.name=='Profile · same root in the whole portrait'and len(S.objects)==6416
assert sha(base/spec['author'])==AUTHOR;A=read(spec['author']);assert A['native_sha256']==D and A['native_bytes']==master.stat().st_size
accepted=read(spec['acceptance']);restore=read(spec['independent_reopen']);prior=read(spec['date261']);rootray=read(spec['root_ray']);stock=read(spec['static'])
assert accepted['actual_final_native_source_acceptance']and not accepted['actual_artistic_acceptance']and accepted['native_sha256']==D and accepted['author_sha256']==AUTHOR and accepted['actual_exact_chronological_restore_sha256']==sha(base/spec['independent_reopen'])
assert accepted['actual_distinct_composable_restore'] and restore['mode']=='restore-composable' and accepted['actual_final_native_restore']==restore['actual_native_restore'] and restore['actual_native_restore']['actual_no_world_basis_hidden_exception'] and len(restore['actual_native_restore']['actual_exact_all_5_distinct_same_master_full_chronology_scope_receipts'])==5
assert all(q['complete']and q['native_sha256']==D and q['source_author_sha256']==AUTHOR for q in (restore,prior,rootray,stock))and restore['actual_native_restore']['actual_complete_original_6416_world_source_and_20_scar_geometry_exact_restoration']and rootray['actual_native_root_ray']['actual_evaluated_native_root_triangle_ground_ray_samples']==11264
assert prior['mode']=='date-261' and prior['actual_native_date']['actual_6416_world_basis_parent_condition_exact']and prior['actual_native_date']['actual_all_20_scar_mesh_geometry_and_render_chronology_exact_with_only_declared_bark_material_name_substitution']
# Independent actual stored root/curl float32, physical sheet underlay,
# original two RG packed images, layer/grade slots, exact native old/new
# material graphs. The previous strict source ledger and full date/restore
# proof remain bound; never use only a pure procedural generator result.
c=E7.setup(bpy,True,D,AUTHOR);actual=E7.source_geometry(bpy,c);assert actual==A['actual_source_geometry_and_cortex_static']==stock['actual_native_independent_geometry_and_cortex']
auth=dict(actual_exact_E7_static_geometry_and_cortex=True,actual_exact_new_root_shape_sha256=actual['actual_new_root_shape_sha256'],actual_exact_all48_physical_free_lip_hashes=actual['actual_48_new_physical_free_lip_shape_sha256s'],actual_exact_original_two_packed_RG_hashes=actual['actual_two_original_rg_phase_images_exact'],actual_exact_physical_underlay_mask_sha256=actual['actual_new_exact_physical_free_margin_image_sha256'],actual_5_new_material_graph_sha256=actual['actual_5_new_material_graph_sha256'],actual_full_E7_native_restore_sha256=sha(base/spec['independent_reopen']),actual_exact_f261_native_date_receipt_sha256=sha(base/spec['date261']),actual_exact_native_root_ray_receipt_sha256=sha(base/spec['root_ray']),actual_all_6416_native_source_and_restore_already_strictly_accepted=True)
clock=c['clock'];trunk=c['t'];peels=c['peels'];axes=c['A'];old=read(spec['old_E61_date261']);assert old['native_sha256']==E7.P.E61 and old['actual_all_scars_rooted_through_ages_and_exact_render_chronology']
for date in (43,85,241,261):S.frame_set(date);bpy.context.view_layer.update()
assert S.frame_current==261
def phase():
    dg=bpy.context.evaluated_depsgraph_get();p=E61.physical(bpy,S,clock,trunk,peels,dg);want=prior['actual_native_date']['actual_new_native_physical'];assert p['frame']==261 and p['actual_visible_peel_ids']==want['actual_visible_peel_ids']and p['exact_dormant_legacy_state']==want['exact_dormant_legacy_state']
    for k in ('age_years','local_day'):assert abs(p[k]-want[k])<1e-5
    for k in ('actual_root_tip_highest_above_grade_m','actual_mature_root_crest_m'):assert abs(p[k]-want[k])<3e-6
    assert p['actual_root_tip_highest_above_grade_m']<.006 and p['actual_mature_root_crest_m']>.05 and 3 in p['actual_visible_peel_ids']and 4 in p['actual_visible_peel_ids']
    actual=E7.normalized_scar_fields(bpy,c,dg);previous=old['actual_scar_physical_and_visible_geometry'];assert set(actual)==set(previous)and len(actual)==20;greatest=0.
    for n,x in actual.items():
        y=previous[n];assert all(x[k]==y[k]for k in ('axis','actual_render_hidden','actual_viewport_hidden','actual_local_basis','actual_mesh_counts','actual_live_mesh_digest','actual_dormant_mesh_empty'))
        err=max(abs(a-b)for a,b in zip(x['actual_world'],y['actual_world']));greatest=max(greatest,err);assert err<2e-5 and x['actual_max_world_parent_product_error']<2e-5
    return dict(actual_root_and_rind_phase=p,actual_all_20_scar_render_and_mesh_geometry_exact=True,actual_native_scar_world_max_difference_from_accepted_stock_m=greatest)
ph=phase();receipt=base/spec['e2_reference_receipt'];rows=[json.loads(x)for x in receipt.read_text().splitlines()];ref=rows[1]['native_camera_proof'];assert len(rows)==3 and rows[1]['source_frame']==261 and rows[2]['complete']and ref['actual_post_camera_equal']and ref['width']==432 and ref['height']==832
priorE61=[json.loads(x)for x in(base/spec['e61_reference_receipt']).read_text().splitlines()];assert priorE61[-1]['complete']and priorE61[-2]['source_frame']==261 and priorE61[-2]['native_proof']['matched_prior_camera_matrix_max_abs_delta']<2e-6
prev=priorE61[-2]['native_proof']['actual_native_camera'];assert max(abs(a-b)for x,y in zip(prev['matrix'],ref['camera_matrix'])for a,b in zip(x,y))<2e-6 and abs(prev['ortho_scale']-ref['ortho_scale_m'])<1e-5
cam,oldcam=F.camera_exact(bpy,ref['camera_matrix'],ref['ortho_scale_m']);assert cam.animation_data is None and cam.data.animation_data is None and S.camera==cam
G=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];matrix=cam.matrix_world;right=matrix.to_3x3().col[0];up=matrix.to_3x3().col[1];eye=matrix.translation
low=[eye+right*x*ref['ortho_scale_m']*432/832/2-up*ref['ortho_scale_m']/2 for x in (-1.,0.,1.)];clearance=min(q.z-F.ground_z(G,q.x,q.y)for q in low);assert clearance>.02
def snapshot(cam):
    e=cam.evaluated_get(bpy.context.evaluated_depsgraph_get());d=e.data
    return dict(name=cam.name,matrix=[list(r)for r in e.matrix_world],type=d.type,ortho_scale=float(d.ortho_scale),lens=float(d.lens),sensor_fit=d.sensor_fit,shift_x=float(d.shift_x),shift_y=float(d.shift_y),clip_start=float(d.clip_start),clip_end=float(d.clip_end))
before=snapshot(cam);delta=max(abs(x-y)for a,b in zip(before['matrix'],ref['camera_matrix'])for x,y in zip(a,b));assert delta<2e-6 and abs(before['ortho_scale']-ref['ortho_scale_m'])<1e-5
proof=dict(species='Rainbow Eucalyptus E7',actual_source_frame=261,geometry_authority=auth,actual_phase=ph,e2_exact_prior_camera_receipt_sha256=sha(receipt),e61_actual_rejected_optic_reference_sha256=sha(base/spec['e61_reference_receipt']),matched_camera_matrix=ref['camera_matrix'],matched_ortho_scale_m=ref['ortho_scale_m'],actual_lowest_orthographic_ray_clearance_m=clearance,matched_prior_camera_matrix_max_abs_delta=delta,root_ends_may_extend_beyond_matched_older_view=True)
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
        print('ONE NATIVE E7 actual matched f261 after complete independent native restore',flush=True);S.render.filepath=str(out);assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
    finally:bpy.app.handlers.render_pre.remove(pre)
    assert observed==[before];bpy.context.view_layer.update();assert S.camera==cam and S.frame_current==261 and before==snapshot(cam)
    after=phase();assert after['actual_all_20_scar_render_and_mesh_geometry_exact']and after['actual_root_and_rind_phase']==ph['actual_root_and_rind_phase']and abs(after['actual_native_scar_world_max_difference_from_accepted_stock_m']-ph['actual_native_scar_world_max_difference_from_accepted_stock_m'])<1e-6
    data=out.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack_from('>II',data,16)==(target['width'],target['height'])
    proof.update(actual_pre_post_camera_equal=True,actual_native_camera=before,actual_native_frame=261,source_file_unchanged=sha(master)==D,original_foliage_not_hidden=True,source_geometry_material_clock_untouched=True,actual_pre_post_phase_equal=True);assert proof['source_file_unchanged']
    write(dict(kind='exposure',scope=kind,shot=shot,source_frame=261,filename=name,raw_png_bytes=len(data),raw_png_sha256=hashlib.sha256(data).hexdigest(),native_proof=proof,actual_native_pose=True,synthetic_interpolation=False,added_static_filler=False,elapsed_seconds=round(time.monotonic()-t0,3)))
    S.camera=oldcam;d0=cam.data;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(d0);assert sha(master)==D;write(dict(kind='footer',complete=True,source_unchanged=True,exposures=1))
