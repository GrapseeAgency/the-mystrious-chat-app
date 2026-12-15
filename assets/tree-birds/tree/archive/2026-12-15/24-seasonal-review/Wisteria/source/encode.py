"""Validate the actual linked review frames and encode them without creating
new timesteps or treating intentionally revisited source states as new poses."""
from pathlib import Path
from PIL import Image
import hashlib,sys,subprocess,json,numpy as np
d=Path(sys.argv[1]);assert d.is_dir()
src=Path(__file__).parent
shots=list(map(int,(src/'seasons.txt').read_text().split()))
assert shots==sorted(set(shots))and len(shots)==50
missing=set(shots)-{int(p.stem[-4:])for p in d.glob('calendar-*.png')}
assert not missing,sorted(missing)
# Image2 pipe preserves the exact declared sequence, even if resume files
# unrelated to the film exist in the same proof workspace.
movie=Path('Hibiki-Three-Turns.mp4'); out=Path('review-film.json')
N=(384,683);W,H=N;fps=8
def h(x):return hashlib.sha256(x.read_bytes()).hexdigest()
records=[]
files=[d/('calendar-%04d.png'%f)for f in shots]
for f,p in zip(shots,files):
 with Image.open(p)as q:
  x=np.asarray(q.convert('RGB'))
  assert q.format=='PNG' and q.size==N
  assert q.info.get('File','')==''
  assert q.info['Scene']=='Hibiki | Cutting and three turns' and int(q.info['Frame'])==f and q.info['Camera']=='<none>'
  assert x.std()>4.5,(f,x.std())
  rec=dict(frame=f,png_sha256=h(p),native_rgb_sha256=hashlib.sha256(x.tobytes()).hexdigest(),rgb_mean=[float(v) for v in x.mean((0,1))])
  records.append(rec)
# Output needs even height for ordinary phone H.264. Pad one bottom row,
# preserving every rendered source pixel and never cropping the plant.
args=['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate',str(fps),'-vcodec','png','-i','-',
      '-vf','pad=384:684:0:0:color=0xd0d0cc,format=yuv420p','-an','-c:v','libx264','-preset','medium','-threads','2','-crf','13','-movflags','+faststart',str(movie)]
with subprocess.Popen(args,stdin=subprocess.PIPE)as p:
 for frame in files:p.stdin.write(frame.read_bytes())
 p.stdin.close();assert p.wait()==0
cmd=['ffmpeg','-v','error','-xerror','-threads','2','-i',str(movie),'-f','rawvideo','-pix_fmt','rgb24','-threads','1','-']
with subprocess.Popen(cmd,stdout=subprocess.PIPE)as p:
 for i,(rec,frame) in enumerate(zip(records,files)):
  b=p.stdout.read(W*(H+1)*3)
  assert len(b)==W*(H+1)*3
  decoded=np.frombuffer(b,dtype=np.uint8).reshape((H+1,W,3))
  with Image.open(frame)as source:original=np.array(source.convert('RGB'),dtype=np.int16)
  rec['decoded_rgb_sha256']=hashlib.sha256(b).hexdigest()
  rec['decode_mae_8bit']=float(np.abs(original-decoded[:H].astype('int16')).mean())
 assert p.stdout.read(1)==b'' and p.wait()==0
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_frames','-of','json',str(movie)]))['streams'][0]
assert int(probe['nb_frames'])==len(records) and probe['r_frame_rate']=='8/1'
assert max(v['decode_mae_8bit']for v in records)<9.0
result=dict(master_sha256=h(Path('Wisteria-Hibiki.blend')),film_sha256=h(movie),stream=probe,frames=records,
  distinct_native=len({r['native_rgb_sha256']for r in records}), distinct_decoded=len({r['decoded_rgb_sha256']for r in records}),
  scope='50 sampled frame outputs from the saved native Blender review calendar. One black-free neutral row was padded at the bottom for H.264 dimensions; no rendered content cropped or interpolated. The calendar intentionally revisits adult source ranges.')
out.write_text(json.dumps(result,indent=2)+'\n')
print(probe,result['distinct_native'],result['distinct_decoded'],flush=True)
