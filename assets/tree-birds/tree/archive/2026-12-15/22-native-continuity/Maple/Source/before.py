"""Exact inherited controls and their matching new cameras, not substitute renders."""
from pathlib import Path
import sys,json,hashlib,shutil
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parent.parent
prior=Path(sys.argv[1])
manifest={r[66:]:r[:64] for r in (prior/'SHA256SUMS').read_text().splitlines()if r.strip()}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p0=json.loads((prior/'checks/sightlines-photos.json').read_text())
p1=json.loads((root/'checks/sightlines-photos.json').read_text())
assert sha(prior/'Maple-Paired-Buds.blend')=='3ee144d5897d1fd6559889ad990ee1f6bfcffb47690cc66e2e05e1812cf19076'
log=dict(baseline_sha256=sha(prior/'Maple-Paired-Buds.blend'),comparisons={})
for item in ['Maple-0001','Maple-0760','Maple-1260','Maple-1801','Study-AO-2772']:
    a=p0[item];b=p1[item]
    assert a['frame']==b['frame'] and a['camera']==b['camera']
    assert np.max(np.abs(np.subtract(a['world'],b['world'])))<.000004
    assert all(abs(a[q]-b[q])<.000005 for q in ('width','height','focus','aperture','lens','sensor','samples','exposure'))
    f='proof/'+item+'.png';old=prior/f;now=root/f
    assert sha(old)==manifest[f]
    before=np.asarray(Image.open(old).convert('RGB'),dtype=np.float64)
    after=np.asarray(Image.open(now).convert('RGB'),dtype=np.float64)
    delta=np.abs(before-after)
    log['comparisons'][item]=dict(previous=a,published_png_sha256=sha(old),current=b,current_png_sha256=sha(now),
        mean_RGB_change_out_of_255=float(delta.mean()),max_RGB_change_out_of_255=int(delta.max()))
    print(item,'mean absolute change',round(float(delta.mean()),4))
(root/'checks/control_frames.json').write_text(json.dumps(log,indent=2))
