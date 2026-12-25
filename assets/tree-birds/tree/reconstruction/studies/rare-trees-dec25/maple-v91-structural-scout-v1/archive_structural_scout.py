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
assert scope=='maple'and shot=='root-adult-matched-v91'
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
if scope=='maple':
    assert p['geometry_authority']['actual_previous_V81_mesh_hidden_and_exact'] and p['geometry_authority']['actual_original_grass_hidden_and_exact'] and p['geometry_authority']['actual_reshaped_near_grass_blades']==573 and p['geometry_authority']['actual_preserved_far_grass_faces']==10927 and p['geometry_authority']['actual_stored_mature_leader_ring_measurement']['actual_backfolded_longitudinal_edges']==0
    assert p['geometry_authority']['actual_axes']==1040 and p['geometry_authority']['actual_leaf_mounts']==3306 and p['geometry_authority']['untouched_60_appended_pose_sha256']=='4c05a2fde8aa35012905d7fa393af5262efa74a8f2932ca00a5c9b8398a112f2'
    if shot.startswith('root-'):assert p['actual_root_endpoint_highest_above_grade_m']<.004 and p['actual_root_ring_shared_with_bole'] and p['geometry_authority']['all_65_original_leader_endon_welds'] and p['geometry_authority']['all_6_genuine_leader_side_grafts'] and p['geometry_authority']['actual_native_skin_topology_sha256']=='24349e9fe9ffc3b32c4c2fb39937f05589440741712edf01aa1f56be345b4cc1' and p['actual_old_reference_receipt_sha256']=='f6fd11d203dda76a69f0cb9f8077076b5702bd66f30e76c325c67240dd957671' and p['exact_old_camera_matrix_max_abs_delta']<2e-6
    elif shot.startswith('branch-'):assert len(p['matched_native_growth_dates'])==(1 if shot=='branch-summer'else 3)
    else:assert p['native_source_camera_unchanged']
else:
    assert scope=='eucalyptus'and shot=='matched-bark-root-f261'
    assert p['geometry_authority']['exact_stored_native_e3_float32_index_uv_geometry'] and p['geometry_authority']['native_actual_atlas_sha256']=='a130bae565b5edb54b47b98a8b6dc51d8bcce237a7cc950a43f223384b7b4f9c'
    assert p['e2_exact_prior_camera_receipt_sha256']=='d1f52c93be5698743c74ba34027f71bfa7c8f93b01113f3bf97677029ea8c0bb' and p['matched_prior_camera_matrix_max_abs_delta']<2e-6
    assert p['actual_phase']['actual_root_tip_highest_above_true_grade_m']<.006 and p['actual_lowest_orthographic_ray_clearance_m']>.02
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
