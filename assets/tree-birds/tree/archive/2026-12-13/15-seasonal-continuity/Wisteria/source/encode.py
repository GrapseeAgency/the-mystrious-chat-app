"""Lossless-frame integrity and decode check; FFmpeg encodes the native PNGs in order."""
import numpy as np
from pathlib import Path
import hashlib,sys,subprocess,json
from PIL import Image
p=Path(sys.argv[1]);close=len(sys.argv)>2 and sys.argv[2]=='close'
clip=Path('Hikari-Bark-to-Bloom.mp4' if close else 'Hikari-Finding-Daylight.mp4')
schedule='close.txt' if close else 'pacing.txt'
width,height,fps=(384,512,10) if close else (608,448,15)
specs=[list(map(int,z.split(':'))) for z in (Path(__file__).parent/schedule).read_text().splitlines() if z]
frames=[(f,cam) for cam,a,b,c,n in specs for f in range(a,b+1,c)]
files=sorted(p.glob('Hikari-*.png'))
assert [int(z.stem[-4:]) for z in files]==[f for f,c in frames]
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert len({h(file) for file in files})==len(files)
settings={f:n for cam,a,b,c,n in specs for f in range(a,b+1,c)}
avgdelta=[];prev=None;proof=[]
for file,(f,cam) in zip(files,frames):
 with Image.open(file) as im:
  assert im.size==(width,height)
  assert int(im.info['Frame'])==f and im.info['Camera'].startswith(str(cam)+' ')
  assert im.info['Scene'].startswith('Hikari ') and int(im.info['cycles.ViewLayer.samples'])==settings[f]
  data=np.array(im.convert('RGB'),dtype='int16')
 assert data.std()>3,f
 if prev is not None:avgdelta.append(float(abs(data-prev).mean()))
 prev=data;proof.append({'frame':f,'camera':cam,'samples':settings[f],'png_sha256':h(file),'native_rgb_sha256':hashlib.sha256(data.astype('uint8').tobytes()).hexdigest()})
subprocess.run(['ffmpeg','-loglevel','error','-framerate',str(fps),'-pattern_type','glob','-i',str(p/'Hikari-*.png'),'-vf','format=yuv420p','-c:v','libx264','-threads','2','-preset','medium','-crf','13','-movflags','+faststart','-an','-y',str(clip)],check=True)
# Compare decoded pixels with the matching source frame, not only the duration.
cmd=['ffmpeg','-v','error','-xerror','-threads','2','-i',str(clip),'-f','rawvideo','-pix_fmt','rgb24','-threads','1','-']
with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
 for obj,f in zip(proof,files):
  rgb=proc.stdout.read(width*height*3)
  assert len(rgb)==width*height*3
  obj['decoded_rgb_sha256']=hashlib.sha256(rgb).hexdigest()
  with Image.open(f) as src:
   native=np.array(src.convert('RGB'),dtype=np.int16)
  decoded=np.frombuffer(rgb,dtype=np.uint8).reshape(height,width,3)
  obj['decoded_mae_8bit']=round(float(np.abs(native-decoded).mean()),5)
 assert proc.stdout.read(1)==b'' and proc.wait()==0
maxerr=max(o['decoded_mae_8bit'] for o in proof)
assert maxerr<10,maxerr
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_frames','-of','json',str(clip)]))['streams'][0]
assert int(probe['nb_frames'])==len(files) and probe['r_frame_rate']==str(fps)+'/1'
report={'preview':probe,'master_sha256':h(Path('Wisteria-Hikari.blend')),'movie_sha256':h(clip),'distinct_source_pngs':len(files),'distinct_native_rgb':len({o['native_rgb_sha256']for o in proof}),'distinct_decoded_rgb':len({o['decoded_rgb_sha256']for o in proof}),'largest_perframe_mean_absolute_rgb_error_in_8bit_decode':maxerr,'minimum_adjacent_mean_rgb_change_8bit':min(avgdelta),'camera_start_end_step_samples':specs,'frames':proof}
Path('close-check.json' if close else 'movie-check.json').write_text(json.dumps(report,indent=2))
print(probe)
