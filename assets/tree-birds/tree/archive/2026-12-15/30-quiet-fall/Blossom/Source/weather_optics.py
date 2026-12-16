"""Validate the same-trajectory native test of selective settled-leaf colour."""
import hashlib,json,sys
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(sys.argv[1]).resolve();verify='--verify' in sys.argv
R=P/'Weather';r=json.loads((R/'registered.json').read_text())
assert r['frame']==1538 and r['source_sha256']==hashlib.sha256((P.parent/r['editable']).read_bytes()).hexdigest()
a=[]
for k in ('simulated-maturity','no-settled-leaf-toning'):
 f=R/(k+'.png');raw=f.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==r['iso_pixel_sha256'][k] and b'tEXtFile\x00' not in raw
 with Image.open(f) as im:
  assert im.size==(488,366)
  a.append(np.asarray(im.convert('RGB'),dtype='f'))
d=a[0]-a[1]
stats=dict(changed_rgb_pixels_over_two_levels=int((np.abs(d).max(2)>2).sum()),
           rgb_rmse=float(np.sqrt(np.mean(d*d))), average_rgb_delta=float(d.mean()))
assert stats['changed_rgb_pixels_over_two_levels']>1000 and stats['rgb_rmse']>1 and stats['average_rgb_delta']<0
out=R/'pixel-difference.json'
if verify:assert json.loads(out.read_text())==stats
else:out.write_text(json.dumps(stats,indent=2))
print('Native settled-leaf tone control',stats)
