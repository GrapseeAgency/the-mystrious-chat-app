"""Decode all original frames and the encoded copy. No raster processing."""
from pathlib import Path
import hashlib,json,subprocess,sys,struct
frames,movie,out=map(Path,sys.argv[1:])
timeline=json.loads((frames/'timeline.json').read_text())
def decoded(path):
    data=subprocess.check_output(['ffmpeg','-loglevel','error','-xerror','-threads','2','-i',str(path),'-map','0:v:0','-f','framemd5','-'],text=True)
    return [x.split(',')[-1].strip() for x in data.splitlines() if x and not x.startswith('#')]
def filehash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
width,height,count=(390,844,48) if len(timeline)==48 else (548,416,144)
assert len(timeline)==count and all(b>a for a,b in zip(timeline,timeline[1:]))
raw=decoded(frames/'maple-%03d.png')
compressed=decoded(movie)
assert len(raw)==len(set(raw))==len(compressed)==len(set(compressed))==len(timeline)
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,nb_frames,duration,avg_frame_rate','-of','json',str(movie)],text=True))['streams'][0]
assert meta['width']==width and meta['height']==height and meta['avg_frame_rate']=='24/1'
assert int(meta['nb_frames'])==len(timeline)
receipt=[]
for i,t in enumerate(timeline):
    image=frames/('maple-%03d.png'%i)
    with image.open('rb') as f:
        b=f.read(24)
        assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==(width,height)
    receipt.append(dict(index=i,blender_frame=t,source_png_sha256=filehash(image),encoded_frame_decoded_md5=compressed[i]))
results=dict(movie_sha256=filehash(movie),metadata=meta,unique_decoded_source_frames=len(set(raw)),unique_decoded_movie_frames=len(set(compressed)),frames=receipt)
out.write_text(json.dumps(results,indent=2))
print(json.dumps({k:v for k,v in results.items() if k!='frames'}))
