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
assert head['kind']=='header'and head['scope']==scope and head['shot']==shot and head['count']==1 and head['plan_sha256']==sha(P.read_bytes()) and head['source_native_sha256']==spec['native_sha256']and head['prior_reopen_sha256']==plan['provenance'][spec['independent_reopen']]
assert [head['width'],head['height'],head['samples'],head['denoising']]==[s['width'],s['height'],cfg['samples'],'OPENIMAGEDENOISE CPU']
assert r['kind']=='exposure'and r['scope']==scope and r['shot']==shot and r['source_frame']==s['frame']and r['actual_native_pose']and not r['synthetic_interpolation']and not r['added_static_filler']
assert r['filename']==f'{shot}-f{s["frame"]:04d}.png'
p=r['native_proof'];assert p['actual_pre_post_camera_equal']and p['source_file_unchanged']and p['original_foliage_not_hidden']and p['source_geometry_material_clock_untouched']and p['actual_native_frame']==s['frame']and p['geometry_authority']==head['geometry_authority']
assert pre==dict(kind='render_camera_pre',actual_native_frame=s['frame'],exact_expected_camera=True,camera_snapshot=p['actual_native_camera'])
assert foot==dict(kind='footer',complete=True,source_unchanged=True,exposures=1)
assert scope=='spruce'and shot=='young-physically-rooted-whole-f43'
assert p['geometry_authority']['actual_D7_new_exact_local_root_grade_keys']==7 and p['geometry_authority']['actual_D7_original_root_XY_and_first_ring_exact']
assert p['geometry_authority']['exact_native_D51_stored_geometry_and_site_records']and p['geometry_authority']['exact_actual_trunk_proximal_and_template_bark_fields']
assert p['geometry_authority']['actual_linked_shoots']==5488 and p['geometry_authority']['actual_mesh_ids']==2 and p['geometry_authority']['actual_root_and_branch_supports']==281
phase=p['actual_phase'];assert phase['frame']==43 and abs(phase['age_years']-2.8)<1e-5 and phase['actual_root_tip_highest_above_grade_m']<.006 and p['young_native_bark_not_mature_scale']
age=phase['bark_age_radius_witness'];assert age['mature_bark_fraction']<.05 and age['normal_bump_distance_m']<.00035
assert p['actual_whole_young_tree_framed'] and p['actual_direct_visible_needle_count']==166 and p['actual_visible_direct_needle_vertices']==3984 and p['actual_existing_linked_sprays']==2 and p['actual_terminal_vegetative_bud_axes']==[2]
assert p['actual_max_seat_error_m']<3e-5 and p['actual_original_needle_prototype_unchanged'] and p['actual_visible_plant_height_fraction']>.45 and p['ortho_scale_m']<1.45 and p['actual_lowest_orthographic_ray_clearance_m']>.02
assert p['buried_root_span_not_framing_target_but_geometry_unmodified'] and p['original_scene_camera_not_overwritten'] and p['original_D51_buried_root_art_hold_receipt_sha256']==plan['provenance'][spec['d51_art_hold_reference']] and p['actual_clean_juvenile_native_proof_sha256']==plan['provenance'][spec['juvenile_reopen']]
root=p['actual_D7_real_root_grade_before_render'];assert root['frame']==43 and root['actual_exposed_root_radius_m']<.10 and root['actual_camera_selection_with_old_grade_margin_radius_m']<.12 and root['actual_root_tip_highest_above_grade_m']<-.12 and root['actual_root_burial_shape_value']==1.
assert p['actual_evaluated_render_camera_equal']and p['actual_D7_real_root_grade_pre_post_equal'] and p['D7_native_continuity_sha256']==plan['provenance'][spec['continuity']]and p['D7_source_root_proof_sha256']==plan['provenance'][spec['root_source_proof']]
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
