"""Check registered comparisons and optional exact off-season Opening Canopy controls."""
from pathlib import Path
import json,sys
from PIL import Image
import numpy as np
P=Path(sys.argv[1]).resolve()
parent=next((Path(x).resolve()for x in sys.argv[2:]if not x.startswith('--')),None)
verify='--verify' in sys.argv
def get(f):return json.loads(f.read_text())
def rows(folder,mode):
    return {(q['view'],q['frame']):q for q in get(folder/(mode+'.json'))['frames']}
def rgb(f):
    with Image.open(f) as img:return np.asarray(img.convert('RGB'),dtype='d')
def comparable(a,b):
    return all(a[k]==b[k]for k in ('camera','optics','width','height','samples'))
table=[]
for f,b,s,a in [('Before','before','Studio','still'),('Phone-Before','phone-before','Portrait','portrait')]:
    R=rows(P/f,b);Q=rows(P/s,a)
    for k,r in R.items():
        q=Q[k];assert comparable(r,q),(k,'optics')
        u=rgb(P/f/r['file']);v=rgb(P/s/q['file']);d=v-u
        table.append(dict(view=k[0],frame=k[1],dimensions=[q['width'],q['height']],
          before=f+'/'+r['file'],after=s+'/'+q['file'],rgb_rmse=float(np.sqrt(np.mean(d*d))),
          changed_rgb_pixel_count=int(np.count_nonzero(np.any(d!=0,axis=2)))))
assert len(table)==13
assert next(r['rgb_rmse']for r in table if r['view']=='wall' and r['frame']==1522)>.1
assert next(r['rgb_rmse']for r in table if r['view']=='phone' and r['frame']==1522)>.1
path=P/'Optics.json'
if verify:
    previous=get(path)
    assert previous['registered']==table
else:
    assert parent is not None
    controls=[]
    for folder,mode in [('Studio','still'),('Portrait','portrait')]:
        R=rows(parent/'Proof'/folder,mode);Q=rows(P/folder,mode)
        for k,a in R.items():
            if k[1] not in (1,1456,1567,1623,1702)or k not in Q:continue
            b=Q[k];assert comparable(a,b),(folder,k)
            assert np.array_equal(rgb(parent/'Proof'/folder/a['file']),rgb(P/folder/b['file'])),(folder,k,'control pixels')
            controls.append(dict(view=k[0],frame=k[1],prior_sha256=a['sha256'],current_sha256=b['sha256'],identical_rgb=True))
    path.write_text(json.dumps(dict(registered=table,exact_control_pixels=controls,
       scope='Camera transforms, lens, focus, sample counts and output dimensions registered before computing RGB difference. Difference includes cast shadows and foreground transparency, not a physical leaf count.'),indent=2))
print('Registered optics',len(table),'paired captures')
