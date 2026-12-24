"""Assemble verified Camellia V1f metadata-neutral actual native frames only.
No Blender and no original audio or filler. Native chunk seals can be restored
from exact saved safe archives after ephemeral sandbox reset. No render work.
"""
import argparse,hashlib,json,os,sys,zipfile,subprocess,re
from pathlib import Path
BASE=Path(__file__).resolve().parent
R_SHA='91dde71e4038cfdc56f1cc96fe49ea6481578cc234a7ef648c681da57877111d'
G_SHA='e1c83d7a96108cd32ae4441211a6b71ca85ff0d6d6a527c3c6c11c28a2414626'
def verify_pins():
 assert hashlib.sha256((BASE/'camellia_film_receipts.py').read_bytes()).hexdigest()==R_SHA
 assert hashlib.sha256((BASE/'guard_camellia_film_v1f.py').read_bytes()).hexdigest()==G_SHA
verify_pins();sys.path.insert(0,str(BASE));import camellia_film_receipts as C
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--safe-chunks',required=True);p.add_argument('--output',required=True);p.add_argument('--verify-only',action='store_true');a=p.parse_args()
c=Path(a.safe_chunks);o=Path(a.output);C.need(c.is_dir() and not o.exists() and o.parent.is_dir(),'exact safe chunk directory/fresh output required')
C.need({q.name for q in c.iterdir()}=={'chunk-%02d'%k for k in range(60)},'all 60 and only 60 exact safe chunk directories required')
frames={};chunks=[]
for k in range(60):
 d=c/('chunk-%02d'%k);fs=C.frames_for(k);C.need(d.is_dir() and not d.is_symlink(),'missing safe chunk directory')
 C.need({q.name for q in d.iterdir()}=={'native-complete.json','render-guard-receipt.json','safe-frame-receipt.json',*{'frame-%04d.png'%f for f in fs}},'unexpected saved safe chunk inventory')
 fr,gr,fr_sha,gr_sha=C.native_receipts(k,d/'native-complete.json',d/'render-guard-receipt.json')
 sr,sr_sha=C.safe_json(d/'safe-frame-receipt.json');C.need(sr.get('species')=='camellia-japonica' and sr.get('chunk')==k and sr.get('scene_sha256')==C.SCENE_SHA and sr.get('source_reopen_sha256')==C.REOPEN_SHA and sr.get('accepted_scout_sha256')==C.SCOUT_SHA and sr.get('film_guard_source_sha256')==G_SHA and sr.get('native_frame_receipt_sha256')==fr_sha and sr.get('native_guard_receipt_sha256')==gr_sha and [v['frame'] for v in sr.get('frames',[])]==fs,'safe frame receipt provenance mismatch')
 for orig,row in zip(fr['outputs'],sr['frames']):
  f=row['frame'];q=d/orig['file'];C.need(f not in frames and row['file']==orig['file'] and row['original_native_sha256']==orig['sha256'] and row['original_native_bytes']==orig['size_bytes'] and row.get('decoded_filtered_pixel_stream_identical') is True,'source/neutralized frame binding mismatch')
  C.need(q.is_file() and not q.is_symlink() and q.stat().st_size==row['clean_bytes'],'wrong safe frame size');b=q.read_bytes();C.need(C.h(b)==row['clean_sha256'],'safe frame SHA mismatch')
  back,proof=C.png_neutralized(b);C.need(back==b and not proof['removed_metadata_chunk_types'],'safe frame has remaining metadata')
  for t in ('png_ihdr_sha256','idat_sha256','filtered_pixel_sha256','filtered_pixel_bytes'):C.need(proof[t]==row[t],'stored pixel identity mismatch')
  frames[f]=(q,orig['sha256'],row['clean_sha256'],row['filtered_pixel_sha256'])
 chunks.append(dict(chunk=k,native_frame_receipt_sha256=fr_sha,native_guard_receipt_sha256=gr_sha,safe_frame_receipt_sha256=sr_sha))
C.need(list(sorted(frames))==list(range(1,720,2)) and len(frames)==360,'exact full authored source timeline required')
receipt=dict(species='camellia-japonica',clean_source_sha256=C.SCENE_SHA,reopen_sha256=C.REOPEN_SHA,accepted_scout_sha256=C.SCOUT_SHA,frame_count=360,source_frame_range=[1,719,2],source_scene_fps=32,playback_fps=16,duration_seconds=22.5,raster=[360,640],samples=24,unique_native_png_hashes=len({x[1] for x in frames.values()}),unique_filtered_pixel_hashes=len({x[3] for x in frames.values()}),ordered_native_sha256=C.h(''.join(frames[k][1] for k in sorted(frames)).encode('ascii')),ordered_clean_sha256=C.h(''.join(frames[k][2] for k in sorted(frames)).encode('ascii')),ordered_filtered_pixels_sha256=C.h(''.join(frames[k][3] for k in sorted(frames)).encode('ascii')),chunks=chunks)
if a.verify_only:print(json.dumps(receipt,indent=2));sys.exit(0)
o.mkdir(mode=0o700);links=o/'ordered';links.mkdir(mode=0o700)
for i,f in enumerate(sorted(frames)):os.link(frames[f][0],links/f'{i:04d}.png')
target=o/'Camellia-Winter-Rose-Native-Lifecycle-v1f.mp4'
# No generated audio; 360 actual native frame inputs, H.264 / 16fps; no frame synthesis.
subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-threads','2','-framerate','16','-start_number','0','-i',str(links/'%04d.png'),'-map','0:v:0','-frames:v','360','-an','-c:v','libx264','-threads','2','-crf','18','-pix_fmt','yuv420p','-map_metadata','-1','-movflags','+faststart',str(target)],check=True,timeout=240)
q=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,codec_type,width,height,avg_frame_rate,duration,nb_read_frames','-of','json',str(target)],timeout=120))
C.need(q['streams']==[{'codec_name':'h264','codec_type':'video','width':360,'height':640,'avg_frame_rate':'16/1','duration':'22.500000','nb_read_frames':'360'}],'decoded native silent video identity mismatch')
receipt.update(video_file=target.name,video_bytes=target.stat().st_size,video_sha256=C.fh(target),decoded_stream=q['streams'][0],scope='360 actual guarded native frames, exact filtered pixel source verification, silent full native authored lifecycle; not photographic certification or live app integration')
r=o/'film-receipt.json';r.write_text(json.dumps(receipt,indent=2)+'\n');C.safe_json(r);verify_pins();print('SEALED_CAMELLIA_NATIVE_FILM',C.fh(r),C.fh(target))
