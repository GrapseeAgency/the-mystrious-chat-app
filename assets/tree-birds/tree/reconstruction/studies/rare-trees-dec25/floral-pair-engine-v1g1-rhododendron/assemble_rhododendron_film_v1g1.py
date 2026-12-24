"""Assemble 360 actual source samples: 359 new real native renders and exact accepted f407.
No Blender execution, no filler or interpolation, no audio. Raw pixels are not edited.
"""
import argparse,hashlib,json,os,sys,subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parent
R_SHA='a824f09602a16905cca5fb37acfab62570a46375f9e1875a0396eecbff1529ae'
G_SHA='962148bde1c98ffcb034f37c19647ec38cfe1cff73ad2e34d5ea10d77b1b1e27'
def verify_pins():
 assert hashlib.sha256((BASE/'rhododendron_film_receipts.py').read_bytes()).hexdigest()==R_SHA
 assert hashlib.sha256((BASE/'guard_rhododendron_film_v1g1.py').read_bytes()).hexdigest()==G_SHA
verify_pins();sys.path.insert(0,str(BASE));import rhododendron_film_receipts as C
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--safe-chunks',required=True);p.add_argument('--output',required=True);p.add_argument('--verify-only',action='store_true');a=p.parse_args();c=Path(a.safe_chunks);o=Path(a.output)
C.need(c.is_dir() and not o.exists() and o.parent.is_dir() and {q.name for q in c.iterdir()}=={'chunk-%02d'%k for k in range(60)},'all 60 exact safe timeline shards and fresh output required')
frames={};chunks=[]
for k in range(60):
 rows,proof=C.safe_chunk(k,c/('chunk-%02d'%k));C.need(not (set(rows)&set(frames)),'duplicate actual source sample index');frames.update(rows);chunks.append(proof)
C.need(sorted(frames)==list(range(1,720,2)) and len(frames)==360,'all 360 actual unique source sample positions required')
reused=[f for f,v in frames.items() if v[4]=='accepted_exact_native_peak_scout_reused'];C.need(reused==[407] and frames[407][1]==C.SCOUT_FRAME_SHA and frames[407][2]==C.SCOUT_SAFE_SHA and sum(v[4]=='new_native_film_render' for v in frames.values())==359,'wrong actual peak reuse provenance or newly rendered count')
receipt=dict(species='rhododendron-arboreum',clean_source_sha256=C.SCENE_SHA,reopen_sha256=C.REOPEN_SHA,accepted_scout_sha256=C.SCOUT_SHA,accepted_scout_safe_receipt_sha256=C.SCOUT_SAFE_RECEIPT_SHA,frame_count=360,newly_rendered_frame_count=359,reused_actual_native_scout_frame=407,reused_native_scout_sha256=C.SCOUT_FRAME_SHA,source_frame_range=[1,719,2],source_scene_fps=32,playback_fps=16,duration_seconds=22.5,raster=[360,640],samples=24,unique_native_png_hashes=len({x[1] for x in frames.values()}),unique_filtered_pixel_hashes=len({x[3] for x in frames.values()}),ordered_native_sha256=C.h(''.join(frames[k][1] for k in sorted(frames)).encode('ascii')),ordered_clean_sha256=C.h(''.join(frames[k][2] for k in sorted(frames)).encode('ascii')),ordered_filtered_pixels_sha256=C.h(''.join(frames[k][3] for k in sorted(frames)).encode('ascii')),chunks=chunks)
if a.verify_only:print(json.dumps(receipt,indent=2));sys.exit(0)
o.mkdir(mode=0o700);links=o/'ordered';links.mkdir(mode=0o700)
for i,f in enumerate(sorted(frames)):os.link(frames[f][0],links/f'{i:04d}.png')
target=o/'Rhododendron-Crimson-Corymb-Native-Lifecycle-v1g1.mp4'
subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-threads','2','-framerate','16','-start_number','0','-i',str(links/'%04d.png'),'-map','0:v:0','-frames:v','360','-an','-c:v','libx264','-threads','2','-crf','18','-pix_fmt','yuv420p','-map_metadata','-1','-movflags','+faststart',str(target)],check=True,timeout=240)
z=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,codec_type,width,height,avg_frame_rate,duration,nb_read_frames','-of','json',str(target)],timeout=120));C.need(z['streams']==[{'codec_name':'h264','codec_type':'video','width':360,'height':640,'avg_frame_rate':'16/1','duration':'22.500000','nb_read_frames':'360'}],'decoded native silent video identity mismatch')
receipt.update(video_file=target.name,video_bytes=target.stat().st_size,video_sha256=C.fh(target),decoded_stream=z['streams'][0],scope='360 actual guarded authored source samples; exact accepted native f407 is not rerendered or filler; silent full native lifecycle, no photographic or app certification')
r=o/'film-receipt.json';r.write_text(json.dumps(receipt,indent=2)+'\n');C.safe_json(r);verify_pins();print('SEALED_RHODODENDRON_NATIVE_FILM',C.fh(r),C.fh(target))
