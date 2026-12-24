"""Verify complete actual native frame receipts, then optionally assemble silent MP4.
No native rendering. Operation only after explicit parent slot coordination.
"""
import sys,argparse,json,hashlib,struct,subprocess,os
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--chunks',required=True);p.add_argument('--sha256',required=True)
p.add_argument('--output',required=True);p.add_argument('--verify-only',action='store_true');a=p.parse_args()
d=Path(a.chunks);out=Path(a.output);pins=sorted(d.glob('*/complete.json'));frames={};sample_set=set();species=set()
assert len(pins)==60,"Require exactly 60 complete six-frame receipts"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for j in pins:
 x=json.loads(j.read_text());assert x['scene_sha256']==a.sha256 and x['camera']=="Main fixed root portrait"
 assert x['width']==360 and x['height']==640 and len(x['outputs'])==6
 sample_set.add(x['samples']);species.add(x['species'])
 for f in x['outputs']:
  i=f['frame'];q=j.parent/f['file']
  assert i not in frames and q.is_file() and q.name==f"frame-{i:04d}.png" and q.stat().st_size==f['size_bytes'] and sha(q)==f['sha256']
  with q.open('rb') as h:hdr=h.read(24)
  assert hdr[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>2I',hdr[16:24])==(360,640)
  frames[i]=(q,f['sha256'])
assert sorted(frames)==list(range(1,720,2));assert len(sample_set)==1 and len(species)==1
receipt=dict(scene_sha256=a.sha256,species=next(iter(species)),samples=next(iter(sample_set)),input_frames=len(frames),unique_png_hashes=len(set(v[1] for v in frames.values())),source_frame_range=[1,719,2],fps=16,duration_s=22.5,raster=[360,640],input_ordered_sha256=hashlib.sha256(''.join(frames[i][1] for i in sorted(frames)).encode('ascii')).hexdigest())
if a.verify_only:print(json.dumps(receipt,indent=2));sys.exit(0)
out.mkdir(parents=True,exist_ok=False)
links=out/'ordered';links.mkdir()
for i,f in enumerate(sorted(frames)):os.link(frames[f][0],links/f'{i:04d}.png')
target=out/'Native-Lifecycle.mp4'
subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-threads','2','-framerate','16','-start_number','0','-i',str(links/'%04d.png'),'-frames:v','360','-an','-c:v','libx264','-threads','2','-pix_fmt','yuv420p','-map_metadata','-1','-movflags','+faststart',str(target)],check=True,timeout=240)
q=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,avg_frame_rate,duration,nb_read_frames','-of','json',str(target)],timeout=120))
assert q['streams']==[{'codec_name':'h264','width':360,'height':640,'avg_frame_rate':'16/1','duration':'22.500000','nb_read_frames':'360'}]
receipt.update(dict(video_sha256=sha(target),video_bytes=target.stat().st_size,decoded_stream=q['streams'][0],scope="actual native whole authored timeline, no interpolated frames; not app integration or photographic certification"))
(out/'film-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print("SEALED_NATIVE_LIFECYCLE",json.dumps(receipt))
