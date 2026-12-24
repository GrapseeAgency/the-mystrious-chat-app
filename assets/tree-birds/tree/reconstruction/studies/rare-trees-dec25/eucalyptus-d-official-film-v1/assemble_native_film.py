"""Accept exactly the ordered official native sample archives, no synthetic frames, no hold fill or audio."""
import hashlib,json,sys,zipfile,subprocess,io,os
from pathlib import Path
from PIL import Image
P,root,out=map(Path,sys.argv[1:]);data=P.read_bytes();plan=json.loads(data);quality=plan['settings'];movie=plan['film'];sha=lambda b:hashlib.sha256(b).hexdigest();N=movie['native_exposure_count'];fps=movie['fps'];W,H=quality['width'],quality['height'];allrows={}
assert out.is_dir() and not(out/'Eucalyptus-Through-the-Humid-Year.mp4').exists() and not(out/'film-receipt.json').exists()
for slot in sorted(root.glob('film-*')):
 a=slot/'safe-archive';r=a/'archive-receipt.json';zpath=a/'native-slot.zip'
 if not r.exists():continue
 r0=json.loads(r.read_text());archive=zpath.read_bytes();assert len(archive)==r0['archive_bytes']and sha(archive)==r0['archive_sha256'] and r0['plan_sha256']==sha(data)and r0['source_clean_sha256']==plan['source']['native_sha256'] and r0['mode']=='film'
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  mf=z.read('archive-manifest.json');assert sha(mf)==r0['archive_manifest_sha256'];assert z.testzip()is None;m=json.loads(mf);h=m['header'];assert m['all_native_pixels_bitexact'] and m['metadata_safe'] and h['denoising']=='OPENIMAGEDENOISE CPU' and h['samples']==quality['cycles_samples']and h['film_only_exposure_ev']==quality['film_only_exposure_ev'] and h['official_binary_sha256']==plan['official_runtime']['binary_sha256']and h['plan_sha256']==sha(data)
  assert m['footer']['complete'] and m['footer']['source_unchanged'] and m['footer']['exposures']==len(m['frames'])==r0['count']
  for frame in m['frames']:
   v=frame['native_exposure'];p=frame['metadata_only_png'];i=v['index'];assert isinstance(i,int)and 0<=i<N and i not in allrows and v['source_frame']==movie['frame_map'][i] and v['real_native_pose'] and not v['synthetic_interpolation']and not v['added_static_filler']
   assert frame['archive_png']==f'frames/frame-{i:04d}.png';png=z.read(frame['archive_png']);assert sha(png)==p['clean_sha256'] and p['decoded_native_pixels_identical'] and p['all_retained_chunks_byte_identical']
   with Image.open(io.BytesIO(png))as im:im.load();assert im.size==(W,H)and im.mode=='RGB'and sha(im.tobytes())==p['native_pixel_sha256']
   allrows[i]=(zpath,frame)
assert sorted(allrows)==list(range(N)) and len({m['native_exposure']['source_frame']for _,m in allrows.values()})==N
film=out/'Eucalyptus-Through-the-Humid-Year.mp4';args=['ffmpeg','-v','error','-n','-f','image2pipe','-framerate',str(fps),'-c:v','png','-i','pipe:0','-an','-map_metadata','-1','-threads','2','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-fps_mode','passthrough','-movflags','+faststart',str(film)]
with subprocess.Popen(args,stdin=subprocess.PIPE)as process:
 for i in range(N):
  path,frame=allrows[i]
  with zipfile.ZipFile(path)as z:png=z.read(frame['archive_png']);assert sha(png)==frame['metadata_only_png']['clean_sha256'];process.stdin.write(png)
 process.stdin.close();assert process.wait()==0
pr=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(film)]));ss=pr['streams'];assert len(ss)==1 and ss[0]['codec_type']=='video'and ss[0]['codec_name']=='h264' and ss[0]['width']==W and ss[0]['height']==H and int(ss[0]['nb_read_frames'])==N and ss[0]['avg_frame_rate']==f'{fps}/1';assert abs(float(pr['format']['duration'])-movie['duration_seconds'])<.001
subprocess.run(['ffmpeg','-v','error','-threads','2','-i',str(film),'-f','null','-'],check=True)
receipt=dict(verified_encoded_native_video=True,master_sha256=plan['source']['native_sha256'],plan_sha256=sha(data),film_bytes=film.stat().st_size,film_sha256=sha(film.read_bytes()),rendered_distinct_native_source_indices=N,first_source_frame=movie['frame_map'][0],last_source_frame=movie['frame_map'][-1],unique_clean_png_hashes=len({q['metadata_only_png']['clean_sha256']for _,q in allrows.values()}),duration_seconds=movie['duration_seconds'],source_timeline_seconds=movie['source_timeline_seconds'],fps=fps,resolution=[W,H],native_cpu_denoising='OPENIMAGEDENOISE',film_only_exposure_ev=quality['film_only_exposure_ev'],all_frames_decoded=True,silent=True,no_synthetic_interpolation_or_added_filler=True,full_profile_camera_unchanged=True,artistic_review='Separate actual scout and final contact review; does not certify app runtime or botanical perfection.',source_provenance=plan['provenance'],actual_native_frames=[allrows[i][1]for i in range(N)])
with (out/'film-receipt.json').open('x')as f:json.dump(receipt,f,ensure_ascii=False,indent=2);f.write('\n')
