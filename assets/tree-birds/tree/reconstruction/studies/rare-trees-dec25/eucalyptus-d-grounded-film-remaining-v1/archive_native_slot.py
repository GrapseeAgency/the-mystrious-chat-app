"""Off-lane actual native exposure archive: only metadata-safe exact-pixel PNGs, provenance and one completed real slot."""
from pathlib import Path
import json,sys,hashlib,zipfile,io,os
from safe_native_png import neutralize,sha
P,slot=map(Path,sys.argv[1:]);plan_data=P.read_bytes();plan=json.loads(plan_data);spec=plan['source'];cfg=plan['settings'];rows=[json.loads(z)for z in (slot/'native-exposures.jsonl').read_text().splitlines()];head,*raw,foot=rows
assert head['kind']=='header'and head['plan_sha256']==sha(plan_data)and head['source_clean_sha256']==spec['native_sha256'] and head['official_binary_sha256']==plan['official_runtime']['binary_sha256'] and head['denoising']=='OPENIMAGEDENOISE CPU'
assert foot['kind']=='footer'and foot['source_unchanged'] and foot['complete'] and len(raw)==head['count']==foot['exposures']
assert [head['film_only_exposure_ev'],head['samples'],head['width'],head['height']]==[cfg['film_only_exposure_ev'],cfg['cycles_samples'],cfg['width'],cfg['height']]
out=slot/'safe-archive';assert not out.exists();out.mkdir(mode=0o700);frames=[];blobs={}
for n,r in enumerate(raw):
 assert r['kind']=='exposure' and r['mode']==head['mode']and r['real_native_pose']and not r['synthetic_interpolation']and not r['added_static_filler']
 if head['mode']=='film':i=head['start']+n;assert r['index']==i and r['source_frame']==plan['film']['frame_map'][i] and r['filename']==f'frame-{i:04d}.png'
 else:assert r['index'] is None and r['source_frame']==head['start'] and r['filename']==f'scout-{r["source_frame"]:04d}.png'
 src=slot/r['filename'];assert src.is_file()and not src.is_symlink();d=src.read_bytes();assert sha(d)==r['raw_png_sha256'] and len(d)==r['raw_png_bytes']
 clean,proof=neutralize(d);assert proof['width']==cfg['width']and proof['height']==cfg['height'] and src.read_bytes()==d
 assert r['grounded_presentation_correction']['post_render_camera_verified'] and r['grounded_presentation_correction']['temporary_unanimated_camera']
 assert r['index']!=203
 c=r['grounded_presentation_correction'];before=c['camera_before_render'];after=c['camera_after_render']
 assert len(before)==len(after)==4 and all(abs(x-y)<1e-6 for aa,bb in zip(before,after) for x,y in zip(aa,bb)) and r['camera_matrix']==after
 assert c['corrected_lowest_ray_origin_z_m']>plan['grounded_presentation']['native_source_plane_z_m']+.01 and c['corrected_forward_ray_z']<0 and 0<c['projected_native_root_row']<cfg['height']
 fr=dict(native_exposure=r,metadata_only_png=proof,archive_png='frames/'+r['filename']);frames.append(fr);blobs[fr['archive_png']]=clean
M=dict(kind='native-exposure-archive',header=head,footer=foot,frames=frames,metadata_safe=True,raw_source_pngs_private_unchanged=True,all_native_pixels_bitexact=True);manifest=json.dumps(M,ensure_ascii=False,indent=2).encode()+b'\n';blobs['archive-manifest.json']=manifest
buf=io.BytesIO()
with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_STORED)as z:
 for name,data in sorted(blobs.items()):
  q=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));q.external_attr=0o100644<<16;q.compress_type=zipfile.ZIP_STORED;z.writestr(q,data)
archive=buf.getvalue();assert len(archive)<=plan['archive']['metadata_safe_per_slot_zip_max_bytes']
with (out/'native-slot.zip').open('xb')as f:f.write(archive)
with zipfile.ZipFile(out/'native-slot.zip')as z:
 assert z.testzip() is None and set(z.namelist())==set(blobs)
 for name,bytes0 in blobs.items():assert z.read(name)==bytes0
receipt=dict(kind='metadata-safe-native-slot-archive',source_clean_sha256=spec['native_sha256'],plan_sha256=sha(plan_data),mode=head['mode'],start=head['start'],count=head['count'],source_frames=[r['source_frame']for r in raw],indices=[r['index']for r in raw],archive='native-slot.zip',archive_bytes=len(archive),archive_sha256=sha(archive),archive_manifest_sha256=sha(manifest),archive_crc_valid=True,all_rgb_pixels_identical=True,no_raw_metadata_or_private_path_text=True,raw_pngs_unchanged=True)
with (out/'archive-receipt.json').open('x')as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(receipt,indent=2))
