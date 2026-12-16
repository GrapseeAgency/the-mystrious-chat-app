"""Check same-lens optical comparisons and exact endpoint controls."""
import json,sys,numpy as np
from pathlib import Path
from PIL import Image
root=Path(sys.argv[1]).resolve();verify='--verify' in sys.argv
J=lambda f:json.loads(f.read_text())
def read(group):
 p=root/group;x=J(p/(group+'.json'))
 return {(v['view'],v['frame']):(p/v['file'],v)for v in x['frames']}
def rgb(p):
 with Image.open(p)as im:return np.asarray(im.convert('RGB'),dtype=np.float32)
before=read('before')|read('phone-before');after=read('whole')|read('detail')|read('phone');table=[]
for k,(a,x)in sorted(before.items()):
 b,y=after[k];assert all(x[s]==y[s]for s in ('width','height','samples'))
 registered=all(x[s]==y[s]for s in ('camera','optics'))
 r=rgb(a);m=rgb(b);d=m-r
 table.append(dict(view=k[0],frame=k[1],camera_and_lens_exact=registered,old=str(a.relative_to(root)),
    new=str(b.relative_to(root)),rgb_rmse=float(np.sqrt(np.mean(d*d))),changed_over_two_channel_levels=int((np.max(np.abs(d),axis=2)>2).sum())))
assert len(table)==11
hits={q['frame']:q for q in table if q['view']=='wall'}
assert all(hits[t]['camera_and_lens_exact'] and hits[t]['rgb_rmse']==0. for t in (1,1702)),hits
assert all(hits[t]['camera_and_lens_exact'] and hits[t]['rgb_rmse']>.065 for t in (843,1455,1583)),hits
p=root/'Optics.json';receipt=dict(registration=table,scope='The head and last growth snapshots are motion deltas of exactly zero. Pixel comparisons are described as fixed only where the effective native camera matrix and lens, focus, size and sample count match. Tracking macro camera aim may legitimately follow the part it studies; unmatched optical data are not treated as exact geometry evidence.')
if verify:assert J(p)==receipt
else:p.write_text(json.dumps(receipt,indent=2,ensure_ascii=False))
print('PASS whole-life optics, original rendered endpoints and moving crown controls',len(table))
