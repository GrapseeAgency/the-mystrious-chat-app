from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image, ImageDraw
P=Path(sys.argv[1]); mode=sys.argv[2]
X={}; board=Image.new('RGB',(944,978),(38,45,39)); d=ImageDraw.Draw(board)
for row,f in enumerate((1222,9564)):
 p=P/f'Bud-{f}-old.png';q=P/f'Bud-{f}-{mode}.png'
 a,b=[np.asarray(Image.open(x).convert('RGB'),dtype='i4')for x in (p,q)]
 old,new=[json.loads(x.with_suffix('.json').read_text())for x in (p,q)]
 assert all(old[k]==new[k]for k in ('scene','frame','camera','lens','original_station'))
 D=abs(a-b); assert (D.max(axis=2)>7).sum()>60
 if mode=='exact':assert np.array_equal(b,np.asarray(Image.open(P/f'Bud-{f}-pilot.png').convert('RGB'),dtype='i4'))
 y=41+476*row
 board.paste(Image.fromarray(a.astype('u1')),(0,y)); board.paste(Image.fromarray(b.astype('u1')),(472,y))
 d.text((14,y-21),('First-season leaf bud' if f==1222 else 'Mature winter leaf bud')+' • existing shared flower casing',fill=(230,225,200))
 d.text((486,y-21),'Same live site • fine hairs and pointed casing',fill=(230,225,200))
 h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
 X[f]=dict(old=h(p),comparison=h(q),same_original_station=True,pixels_gt_7=int((D.max(axis=2)>7).sum()),max_RGB=int(D.max()),exact_reproduces_approved_pilot=(mode=='exact'))
 out=P/f'Bud-Review-{mode}-TEMP.png'
board.save(out)
(P/f'optics-{mode}.json').write_text(json.dumps(X,indent=2)+'\n')
