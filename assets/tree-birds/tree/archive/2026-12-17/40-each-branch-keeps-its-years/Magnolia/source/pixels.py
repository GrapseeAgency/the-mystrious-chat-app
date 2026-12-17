"""Read and compare native paired renders. Review compositions do not ship with source."""
import sys,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
P=Path(sys.argv[1])
banks={}
keys=('Sapling-control','Young-winter','Mature-winter')
for k in keys:
 a,b=[np.asarray(Image.open(P/s/(k+'.png')),dtype=np.int16)for s in ('old','new')]
 assert a.shape==b.shape
 d=abs(a[:,:,:3]-b[:,:,:3]).max(axis=2)
 sample=dict(dimensions=[a.shape[1],a.shape[0]],changed_RGB_pixels=int((d>0).sum()),RGB_differences_over_8=int((d>8).sum()),peak_RGB_difference=int(d.max()))
 if a.shape[2]==4:
  q=[]
  for x in (a,b):
   yy,xx=np.nonzero(x[:,:,3]>30)
   q.append([int(xx.min()),int(x.shape[1]-1-xx.max()),int(yy.min()),int(x.shape[0]-1-yy.max())])
  assert q[0]==q[1],(k,q)
  sample['native_alpha_margins_LRTB_px']=q
  sample['changed_alpha_pixels']=int((a[:,:,3]!=b[:,:,3]).sum())
 banks[k]=sample
assert banks['Sapling-control']['changed_RGB_pixels']==0,banks
assert banks['Young-winter']['changed_RGB_pixels']>=750 and banks['Mature-winter']['changed_RGB_pixels']>=1000,banks
(P/'pixels.json').write_text(json.dumps(dict(actual_native_pixels=banks,scope='Same optical setup and tree geometry. Native cameras are not device screenshots. Some inexact denoising/shadows can affect pixels away from the editable material.'),indent=2)+'\n')
paper=(232,226,213)
head=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
reg=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
sm=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
# Keep juvenile and mature geometry readable, with the original native side-by-side views.
W=738;H=1460;board=Image.new('RGB',(W,H),paper);p=ImageDraw.Draw(board)
p.text((13,11),'Saucer magnolia · Each Branch Keeps Its Years',font=head,fill=(47,41,34))
p.text((13,47),'Native Blender; same trees, same optical setup within each pair.',font=sm,fill=(59,52,41))
def add(k,t,x,y,w,h):
 a=Image.open(P/t/(k+'.png')).convert('RGBA')
 a.thumbnail((w,h))
 board.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2),a)
add('Sapling-control','new',17,68,240,213)
p.text((288,143),'First shoot · unchanged pixel for pixel',font=reg,fill=(47,41,34))
p.text((288,168),'First-year wood and foliage stay as published.',font=sm,fill=(65,58,47))
p.text((13,293),'Fifth-year winter · Published',font=reg,fill=(47,41,34))
p.text((375,293),'Fifth-year winter · Individual branch ages',font=reg,fill=(47,41,34))
for x,t in [(13,'old'),(375,'new')]:add('Young-winter',t,x,319,350,428)
p.text((13,767),'Mature winter · Published',font=reg,fill=(47,41,34))
p.text((375,767),'Mature winter · Individual branch ages',font=reg,fill=(47,41,34))
for x,t in [(13,'old'),(375,'new')]:add('Mature-winter',t,x,793,350,645)
p.text((13,1437),'Cameras, silhouettes, original seasonal motion and first-winter litter remain unchanged.',font=sm,fill=(65,58,47))
board.save(P/'Each-Branch-Keeps-Its-Years-Review.png',optimize=True)
