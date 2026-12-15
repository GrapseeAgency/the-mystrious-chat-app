"""Verify the actual archived images and video against the storyboard."""
import hashlib,json,subprocess
from pathlib import Path
from PIL import Image
import numpy as np
d=Path(__file__).resolve().parents[1]
shots=sum(json.loads((d/'storyboard.json').read_text()).values(),[])
f=d/'Magnolia-First-Wood.mp4'
data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))['streams'][0]
assert int(data['nb_frames'])==sum(x['hold'] for x in shots)
assert data['r_frame_rate']=='12/1' and data['width']==560 and data['height']==644
p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(f),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
record=[];digests=set()
for shot in shots:
 f0=d/'renders'/(shot['name']+'.png')
 digest=hashlib.sha256(f0.read_bytes()).hexdigest()
 assert digest not in digests;digests.add(digest)
 image=Image.open(f0).convert('RGB')
 assert image.size==(shot['width'],)*2
 master=np.asarray(image.resize((560,560),Image.Resampling.LANCZOS),dtype='f')
 residual=[]
 for i in range(shot['hold']):
  fbytes=p.stdout.read(560*644*3);frame=np.frombuffer(fbytes,'u1').reshape((644,560,3))[:560]
  residual.append(float(np.mean(np.abs(master-frame))))
 record.append(dict(source=f0.name,frame=shot['at'],hold=shot['hold'],digest=digest,worst_mean_abs_error=max(residual)))
assert p.stdout.read()==b'' and p.wait()==0
bad=max(q['worst_mean_abs_error'] for q in record)
assert bad<11.,bad
phones={}
for f0 in sorted((d/'renders').glob('*-Trained.png')):
 im=Image.open(f0);assert im.mode=='RGBA' and im.size==(752,1482)
 alpha=np.asarray(im)[:,:,3]
 occupied=(alpha>16)
 positions=np.argwhere(occupied)
 phones[f0.stem]=dict(min_yx=positions.min(0).tolist(),max_yx=positions.max(0).tolist(),pixels=int(occupied.sum()),left=int(occupied[:,0].sum()),right=int(occupied[:,-1].sum()),top=int(occupied[0].sum()))
assert len(phones)==8
res=dict(film_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),native_poses=len(record),decoded_frames=int(data['nb_frames']),seconds=float(data['duration']),method='The 560 px square above the caption is compared for every frame to the named native PNG, resized with Lanczos. Samples are held for readability; this is not a continuous or real-time movie. Phone extents read from the raw RGBA at 16/255 alpha. They include any dropped material. The UI composites are illustrative, not on-device.',max_hold_frame_MAE=bad,raw_phones=phones,shots=record)
(d/'evidence.json').write_text(json.dumps(res,indent=2)+'\n')
print('verified',len(record),data['nb_frames'],bad,phones)
