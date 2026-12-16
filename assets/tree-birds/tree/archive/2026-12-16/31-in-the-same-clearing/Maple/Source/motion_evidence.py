"""Measure held-camera native image differences without attributing every change to wind."""
from pathlib import Path
from PIL import Image
import json,numpy as np,hashlib
R=Path(__file__).resolve().parent.parent
def audit():
 out={}
 for season in ('spring','summer','autumn','winter'):
  P=sorted((R/'Proof'/('wind-'+season)).glob('*.png'));assert len(P)==8
  Q=[json.loads(p.with_suffix('.json').read_text())for p in P]
  for k in ('world','ortho','lens','view','resolution','samples','exposure'):
   assert all(z[k]==Q[0][k]for z in Q), (season,k)
  ts=[z['frame']for z in Q];assert ts==list(range(ts[0],ts[0]+8))
  a=[np.asarray(Image.open(p).convert('RGB'),dtype='f')for p in P]
  Z=a[0];h,w=Z.shape[:2];r=np.s_[round(h*.365):round(h*.71),round(w*.055):round(w*.945),:]
  dx=[np.abs(i[r]-j[r])for i,j in zip(a,a[1:])]
  out[season]=dict(source_frames=ts,identical_camera_over_direct_poses=True,
      object_region_mean_abs_rgb_changes=[float(j.mean())for j in dx],
      pixel_fraction_above_7_of_255=[float(np.mean(np.max(i,axis=2)>7.))for i in dx],
      image_hashes=[hashlib.sha256(p.read_bytes()).hexdigest()for p in P])
 (R/'checks'/'native-image-motion.json').write_text(json.dumps(dict(poses=out,
  limits='The same native lens and fixed Cycles seed are used. Pixel changes can reflect inherited plant movement, ageing, colour, shadows or another extant native animation. This is not a measurement of a new gust, an app or live video.'),indent=2))
