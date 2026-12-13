"""Verify a baked preview via FFmpeg, optionally with its sequence of Cycles source frames."""
import hashlib,json,subprocess,struct,sys
from pathlib import Path
if len(sys.argv) not in (3,4):
    raise SystemExit("python Source/decode.py Yoshino-Late-Light.mp4 Motion-readback.json [frames]")
v,dst=map(Path,sys.argv[1:3])
assert v.resolve()!=dst.resolve()
samples=[*range(1,385,6),*range(385,425,8),*range(425,481,4),*range(481,553,8),*range(553,601,4),*range(601,761,8),760]
a=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,duration,nb_frames,r_frame_rate,pix_fmt,sample_aspect_ratio','-of','json',str(v)])
s=json.loads(a)['streams'][0]
assert s['width']==350 and s['height']==420 and int(s['nb_frames'])==len(samples) and s['r_frame_rate']=='12/1'and abs(float(s['duration'])-len(samples)/12)<1e-6
process=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-xerror','-i',str(v),'-threads','2','-map','0:v','-an','-f','framemd5','-'])
lines=[l for l in process.decode().splitlines()if not l.startswith('#')]
assert len(lines)==len(samples)
s['native_frames']=samples
s['camera']='Yoshino | growing leader'
s['engine']='Blender 4.3.2 Cycles'
s['distinct_decoded_frames']=len(set(l.split(',')[-1].strip()for l in lines))
s['decoded_frames']=len(lines)
assert s['distinct_decoded_frames']==len(samples)
if len(sys.argv)==4:
    f=sorted(Path(sys.argv[-1]).glob('*.png'))
    assert len(f)==len(samples) and [int(p.stem.split('-')[1])for p in f]==samples
    assert all(struct.unpack('>II',p.read_bytes()[16:24])==(350,420)for p in f)
    s['source_frame_count']=len(f)
s['mp4_sha256']=hashlib.sha256(v.read_bytes()).hexdigest()
dst.write_text(json.dumps(s,indent=2))
print({k:v for k,v in s.items()if k!='native_frames'})
