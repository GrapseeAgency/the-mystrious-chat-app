"""Verify real matched camera inputs for the fresh exact-file native image; previews stay out of source."""
from pathlib import Path
import numpy as np,json,hashlib,sys
from PIL import Image
P=Path(sys.argv[1])
a=json.loads((P/'authoring.json').read_text())
g=json.loads((P/'visual-gate.json').read_text());assert g['accepted']
e=[json.loads((P/f'Close-{t}.json').read_text())for t in ('old','pilot','exact')]
for k in ('scene','frame','original_site','donor','lens','dimensions','native_camera_matrix'):
 assert e[0][k]==e[1][k]==e[2][k],k
I=[]
for r,t in zip(e,('old','pilot','exact')):
 p=P/f'Close-{t}.png'
 with p.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==r['image_sha256']
 I.append(np.asarray(Image.open(p)).astype('i2'))
old,pilot,actual=I
delta=np.max(abs(actual-pilot),axis=2);v=int((delta>5).sum())
original=int((np.max(abs(actual-old),axis=2)>8).sum())
assert v==0 and original>350,(v,original)
out=P/'exact-optics.json';assert not out.exists()
out.write_text(json.dumps(dict(accepted=True,master_sha256=a['master_sha256'],same_native_camera=True,exact_photo_pixels=int((delta>0).sum())==0,
  exact_vs_review_above_5_rgb_levels=v,exact_vs_parent_above_8_rgb_levels=original,native_photo=[e[0],e[2]],
  proof_only_no_image_dependency=True),indent=2,ensure_ascii=False)+'\n')
stage=Image.new('RGB',(old.shape[1]*2,old.shape[0]))
for i,t in enumerate(('old','exact')):stage.paste(Image.open(P/f'Close-{t}.png'),(i*old.shape[1],0))
board=P/'Fallen-Tepal-Native-Review-TEMP.png'
assert not board.exists()
stage.save(board,optimize=True)
with board.open('rb')as f:print('exact native review side by side',hashlib.file_digest(f,'sha256').hexdigest(),flush=True)
