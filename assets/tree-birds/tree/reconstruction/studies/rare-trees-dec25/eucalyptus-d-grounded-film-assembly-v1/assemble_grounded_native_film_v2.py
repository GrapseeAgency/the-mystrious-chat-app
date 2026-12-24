"""Accept exactly the ordered official native sample archives, no synthetic frames, no hold fill or audio."""
import hashlib,json,sys,zipfile,subprocess,io,os
from pathlib import Path
from PIL import Image
P,root,out=map(Path,sys.argv[1:]);data=P.read_bytes();plan=json.loads(data);quality=plan['settings'];movie=plan['film'];sha=lambda b:hashlib.sha256(b).hexdigest();N=movie['native_exposure_count'];fps=movie['fps'];W,H=quality['width'],quality['height'];allrows={}
assert out.is_dir() and not(out/'Eucalyptus-Through-the-Humid-Year.mp4').exists() and not(out/'film-receipt.json').exists()
assert sha(data)=='63bf82f7d5bfc4e5bfbdc1068bf9341c301b9940bf77fb2b8fd540d3f13bed05'
assert movie['native_exposure_count']==336 and len(set(movie['frame_map']))==336 and movie['frame_map'][203]==423
prior=P.parent/'provenance';oldplan=prior/'first-production-original-plan.json';oldzip=prior/'first-production-index203.zip';oldreceipt=prior/'first-production-index203-receipt.json'
assert sha(oldplan.read_bytes())==movie['reused_actual_index203']['original_plan_sha256']
assert sha(oldzip.read_bytes())==movie['reused_actual_index203']['archive_sha256'] and sha(oldreceipt.read_bytes())==movie['reused_actual_index203']['receipt_sha256']
def consume(zpath,r,expected_plan,reused=False):
 r0=json.loads(r.read_text());archive=zpath.read_bytes();assert len(archive)==r0['archive_bytes']and sha(archive)==r0['archive_sha256'] and r0['plan_sha256']==expected_plan and r0['source_clean_sha256']==plan['source']['native_sha256'] and r0['mode']=='film'
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  mf=z.read('archive-manifest.json');assert sha(mf)==r0['archive_manifest_sha256'];assert z.testzip()is None;m=json.loads(mf);h=m['header'];assert m['all_native_pixels_bitexact'] and m['metadata_safe'] and h['denoising']=='OPENIMAGEDENOISE CPU' and h['samples']==quality['cycles_samples']and h['film_only_exposure_ev']==quality['film_only_exposure_ev'] and h['official_binary_sha256']==plan['official_runtime']['binary_sha256']and h['plan_sha256']==expected_plan
  assert m['footer']['complete'] and m['footer']['source_unchanged'] and m['footer']['exposures']==len(m['frames'])==r0['count']
  assert h['source_clean_sha256']==plan['source']['native_sha256'] and h['source_manifest_sha256']==plan['source']['source_manifest_sha256'] and h['width']==W and h['height']==H and h['native_source_camera']==plan['source']['camera']
  assert r0['indices']==[f['native_exposure']['index'] for f in m['frames']] and r0['source_frames']==[f['native_exposure']['source_frame'] for f in m['frames']] and r0['start']==h['start'] and r0['count']==h['count'] and r0['mode']==h['mode']=='film'

  if reused:assert r0['indices']==[203] and r0['source_frames']==[423] and r0['count']==1
  for frame in m['frames']:
   v=frame['native_exposure'];p=frame['metadata_only_png'];i=v['index'];assert isinstance(i,int)and 0<=i<N and i not in allrows and v['source_frame']==movie['frame_map'][i] and v['real_native_pose'] and not v['synthetic_interpolation']and not v['added_static_filler']
   assert (i==203)==reused
   c=v['grounded_presentation_correction'];before=c['camera_before_render'];after=c['camera_after_render'];assert c['post_render_camera_verified'] and c['temporary_unanimated_camera'] and len(before)==len(after)==4
   assert all(abs(x-y)<1e-6 for a,b in zip(before,after) for x,y in zip(a,b)) and v['camera_matrix']==after
   assert c['corrected_lowest_ray_origin_z_m']>plan['grounded_presentation']['native_source_plane_z_m']+.01 and c['corrected_forward_ray_z']<0 and 0<c['projected_native_root_row']<H
   assert frame['archive_png']==f'frames/frame-{i:04d}.png';png=z.read(frame['archive_png']);assert sha(png)==p['clean_sha256'] and p['decoded_native_pixels_identical'] and p['all_retained_chunks_byte_identical']
   with Image.open(io.BytesIO(png))as im:im.load();assert im.size==(W,H)and im.mode=='RGB'and sha(im.tobytes())==p['native_pixel_sha256']
   if reused:assert p['native_pixel_sha256']==movie['reused_actual_index203']['decoded_rgb_sha256']
   allrows[i]=(zpath,dict(frame,source_archive_sha256=r0['archive_sha256'],source_archive_receipt_sha256=sha(r.read_bytes()),original_render_plan_sha256=expected_plan))
consume(oldzip,oldreceipt,movie['reused_actual_index203']['original_plan_sha256'],True)
for slot in sorted(root.glob('film-*')):
 a=slot/'safe-archive';r=a/'archive-receipt.json';zpath=a/'native-slot.zip'
 if not r.exists():continue
 consume(zpath,r,sha(data))
assert sorted(allrows)==list(range(N)) and len({m['native_exposure']['source_frame']for _,m in allrows.values()})==N
film=out/'Eucalyptus-Through-the-Humid-Year.mp4';args=['ffmpeg','-v','error','-n','-f','image2pipe','-framerate',str(fps),'-c:v','png','-i','pipe:0','-an','-map_metadata','-1','-threads','2','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-fps_mode','passthrough','-movflags','+faststart',str(film)]
with subprocess.Popen(args,stdin=subprocess.PIPE)as process:
 for i in range(N):
  path,frame=allrows[i]
  with zipfile.ZipFile(path)as z:png=z.read(frame['archive_png']);assert sha(png)==frame['metadata_only_png']['clean_sha256'];process.stdin.write(png)
 process.stdin.close();assert process.wait()==0
pr=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(film)]));ss=pr['streams'];assert len(ss)==1 and ss[0]['codec_type']=='video'and ss[0]['codec_name']=='h264' and ss[0]['width']==W and ss[0]['height']==H and int(ss[0]['nb_read_frames'])==N and ss[0]['avg_frame_rate']==f'{fps}/1';assert abs(float(pr['format']['duration'])-movie['duration_seconds'])<.001
subprocess.run(['ffmpeg','-v','error','-threads','2','-i',str(film),'-f','null','-'],check=True)
receipt=dict(verified_encoded_native_video=True,master_sha256=plan['source']['native_sha256'],plan_sha256=sha(data),film_bytes=film.stat().st_size,film_sha256=sha(film.read_bytes()),rendered_distinct_native_source_indices=N,first_source_frame=movie['frame_map'][0],last_source_frame=movie['frame_map'][-1],unique_clean_png_hashes=len({q['metadata_only_png']['clean_sha256']for _,q in allrows.values()}),duration_seconds=movie['duration_seconds'],source_timeline_seconds=movie['source_timeline_seconds'],fps=fps,resolution=[W,H],native_cpu_denoising='OPENIMAGEDENOISE',film_only_exposure_ev=quality['film_only_exposure_ev'],all_frames_decoded=True,silent=True,no_synthetic_interpolation_or_added_filler=True,original_editable_scene_unchanged=True,temporary_camera_correction_verified_before_and_after_every_native_render=True,reused_original_index203_archive=movie['reused_actual_index203'],artistic_review='Separate actual scout and final contact review; does not certify app runtime or botanical perfection.',source_provenance=plan['provenance'],actual_native_frames=[allrows[i][1]for i in range(N)])
with (out/'film-receipt.json').open('x')as f:json.dump(receipt,f,ensure_ascii=False,indent=2);f.write('\n')
