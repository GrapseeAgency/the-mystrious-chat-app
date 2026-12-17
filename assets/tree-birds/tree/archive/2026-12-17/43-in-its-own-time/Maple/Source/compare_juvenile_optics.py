"""Require actual before/after optical data and summarize the definite match; preview images stay outside source."""
from pathlib import Path
import json,hashlib,sys
from PIL import Image
import numpy as np
P,A,N,O=map(Path,sys.argv[1:]);H=lambda f:hashlib.file_digest(f.open('rb'),'sha256').hexdigest(); proof=json.loads(N.read_text());rows=[]
for mode in ('close','phone'):
 p=P/(mode+'.png');a=A/(mode+'.png');b=json.loads(p.with_suffix('.json').read_text());c=json.loads(a.with_suffix('.json').read_text())
 assert b['settings']==c['settings'] and b['png']==H(p) and c['png']==H(a)
 assert b['source_master_sha256']==proof['parent_sha256'] and c['source_master_sha256']==proof['editable_sha256']
 x=np.asarray(Image.open(p).convert('RGB'),dtype='i2');y=np.asarray(Image.open(a).convert('RGB'),dtype='i2')
 assert min(np.percentile(x,95),np.percentile(y,95))>16,mode
 d=np.abs(x-y).max(2);v,u=np.nonzero(d>3)
 if mode=='close':
  assert len(u)>85,(mode,'Close view must record actual visible difference')
 else:
  # A short shoot is only a few pixels wide on the inherited whole-tree lens.
  # This is a stable-composition check, not approval of a dramatic phone effect.
  assert 4<=len(u)<100 and u.max()-u.min()<22 and v.max()-v.min()<22,(mode,len(u))
 rows.append(dict(mode=mode,original_optics_equal=True,color_channel_difference_gt_3_px=len(u),changed_bounds=[int(u.min()),int(v.min()),int(u.max()),int(v.max())],before=b,after=c,same_target_frame=proof['actual_native_target_for_review']['frame']))
with O.open('x')as f:json.dump(dict(native_before_after_pairs=rows,target_geometry=proof['actual_native_target_for_review'],scope='Direct small Cycles native stills at exactly one source pose, no reposed camera comparison. Close optical evidence is the visible juvenile change; phone proof is mostly identical because the same short twig is tiny in the inherited whole tree crop. Not rendered animation or app/device playback.'),f,indent=2,ensure_ascii=False);f.write('\n')
print('JUVENILE OPTICS',[(x['mode'],x['color_channel_difference_gt_3_px'],x['changed_bounds'])for x in rows],H(O),flush=True)
