"""Verify a baked preview via FFmpeg, optionally with its sequence of Cycles source frames."""
import hashlib,json,subprocess,struct,sys
from pathlib import Path
if len(sys.argv) not in (3,4):
    raise SystemExit("python Source/decode.py Yoshino-A-Flower-Opens.mp4 Motion-readback.json [frames]")
v,dst=map(Path,sys.argv[1:3])
assert v.resolve()!=dst.resolve()
shots=[('cup',f)for f in range(1358,1397)]+[('side',f)for f in range(1362,1392)]+[('heart',f)for f in range(1369,1390)]
samples=[f for camera,f in shots]
a=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,duration,nb_frames,r_frame_rate,pix_fmt,sample_aspect_ratio','-of','json',str(v)])
s=json.loads(a)['streams'][0]
assert s['width']==416 and s['height']==312 and int(s['nb_frames'])==len(samples) and s['r_frame_rate']=='10/1'and abs(float(s['duration'])-len(samples)/10)<1e-6
process=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-xerror','-i',str(v),'-threads','2','-map','0:v','-an','-f','framemd5','-'])
lines=[l for l in process.decode().splitlines()if not l.startswith('#')]
assert len(lines)==len(samples)
s['native_frames']=samples
s['cameras']=[dict(lens='Yoshino | one cup',start=1358,end=1396),dict(lens='Yoshino | from below',start=1362,end=1391),dict(lens='Yoshino | anthers',start=1369,end=1389)]
s['engine']='Blender 4.3.2 Cycles'
s['distinct_decoded_frames']=len(set(l.split(',')[-1].strip()for l in lines))
s['decoded_frames']=len(lines)
assert s['distinct_decoded_frames']==len(samples)
if len(sys.argv)==4:
    f=sorted(Path(sys.argv[-1]).glob('*/*.png'))
    assert [p.stem for p in f]==[f'{tag}-{n:04d}'for tag,n in shots]
    assert all(struct.unpack('>II',p.read_bytes()[16:24])==(416,312)for p in f)
    s['source_frame_count']=len(f)
s['mp4_sha256']=hashlib.sha256(v.read_bytes()).hexdigest()
dst.write_text(json.dumps(s,indent=2))
print({k:v for k,v in s.items()if k!='native_frames'})
