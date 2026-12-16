"""Registered same-native-camera comparisons for fall, winter, and return."""
from pathlib import Path
import numpy as np,sys,json
from PIL import Image
P=Path(sys.argv[1]);verify='--verify'in sys.argv
def rows(n):
 d=P/n;q=json.loads((d/(n+'.json')).read_text())
 return {(r['view'],r['frame']):(d/r['file'],r)for r in q['frames']}
def pix(p):
 with Image.open(p)as img:return np.asarray(img.convert('RGB'),dtype='f')
report=[]
for old,new in [('old-wall','whole'),('old-phone','phone'),('old-floor','floor'),('old-detail','detail')]:
 x=rows(old);y=rows(new)
 for key,(p,a) in sorted(x.items()):
  q,b=y[key];assert all(a[k]==b[k]for k in ('camera','optics','width','height','samples')),(key,'optics')
  d=pix(q)-pix(p)
  report.append(dict(camera=key[0],frame=key[1],before=str(p.relative_to(P)),after=str(q.relative_to(P)),
    rgb_rmse=float(np.sqrt(np.mean(d*d))),changed_rgb=int((np.abs(d).max(2)>2).sum())))
by={(x['camera'],x['frame']):x for x in report}
assert len(by)==22
assert all(x['rgb_rmse']==0. for x in report if x['frame']<1549)
assert all(by[(v,1567)]['rgb_rmse']>.15 and by[(v,1623)]['rgb_rmse']>.15 for v in ('wall','phone','ground','litter'))
o=P/'Optics.json';x=dict(pairs=report,native_matched_lens_scope='Camera matrix, focus/lens, dimensions and samples matched. Pixel differences reflect litter and shadows. Identical before the transfer, so early growth and the established autumn trees remain unchanged.')
if verify:assert json.loads(o.read_text())==x
else:o.write_text(json.dumps(x,indent=2,ensure_ascii=False))
print('PASS registered early-controls, winter and renewed spring',len(report))
