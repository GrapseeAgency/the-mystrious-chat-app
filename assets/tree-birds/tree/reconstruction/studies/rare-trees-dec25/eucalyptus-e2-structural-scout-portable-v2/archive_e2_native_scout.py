"""Off-lane E2 one-shot archive using exact existing safe-native-PNG routine.
No render or master change. Raw PNG and logs remain local and private.
"""
from pathlib import Path
import json,sys,hashlib,zipfile,io
sys.dont_write_bytecode=True
P,shot,slot=map(str,sys.argv[1:]);P=Path(P);slot=Path(slot);base=P.parent.parent
plan_bytes=P.read_bytes();plan=json.loads(plan_bytes);spec=plan['source'];cfg=plan['settings'];sh=plan['shots'][shot]
safe=base/'eucalyptus-d-grounded-film-first-v1/safe_native_png.py'
assert safe.is_file()and not safe.is_symlink()and hashlib.sha256(safe.read_bytes()).hexdigest()==plan['provenance']['eucalyptus-d-grounded-film-first-v1/safe_native_png.py']
sys.path.insert(0,str(safe.parent));from safe_native_png import neutralize,sha
rows=[json.loads(z)for z in (slot/'native-exposures.jsonl').read_text().splitlines()];assert len(rows)==3
head,r,foot=rows
assert head['kind']=='header' and head['count']==1 and head['shot']==shot and head['plan_sha256']==sha(plan_bytes)
assert head['source_clean_sha256']==spec['native_sha256'] and head['source_manifest_sha256']==spec['source_manifest_sha256'] and head['official_binary_sha256']==plan['official_runtime']['binary_sha256']
assert head['prior_native_reopen_sha256']==plan['provenance']['rainbow-eucalyptus/native-reopen-clean-e2/reopen-clean.json'] and head['denoising']=='OPENIMAGEDENOISE CPU'
assert [head['film_only_exposure_ev'],head['samples'],head['width'],head['height']]==[cfg['film_only_exposure_ev'],cfg['cycles_samples'],sh['width'],sh['height']]
assert foot==dict(kind='footer',complete=True,source_unchanged=True,exposures=1)
assert r['kind']=='exposure' and r['shot']==shot and r['real_native_pose'] and not r['synthetic_interpolation'] and not r['added_static_filler']
p=r['native_camera_proof'];assert p['actual_post_camera_equal'] and p['source_unchanged'] and p['source_native_sha256']==spec['native_sha256']
g=p['portable_geometry_gate'];assert g==head['portable_geometry_gate']
assert g['exact_stored_native_geometry_verified'] and g['all_native_ribbon_phase_visibility_verified'] and g['actual_same_material_palette_verified']
assert g['actual_stored_float32_and_index_sha256']==plan['portable_validation']['expected_stored_aggregate']
assert g['authoritative_stock_json_double_sha256']==plan['portable_validation']['authoritative_stock_double_sha256'] and g['official_python_json_double_sha256']==plan['portable_validation']['official_double_sha256']
assert g['source_double_to_native_world_max_abs_m']<=plan['portable_validation']['native_world_coordinate_abs_scalar_tolerance_m'] and g['phase_abs_error']<=plan['portable_validation']['native_phase_abs_tolerance']
assert r['source_frame']==p['source_frame'] and r['filename']==f'{shot}-f{r["source_frame"]:04d}.png'
if 'source_frame'in sh:assert r['source_frame']==sh['source_frame']
if 'target_day'in sh:assert abs(p['local_day']-sh['target_day'])<1.
if shot.startswith('bark-root-'):
 assert p['actual_ribbon_visibility']==sh['expected_visible'] and p['actual_selected_ribbons']==[3,4] and p['actual_root_ids']==list(range(26,34))
 assert p['lowest_ray_origin_m']>p['actual_ground_plane_z_m']+.02 and p['actual_root_vertices']>0 and p['actual_lower_bole_vertices']>0
if shot=='portrait':assert p['exact_prior_camera_receipt_sha256']==plan['reference']['previous_D_f423_actual_receipt_sha256']
src=slot/r['filename'];assert src.is_file()and not src.is_symlink();raw=src.read_bytes()
assert len(raw)==r['raw_png_bytes']and sha(raw)==r['raw_png_sha256']
master=base/spec['relative_native_path'];assert master.stat().st_size==spec['native_bytes']and hashlib.file_digest(master.open('rb'),'sha256').hexdigest()==spec['native_sha256']
png,pixel=neutralize(raw);assert pixel['width']==sh['width']and pixel['height']==sh['height'] and pixel['decoded_native_pixels_identical'] and pixel['all_retained_chunks_byte_identical'] and src.read_bytes()==raw
F=dict(native_exposure=r,metadata_only_png=pixel,archive_png='frames/'+r['filename'])
m=dict(kind='native-exposure-archive',header=head,footer=foot,frames=[F],metadata_safe=True,raw_source_pngs_private_unchanged=True,all_native_pixels_bitexact=True)
manifest=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode()
blobs={F['archive_png']:png,'archive-manifest.json':manifest};buf=io.BytesIO()
with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_STORED)as z:
 for name,data in sorted(blobs.items()):
  q=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));q.external_attr=0o100644<<16;q.compress_type=zipfile.ZIP_STORED;z.writestr(q,data)
archive=buf.getvalue();assert len(archive)<=plan['archive']['metadata_safe_per_slot_zip_max_bytes']
out=slot/'safe-archive';assert not out.exists();out.mkdir(mode=0o700)
with (out/'native-slot.zip').open('xb')as f:f.write(archive)
with zipfile.ZipFile(out/'native-slot.zip')as z:
 assert z.testzip()is None and set(z.namelist())==set(blobs)
 for name,data in blobs.items():assert z.read(name)==data
receipt=dict(kind='metadata-safe-native-slot-archive',source_clean_sha256=spec['native_sha256'],plan_sha256=sha(plan_bytes),shot=shot,source_frame=r['source_frame'],count=1,archive='native-slot.zip',archive_bytes=len(archive),archive_sha256=sha(archive),archive_manifest_sha256=sha(manifest),archive_crc_valid=True,all_rgb_pixels_identical=True,decoded_native_pixel_sha256=pixel['native_pixel_sha256'],no_raw_metadata_or_private_path_text=True,raw_pngs_unchanged=True)
with (out/'archive-receipt.json').open('x')as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(receipt,indent=2))
