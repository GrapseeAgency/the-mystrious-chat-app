"""Check native paired motion frames, then encode an optional separate proof."""
from pathlib import Path
import hashlib,json,subprocess,sys
from PIL import Image
import numpy as np
R=Path(sys.argv[1]);W=R/'Hirari-Release-Paired.mp4';fps=6
F0=sorted(R.glob('Sawa-Release-*.png'));F1=sorted(R.glob('Hirari-Release-*.png'))
assert len(F0)==len(F1)>=8
def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rgb(p):
 with Image.open(p)as i:
  assert i.size==(680,560)and i.info.get('File','')==''
  assert i.info['Camera'].startswith('91 ')and i.info['cycles.ViewLayer.samples']=='12'
  return np.array(i.convert('RGB'),dtype='uint8'),i.info
sc=[]
for a,b in zip(F0,F1):
 x,u=rgb(a);y,v=rgb(b)
 assert a.name[-8:]==b.name[-8:] and u['Frame']==v['Frame'] and u['Camera']==v['Camera']
 assert u['Scene'].startswith('Sawa ')and v['Scene'].startswith('Hirari ')and x.std()>4 and y.std()>4
 sc.append({'frame':int(u['Frame']),'before_png':H(a),'after_png':H(b),'before_rgb':hashlib.sha256(x.tobytes()).hexdigest(),'after_rgb':hashlib.sha256(y.tobytes()).hexdigest(),
   'distinguishable_pixels_at_delta20':int((np.abs(x.astype('int16')-y.astype('int16')).max(2)>=20).sum())})
assert len({r['before_rgb']for r in sc})==len({r['after_rgb']for r in sc})==len(sc)
assert max(i['distinguishable_pixels_at_delta20']for i in sc)>100
subprocess.run(['ffmpeg','-loglevel','error','-framerate',str(fps),'-pattern_type','glob','-i',str(R/'Sawa-Release-*.png'),
  '-framerate',str(fps),'-pattern_type','glob','-i',str(R/'Hirari-Release-*.png'),'-filter_complex','hstack=inputs=2,format=yuv420p',
  '-c:v','libx264','-threads','2','-preset','medium','-crf','14','-movflags','+faststart','-an','-y',str(W)],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_frames','-of','json',str(W)]))['streams'][0]
assert int(probe['nb_frames'])==len(sc) and probe['width']==1360 and probe['height']==560
d=[]
cmd=['ffmpeg','-loglevel','error','-xerror','-threads','2','-i',str(W),'-f','rawvideo','-pix_fmt','rgb24','-threads','1','-']
with subprocess.Popen(cmd,stdout=subprocess.PIPE)as p:
 for row,a,b in zip(sc,F0,F1):
  raw=p.stdout.read(1360*560*3);assert len(raw)==1360*560*3
  x=np.frombuffer(raw,dtype='uint8').reshape(560,1360,3).astype('int16')
  before,_=rgb(a);after,_=rgb(b)
  e0=float(np.abs(x[:,:680]-before).mean());e1=float(np.abs(x[:,680:]-after).mean())
  assert max(e0,e1)<9.
  d.append(hashlib.sha256(raw).hexdigest())
  row['mae_before_after_decode']=[e0,e1]
 assert p.stdout.read(1)==b''and p.wait()==0
assert len(set(d))==len(sc)
(R/'preview-receipt.json').write_text(json.dumps({'film':probe,'sha256':H(W),'distinct_native_pose_pairs':len(sc),'distinct_decoded_frames':len(set(d)),
    'frames':sc,'scope':'Temporary side-by-side native optical inspection of the same existing wood and selected falling flower. Sawa on left, Hirari on right. Does not represent frame-accurate app timing.'},indent=2)+'\n')
print(probe,'SHA',H(W),flush=True)
