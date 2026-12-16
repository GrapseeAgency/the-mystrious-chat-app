"""Registered image comparison: record actual changes and late-season controls."""
from pathlib import Path
import json,math,sys
from PIL import Image
import numpy as np
proof=Path(sys.argv[1]).resolve()
def manifest(root,q):
    return {(v['view'],v['frame']):v for v in json.loads((proof/root/(q+'.json')).read_text())['frames']}
def a(f):
    with Image.open(f) as I:return np.array(I.convert('RGB'),dtype='d')
metrics=[]
for before,after,mode1,mode2 in (('Before','Studio','pair','still'),('Portrait-Before','Portrait','profile-pair','portrait')):
    B=manifest(before,mode1);A=manifest(after,mode2)
    for k,r in B.items():
        p=A[k]
        stop=['camera','optics','width','height','samples']
        assert [r[z]for z in stop]==[p[z]for z in stop],k
        x=a(proof/before/r['file']);y=a(proof/after/p['file']);delta=y-x
        assert x.shape==y.shape==(r['height'],r['width'],3)
        metrics.append(dict(frame=r['frame'],view=r['view'],before=f"{before}/{r['file']}",
            after=f"{after}/{p['file']}",registered=True,changed_pixels=int(np.count_nonzero(np.any(delta!=0,axis=2))),
            pixels=int(x.shape[0]*x.shape[1]),rgb_rmse_255=float(np.sqrt(np.mean(delta**2))),
            exact_rgb_control=bool(np.max(np.abs(delta))==0)))
d=dict(pairs=metrics,scope='Native matched images have identical camera matrices, image dimensions, focus and sample counts. RGB difference measures image change including cast shadows and transmission, not branch displacement, leaf coverage, or realism.')
assert len(metrics)==15 and all(r['registered']for r in metrics)
assert max(r['rgb_rmse_255']for r in metrics if r['view']=='stem')>2.
assert next(r['rgb_rmse_255']for r in metrics if r['view']=='stem' and r['frame']==216)>.5
p=proof/'Optics.json'
if '--verify' in sys.argv:assert json.loads(p.read_text())==d
else:p.write_text(json.dumps(d,indent=2,ensure_ascii=False))
print('Registered pairs:',len(metrics),'same-pixel controls:',[x['after']for x in metrics if x['exact_rgb_control']])
