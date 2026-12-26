"""One actual native structural PNG, metadata-only neutralization and exact archive."""
import hashlib,json,sys,zipfile,io
from pathlib import Path
sys.dont_write_bytecode=True
P,shot,slot=sys.argv[1:];P=Path(P);slot=Path(slot);base=P.parent.parent
plan=json.loads(P.read_text());spec=plan['source'];s=plan['shots'][shot];cfg=plan['settings'];scope=plan['kind']
safe=base/'eucalyptus-d-grounded-film-first-v1/safe_native_png.py'
assert hashlib.sha256(safe.read_bytes()).hexdigest()==plan['provenance']['eucalyptus-d-grounded-film-first-v1/safe_native_png.py']=='62540db74358b35f309fe482b312f3aabd97227b8ca94632120982a4f6dc9941'
sys.path.insert(0,str(safe.parent));from safe_native_png import neutralize,sha
head,pre,r,foot=[json.loads(x)for x in(slot/'native-exposures.jsonl').read_text().splitlines()]
assert scope=='maple'and shot=='root-adult-matched-v11-root-profile-fixed'
assert head['kind']=='header'and head['scope']==scope and head['shot']==shot and head['count']==1 and head['plan_sha256']==sha(P.read_bytes()) and head['source_native_sha256']==spec['native_sha256']and head['prior_reopen_sha256']==plan['provenance'][spec['independent_reopen']]
assert [head['width'],head['height'],head['samples'],head['denoising']]==[s['width'],s['height'],cfg['samples'],'OPENIMAGEDENOISE CPU']
assert r['kind']=='exposure'and r['scope']==scope and r['shot']==shot and r['source_frame']==s['frame']and r['actual_native_pose']and not r['synthetic_interpolation']and not r['added_static_filler']
assert r['filename']==f'{shot}-f{s["frame"]:04d}.png'
p=r['native_proof'];assert p['actual_pre_post_camera_equal']and p['source_file_unchanged']and p['original_foliage_not_hidden']and p['source_geometry_material_clock_untouched']and p['actual_native_frame']==s['frame']and p['geometry_authority']==head['geometry_authority']
assert foot==dict(kind='footer',complete=True,source_unchanged=True,exposures=1)
assert pre['kind']=='render_camera_pre' and pre['source_frame']==366 and pre['exact_expected_camera']
assert pre['camera_snapshot']==head['actual_pre_camera']==p['actual_native_camera'] and pre['actual_evaluated_camera']==pre['actual_camera']==head['actual_pre_camera']['name']
assert head['source_marker_bindings_suspended_count']==5 and head['source_marker_frames_and_names_unchanged']
assert p['actual_render_handler_camera_equal']and p['actual_evaluated_render_camera_equal']and p['source_marker_bindings_restored']and p['source_marker_names_frames_unchanged']and p['source_loaded_frame_restored']==484 and p['source_camera_digest_restored']=='a0f9b23e54549094ff2e4d37cb007ca6a97d00b4ee182dc907d13a4833aacd09'
assert p['selected_geometry_normalized_bounds']==head['actual_root_normalized_bounds']
g=p['geometry_authority']
assert g['actual_axes']==1040 and g['actual_leaf_mounts']==3306 and g['actual_visible_skin_vertices']==53505 and g['actual_visible_skin_faces']==49971 and g['actual_old_V10_mesh_and_grass_hidden_and_exact'] and g['actual_real_original_257_cambial_welds_preserved']
assert g['actual_native_skin_topology_sha256']=='272e48861b6e994ab194784e17c2867d11f06f7bd78a307ed05bf58d62d5280f' and g['actual_unchanged_60_appended_pose_sha256']=='4c05a2fde8aa35012905d7fa393af5262efa74a8f2932ca00a5c9b8398a112f2'
assert p['actual_root_endpoint_highest_above_grade_m']<.004 and p['actual_root_ring_shared_with_bole'] and p['actual_stock_ray_faces_and_indices_exact'] and p['actual_old_reference_receipt_sha256']=='60d06d9fd0b4fcbf2b50c90e57949fab9c036737a11dc05771a68a0eb33c0f79' and p['exact_old_camera_matrix_max_abs_delta']<2e-6
rays=p['actual_native_9_same_camera_outward_surface_rays'];assert len(rays)==9 and all(x['new_actual_native_hits'][0]['normal_dot_camera']>.25 for x in rays)
assert p['actual_near_ray_measurement_diagnostic_sha256']=='c0fd5d0f5afa061610e7205b2a632614f4d1d3eab453a15a7a708a7d818520d1' and p['actual_failed_far_ray_log_sha256']=='28dfa9a6222905c823279514cb4be88bf197d002881d3568a77916bcdf0664ea' and p['actual_all_53505_evaluated_world_point_f32_sha256']=='b09e1ca321bee9f2d10668b95b23891799c2e9f69e282b877ee4ceb59b31cb28' and p['actual_root_profile_stock_z4_distance12_geometry_unchanged']
assert p['actual_same_stock_root_profile']and p['actual_root_above20mm_count']<260 and .06<p['actual_root_shoulder_above_grade_m']<.075
ex=p['actual_native_3_new_local_fork_and_real_foreground_rays'];assert len(ex)==3 and ex[0]['normal_dot_camera']>.30 and any(v>=53395 for v in ex[0]['source_indices'])and all(x['normal_dot_camera']>.25 for x in ex)
assert all(x['old_actual_native_depth_m']-x['new_actual_native_hits'][0]['depth_m']>.012 for x in rays if x['label']!='fork-boundary')
src=slot/r['filename'];assert src.is_file()and not src.is_symlink();raw=src.read_bytes();assert len(raw)==r['raw_png_bytes']and sha(raw)==r['raw_png_sha256']
master=base/spec['native_path'];assert master.stat().st_size==spec['native_bytes']and hashlib.file_digest(master.open('rb'),'sha256').hexdigest()==spec['native_sha256']
png,pixel=neutralize(raw);assert pixel['width']==s['width']and pixel['height']==s['height']and pixel['decoded_native_pixels_identical']and pixel['all_retained_chunks_byte_identical']and src.read_bytes()==raw
name='frames/'+r['filename'];manifest=(json.dumps(dict(kind='native-structural-exposure-archive',header=head,render_camera_pre=pre,footer=foot,frames=[dict(native_exposure=r,metadata_only_png=pixel,archive_png=name)],metadata_safe=True,all_native_pixels_bitexact=True),ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
for marker in (b'/workspace/',b'/home/agent/',b'/Users/',b'file:///'):assert marker not in manifest
blobs={name:png,'archive-manifest.json':manifest};buf=io.BytesIO()
with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_STORED)as z:
    for n,v in sorted(blobs.items()):
        q=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));q.external_attr=0o100644<<16;q.compress_type=zipfile.ZIP_STORED;z.writestr(q,v)
archive=buf.getvalue();assert len(archive)<=plan['archive']['metadata_safe_per_slot_zip_max_bytes']
out=slot/'safe-archive';assert not out.exists()and not out.is_symlink();out.mkdir(mode=0o700)
with(out/'native-slot.zip').open('xb')as f:f.write(archive)
with zipfile.ZipFile(out/'native-slot.zip')as z:
    assert z.testzip()is None and set(z.namelist())==set(blobs)
    for n,v in blobs.items():assert z.read(n)==v
receipt=dict(kind='metadata-safe-native-structural-shot',scope=scope,shot=shot,count=1,source_frame=s['frame'],source_native_sha256=spec['native_sha256'],plan_sha256=sha(P.read_bytes()),archive='native-slot.zip',archive_bytes=len(archive),archive_sha256=sha(archive),archive_manifest_sha256=sha(manifest),archive_crc_valid=True,all_native_rgb_pixels_identical=True,native_pixel_sha256=pixel['native_pixel_sha256'],no_raw_metadata_or_private_path_text=True,raw_png_unchanged=True,art_acceptance='Requires actual human visual critique; not a photorealism claim.')
with(out/'archive-receipt.json').open('x')as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
print(json.dumps(receipt,sort_keys=True),flush=True)
