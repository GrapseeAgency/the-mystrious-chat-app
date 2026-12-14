"""Check actual H.264 decoded frames against the independent native frame count."""
import hashlib,json,subprocess,struct,sys,runpy
from pathlib import Path
L=runpy.run_path(str(Path(__file__).with_name('shots.py')))
if len(sys.argv) not in (3,4):
 raise SystemExit("python3 Source/decode.py Proof/Yoshino-Petals-in-Flight.mp4 Proof/Motion-readback.json [scratch/frames]")
v,dst=map(Path,sys.argv[1:3]);assert v.resolve()!=dst.resolve()
spec=L['listings']('movie',L['read']());samples=[f for a,f,w,h,n in spec]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,duration,nb_frames,r_frame_rate,pix_fmt,sample_aspect_ratio','-of','json',str(v)])
s=json.loads(a)['streams'][0]
assert s['width']==448 and s['height']==336 and int(s['nb_frames'])==len(samples) and s['r_frame_rate']=='10/1'and abs(float(s['duration'])-len(samples)/10)<1e-6
assert s['codec_name']=='h264' and s['pix_fmt']=='yuv420p'
process=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-xerror','-i',str(v),'-threads','2','-map','0:v','-an','-f','framemd5','-'])
lines=[l for l in process.decode().splitlines() if not l.startswith('#')]
assert len(lines)==len(samples)
s['native_frames']=samples
s['engine']='Blender 4.3.2 Cycles'
s['decoded_yuv420p_md5']=[l.split(',')[-1].strip()for l in lines]
s['distinct_decoded_frames']=len(set(s['decoded_yuv420p_md5']))
s['decoded_frames']=len(lines)
if len(sys.argv)==4:
 folder=Path(sys.argv[3]);opening=json.loads((folder/'movie.json').read_text());f=sorted(folder.glob('pose-*.png'))
 assert [p.name for p in f]==[f'pose-{i:03d}.png' for i in range(len(samples))]
 assert all(struct.unpack('>II',p.read_bytes()[16:24])==(448,336)for p in f)
 s['source_frame_count']=len(f);s['source']=opening
 assert [x['frame']for x in opening['frames']]==samples
 assert all(p.name==x['file'] and sha(p)==x['sha256'] for p,x in zip(f,opening['frames']))
 assert len({x['sha256']for x in opening['frames']})==len(samples)
s['mp4_sha256']=sha(v)
dst.write_text(json.dumps(s,indent=2))
print({k:v for k,v in s.items()if k not in ('native_frames','source','decoded_yuv420p_md5')})
