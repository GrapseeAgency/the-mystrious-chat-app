"""Independently verify complete native exposure manifests and encode only those real PNGs; no animation interpolation or audio."""
import hashlib,json,sys,subprocess,io,os
from pathlib import Path
from PIL import Image
P,key,parts,out=sys.argv[1:];P=Path(P);parts=Path(parts);out=Path(out)
assert out.is_dir()and not (out/'native-lifecycle.mp4').exists() and not(out/'film-receipt.json').exists()
sha=lambda b:hashlib.sha256(b).hexdigest();plan_data=P.read_bytes();plan=json.loads(plan_data);spec=plan['species'][key];settings=plan['plans']['full'];frames=settings['frames'];fps=settings['fps'];W,H=settings['width'],settings['height'];all_rows={}
for batch in sorted(parts.glob('full-*')):
 if not(batch/'part.complete').is_file():continue
 rows=[json.loads(z)for z in (batch/'native-exposures.jsonl').read_text().splitlines()];h,*rr,tail=rows
 assert h['kind']=='header'and h['species']==key and h['mode']=='full'and h['plan_sha']==sha(plan_data)and h['native_clean_sha']==spec['native_clean_sha']and h['width']==W and h['height']==H and h['samples']==settings['cycles_samples']
 assert tail['kind']=='footer' and tail['complete'] and tail['source_unchanged'] and tail['frame_count']==len(rr)==h['end_exclusive']-h['start']
 assert (batch/'part.complete').read_text().strip()==sha((batch/'native-exposures.jsonl').read_bytes())
 for r in rr:
  i=r['index'];assert r['kind']=='exposure' and i not in all_rows and 0<=i<len(frames)
  assert all(r[k]==frames[i][k]for k in ('source_frame','source_subframe_numerator','source_subframe_denominator'))
  assert r['filename']==f'exposure_{i:04d}.png';img=batch/r['filename'];assert img.is_file()and not img.is_symlink();b=img.read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256']
  with Image.open(io.BytesIO(b)) as z:assert z.size==(W,H) and z.format=='PNG';z.verify()
  all_rows[i]=(r,img)
assert sorted(all_rows)==list(range(len(frames)))
film=out/'native-lifecycle.mp4';cmd=['ffmpeg','-v','error','-n','-f','image2pipe','-framerate',str(fps),'-c:v','png','-i','pipe:0','-an','-map_metadata','-1','-threads','2','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-fps_mode','passthrough','-movflags','+faststart',str(film)]
# Pipe the exact ordered images without extra transcodes, repeated hold frames, concat timestamp approximations or interpolation.
with subprocess.Popen(cmd,stdin=subprocess.PIPE)as proc:
 for i in range(len(frames)):
  r,img=all_rows[i];b=img.read_bytes();assert sha(b)==r['sha256'];proc.stdin.write(b)
 proc.stdin.close();assert proc.wait()==0
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(film)]));ss=probe['streams'];assert len(ss)==1 and ss[0]['codec_type']=='video' and ss[0]['width']==W and ss[0]['height']==H and int(ss[0]['nb_read_frames'])==len(frames) and ss[0]['avg_frame_rate']==f'{fps}/1'
assert abs(float(probe['format']['duration'])-len(frames)/fps)<.001
subprocess.run(['ffmpeg','-v','error','-threads','2','-i',str(film),'-f','null','-'],check=True)
R=dict(verified_encoded_video=True,source_native_clean_sha=spec['native_clean_sha'],plan_sha=sha(plan_data),species=key,film_bytes=film.stat().st_size,film_sha256=sha(film.read_bytes()),native_exposures=len(frames),unique_native_pngs=len({r['sha256']for r,_ in all_rows.values()}),duration_seconds=len(frames)/fps,resolution=[W,H],fps=fps,decoded_all_frames=True,silent=True,no_interpolation_or_artificial_hold=True,visual_review='Pending independent contact sheet/artistic review; frame count/decode do not certify realism',exposure_receipts=[all_rows[i][0]for i in range(len(frames))])
with(out/'film-receipt.json').open('x')as f:json.dump(R,f,indent=2);f.write('\n')
