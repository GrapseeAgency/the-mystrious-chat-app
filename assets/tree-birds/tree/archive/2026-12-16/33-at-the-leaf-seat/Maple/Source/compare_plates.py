"""Measure only unlike pixels on exact before/after native optics."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
R=Path(__file__).resolve().parent.parent;P=R/'Proof'
H=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
def compare(a,b):
 ra,rb=[json.loads(w.with_suffix('.json').read_text())for w in (a,b)]
 if a.parent.name=='Unchanged-Winter':
  C=json.loads((R/'checks'/'published-winter-control.json').read_text())
  for p in (a,a.with_suffix('.json')):
   assert H(p)==C['archived_current_paths'][p.relative_to(R).as_posix()]
  keys=dict(layer='view',scale='ortho')
  ref={k:ra[keys.get(k,k)]for k in ('scene','layer','frame','camera','world','samples','fstop','lens','scale','exposure')}
  assert all(rb[k]==v for k,v in ref.items())and [rb['width'],rb['height']]==ra['resolution'],(ref,rb)
 else:
  assert ra==rb,(a.name,[(k,ra[k],rb[k])for k in ra if ra[k]!=rb[k]])
 a0,b0=[np.asarray(Image.open(w).convert('RGB'),dtype='i2')for w in (a,b)]
 q=np.max(np.abs(a0-b0),axis=2);ys,xs=np.where(q>3)
 bounds=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]if len(xs)else []
 return dict(frame=ra['frame'],camera=ra['camera'],resolution=[a0.shape[1],a0.shape[0]],
     before=a.relative_to(R).as_posix(),after=b.relative_to(R).as_posix(),before_sha256=H(a),after_sha256=H(b),
     exact_optics=True,byte_identical_pixels=not q.any(),mean_abs_rgb=float(np.mean(np.abs(a0-b0))),visible_peak_channel_delta=int(q.max()),number_of_pixels_delta_gt3=len(xs),bounds_gt3=bounds)
close=[compare(a,P/'After'/a.name)for a in sorted((P/'Before').glob('*.png'))]
assert len(close)==4 and sum(q['number_of_pixels_delta_gt3']>50 for q in close)>=3
control=[compare(a,P/'Portrait'/a.name) for a in sorted((P/'Unchanged-Winter').glob('*.png'))]
assert len(control)==1 and control[0]['byte_identical_pixels']
assert len(list((P/'Portrait').glob('*.png')))==3
(R/'checks'/'matched-seats.json').write_text(json.dumps(dict(native_optical_matches=close,identical_bare_winter=control),indent=2,ensure_ascii=False))
print('SEAT MATCHED PLATES',[(k['frame'],k['mean_abs_rgb'],k['number_of_pixels_delta_gt3'])for k in close],control[0]['frame'],flush=True)
