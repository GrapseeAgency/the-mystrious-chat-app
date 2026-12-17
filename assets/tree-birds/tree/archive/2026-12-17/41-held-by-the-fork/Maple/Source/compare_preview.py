"""Matched native pixel tests and a separate non-release review board."""
from pathlib import Path
import json,hashlib,sys
from PIL import Image,ImageDraw,ImageFont
import numpy as np
A,B,J,Board=map(Path,sys.argv[1:])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
V=[]
for key in ('close','phone'):
  f=A/(key+'.png');g=B/(key+'.png')
  h,i=[json.loads(p.with_suffix('.json').read_text())for p in (f,g)]
  assert h['settings']==i['settings'] and h['png']==sha(f)and i['png']==sha(g)
  p=np.asarray(Image.open(f).convert('RGB'),dtype='i2');q=np.asarray(Image.open(g).convert('RGB'),dtype='i2')
  assert np.percentile(p,95)>20 and np.percentile(q,95)>20
  d=np.abs(p-q);y,x=np.where(d.max(-1)>3)
  assert len(x)>30,(key,'unreadable edit at proof scale')
  V.append(dict(key=key,same_native_optics=True,pixels_over_3=int(len(x)),mean_abs_rgb_change=float(d.mean()),max_abs=int(d.max()),
   changed_bbox=[int(x.min()),int(y.min()),int(x.max()),int(y.max())],before=h,after=i))
J.write_text(json.dumps(V,indent=2,ensure_ascii=False)+'\n')
I=Image.new('RGB',(1140,1055),'#eee8dc');d=ImageDraw.Draw(I)
save=Path('/usr/share/fonts/truetype/dejavu')
F=ImageFont.truetype(str(save/'DejaVuSerif.ttf'),34);H=ImageFont.truetype(str(save/'DejaVuSans-Bold.ttf'),15);S=ImageFont.truetype(str(save/'DejaVuSans.ttf'),15)
d.text((28,19),'Maple  /  Held by the Fork',font=F,fill='#303b31')
d.text((29,75),'MATCHED NATIVE WINTER OPTICS  ·  SAME TREE, SAME CLEARING, SAME FRAME',font=H,fill='#82543d')
for k,p,l in ((0,A,'PUBLISHED HOLD'),(1,B,'A SMALL WINTER BREATH')):
 x=30+568*k
 d.text((x,110),l,font=H,fill='#82543d')
 f=Image.open(p/'close.png').convert('RGB');f.thumbnail((516,385),Image.Resampling.LANCZOS);I.paste(f,(x,140))
 d.text((x,540),'Fixed lens on one original outer twig',font=S,fill='#3b493f')
 g=Image.open(p/'phone.png').convert('RGB');g.thumbnail((250,432),Image.Resampling.LANCZOS);I.paste(g,(x+(516-g.width)//2,567))
 d.text((x,1015),'Original portrait frame  ·  native Blender proof',font=S,fill='#3b493f')
I.save(Board)
print('MATCH',[(a['key'],a['pixels_over_3'],a['changed_bbox'])for a in V]);print('BOARD',sha(Board));print('OPTICS',sha(J))
