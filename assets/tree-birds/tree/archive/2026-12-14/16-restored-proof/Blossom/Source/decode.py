"""Verify a baked preview via FFmpeg, optionally with its sequence of Cycles source frames."""
import hashlib,json,subprocess,struct,sys
from pathlib import Path
if len(sys.argv) not in (3,4):
    raise SystemExit("python Source/decode.py Yoshino-Winter-Wood.mp4 Motion-readback.json [frames]")
v,dst=map(Path,sys.argv[1:3])
assert v.resolve()!=dst.resolve()
shots=[('terminal',f)for f in [*range(1567,1607,4),*range(1607,1659),*range(1659,1702,3),1702]]
samples=[f for camera,f in shots]
a=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,duration,nb_frames,r_frame_rate,pix_fmt,sample_aspect_ratio','-of','json',str(v)])
s=json.loads(a)['streams'][0]
assert s['width']==448 and s['height']==336 and int(s['nb_frames'])==len(samples) and s['r_frame_rate']=='10/1'and abs(float(s['duration'])-len(samples)/10)<1e-6
process=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-xerror','-i',str(v),'-threads','2','-map','0:v','-an','-f','framemd5','-'])
lines=[l for l in process.decode().splitlines()if not l.startswith('#')]
assert len(lines)==len(samples)
s['native_frames']=samples
s['cameras']=[dict(lens='Yoshino | winter terminal',start=1567,end=1702)]
s['engine']='Blender 4.3.2 Cycles'
s['decoded_yuv420p_md5']=[l.split(',')[-1].strip()for l in lines]
s['distinct_decoded_frames']=len(set(s['decoded_yuv420p_md5']))
s['decoded_frames']=len(lines)
assert s['distinct_decoded_frames']==len(samples)
if len(sys.argv)==4:
    f=sorted(Path(sys.argv[-1]).glob('*/*.png'))
    assert [p.stem for p in f]==[f'{tag}-{n:04d}'for tag,n in shots]
    assert all(struct.unpack('>II',p.read_bytes()[16:24])==(448,336)for p in f)
    s['source_frame_count']=len(f)
    s['projection']=json.loads((Path(sys.argv[3])/'lens.json').read_text())
    assert [x['frame']for x in s['projection']]==samples
    s['source_png_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in f}
    assert len(set(s['source_png_sha256'].values()))==len(samples)
s['mp4_sha256']=hashlib.sha256(v.read_bytes()).hexdigest()
dst.write_text(json.dumps(s,indent=2))
print({k:v for k,v in s.items()if k not in ('native_frames','source_png_sha256','decoded_yuv420p_md5','projection')})
